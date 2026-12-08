"""File parser using an explicitly configured remote extraction service."""

import asyncio
import ipaddress
import json
import logging
import mimetypes
import os
import re
import time
from typing import Any

import aiohttp
from yarl import URL

from memoranexus_api.config import (
    DEFAULT_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL,
    ENV_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL,
)

from ..aiohttp_session import MEMORANEXUS_USER_AGENT, per_phase_timeout, proxy_env_is_set
from .base import FileParser, UnsupportedFileTypeError

logger = logging.getLogger(__name__)

_DEFAULT_POLL_INTERVAL = 2.0  # seconds
_DEFAULT_TIMEOUT = 300.0  # seconds


class _UnsetBaseUrl:
    pass


_UNSET_BASE_URL = _UnsetBaseUrl()


def _valid_host(host: str) -> bool:
    """Validate the host without resolving DNS or contacting a service."""
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        pass

    name = host.removesuffix(".")
    if not name or len(name) > 253 or re.fullmatch(r"[0-9.]+", name):
        return False
    return all(
        re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", label) is not None for label in name.split(".")
    )


class RemoteExtractionParser(FileParser):
    """
    File parser using an operator-selected remote extraction service.

    Sends file bytes to the presigned upload URL returned by that service,
    starts an extraction job, and polls until the text is ready. The API
    determines which file types are supported.

    Authentication:
        Requires a service base URL, token, and organization ID.
    """

    def __init__(
        self,
        token: str,
        org_id: str,
        poll_interval: float = _DEFAULT_POLL_INTERVAL,
        timeout: float = _DEFAULT_TIMEOUT,
        base_url: str | None | _UnsetBaseUrl = _UNSET_BASE_URL,
    ):
        """
        Initialize remote_extraction parser.

        Args:
            token: API token for the configured service
            org_id: Organization ID for the configured service
            poll_interval: Seconds between status poll requests (default: 2)
            timeout: Maximum seconds to wait for extraction (default: 300)
            base_url: HTTP(S) base URL; if omitted, use the configured environment value
        """
        if base_url is _UNSET_BASE_URL:
            base_url = os.getenv(
                ENV_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL, DEFAULT_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL
            )
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError(
                "MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL is unset or empty; "
                "the remote_extraction parser is disabled"
            )
        if not token or not token.strip() or not org_id or not org_id.strip():
            raise ValueError("The remote_extraction parser requires a service token and organization ID")
        try:
            parsed_url = URL(base_url.strip())
            valid_url = (
                parsed_url.scheme in ("http", "https")
                and bool(parsed_url.host)
                and bool(parsed_url.raw_host)
                and _valid_host(parsed_url.raw_host)
                and parsed_url.port is not None
                and 1 <= parsed_url.port <= 65535
                and parsed_url.user is None
                and parsed_url.password is None
                and not parsed_url.query_string
                and not parsed_url.fragment
            )
        except (ValueError, UnicodeError):
            valid_url = False
        if not valid_url:
            raise ValueError(
                "MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL must be an HTTP(S) base URL without credentials, query, or fragment"
            )
        self._base_url = str(parsed_url).rstrip("/")
        self._token = token
        self._org_id = org_id
        self._poll_interval = poll_interval
        self._timeout = timeout
        self._auth_headers = {"Authorization": f"Bearer {token}"}

    async def convert(self, file_data: bytes, filename: str) -> str:
        """
        Parse file to text using the configured remote extraction service.

        Raises:
            UnsupportedFileTypeError: If the remote extraction API rejects the file type (4xx)
            RuntimeError: If extraction fails for another reason
        """
        content_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"

        # One session per conversion: a rare call, and the parser is built at startup
        # possibly off the serving loop, so it does not hold a long-lived one.
        async with aiohttp.ClientSession(
            timeout=per_phase_timeout(120.0, connect=30.0),
            trust_env=proxy_env_is_set(),
            headers={"User-Agent": MEMORANEXUS_USER_AGENT},
        ) as client:
            # Step 1: Request a presigned upload URL
            async with client.post(
                f"{self._base_url}/org/{self._org_id}/files",
                headers=self._auth_headers,
                json={"name": filename, "contentType": content_type},
            ) as resp:
                init_data = await _json_or_raise(resp, filename, "file upload init")
            file_id: str = init_data["fileId"]
            upload_url: str = init_data["uploadUrl"]

            # Step 2: Upload the file bytes to the presigned URL (no auth header)
            # Ensure file_data is plain bytes (GCS storage may return obstore.Bytes)
            # encoded=True: re-quoting the presigned query string would break its signature.
            async with client.put(
                URL(upload_url, encoded=True),
                data=bytes(file_data),
                headers={"Content-Type": content_type},
            ) as resp:
                await _read_or_raise(resp, filename, "file upload")

            # Step 3: Start extraction
            async with client.post(
                f"{self._base_url}/org/{self._org_id}/extraction",
                headers=self._auth_headers,
                json={"fileId": file_id},
            ) as resp:
                extraction_id: str = (await _json_or_raise(resp, filename, "start extraction"))["extractionId"]

            # Step 4: Poll until ready or timeout
            deadline = time.monotonic() + self._timeout
            while True:
                async with client.get(
                    f"{self._base_url}/org/{self._org_id}/extraction/{extraction_id}",
                    headers=self._auth_headers,
                ) as resp:
                    status_data = await _json_or_raise(resp, filename, "poll extraction status")

                if status_data.get("ready"):
                    data = status_data.get("data", {})
                    if not data.get("success"):
                        error = data.get("error", "unknown error")
                        raise RuntimeError(f"Remote extraction failed for '{filename}': {error}")
                    text = data.get("text")
                    if not text:
                        raise RuntimeError(f"No content extracted from '{filename}'")
                    return text

                if time.monotonic() >= deadline:
                    raise RuntimeError(f"Remote extraction timed out after {self._timeout}s for '{filename}'")

                await asyncio.sleep(self._poll_interval)

    def name(self) -> str:
        """Get parser name."""
        return "remote_extraction"


def create_remote_extraction_parser(
    *, base_url: str | None, token: str | None, org_id: str | None
) -> RemoteExtractionParser | None:
    """Build the optional parser only when its endpoint and credentials are present."""
    if not base_url or not token or not org_id:
        return None
    if not all(value.strip() for value in (base_url, token, org_id)):
        return None
    return RemoteExtractionParser(token=token, org_id=org_id, base_url=base_url)


async def _json_or_raise(response: aiohttp.ClientResponse, filename: str, step: str) -> Any:
    """Return the decoded JSON body; raise like :func:`_read_or_raise` on HTTP errors."""
    return json.loads(await _read_or_raise(response, filename, step))


async def _read_or_raise(response: aiohttp.ClientResponse, filename: str, step: str) -> str:
    """
    Return the response body, raising an appropriate error including it on HTTP errors.

    Raises UnsupportedFileTypeError for 4xx responses (file rejected by the API),
    RuntimeError for other HTTP errors.
    """
    text = await response.text()
    if response.status < 400:
        return text
    body = text or "<empty>"
    msg = f"Remote extraction API error during {step} for '{filename}': {response.status} {response.reason} — {body}"
    if response.status < 500:
        raise UnsupportedFileTypeError(msg)
    raise RuntimeError(msg)
