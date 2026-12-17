import { NextRequest, NextResponse } from "next/server";
import { localizeApiErrorPayload } from "@/lib/i18n/api-errors";
import { upstreamErrorResponse } from "@/lib/i18n/upstream-errors";
import {
  DATAPLANE_URL,
  dataplaneFileDownloadUrl,
  getDataplaneHeaders,
} from "@/lib/memoranexus-sdk";

const DOWNLOAD_PATH_PREFIX = "/v1/default/files/download/";

/** Validate every encoded form without changing the path sent to the dataplane. */
function isSafeDownloadPath(path: string | null): path is string {
  if (!path?.startsWith(DOWNLOAD_PATH_PREFIX) || /[?#]/.test(path)) return false;

  let candidate = path;
  while (true) {
    // URL parsers normalize dot segments and treat backslashes as separators.
    // Check each decoding layer so encoded separators and dot segments cannot
    // move this authenticated request outside the download endpoint.
    if (
      // eslint-disable-next-line no-control-regex -- Reject control bytes before proxying the path.
      /[\\\x00-\x1f\x7f-\x9f]/.test(candidate) ||
      /%c2%(?:8[0-9a-f]|9[0-9a-f])/i.test(candidate) ||
      candidate.split("/").some((segment) => segment === "." || segment === "..")
    ) {
      return false;
    }

    // Decode ASCII bytes rather than decodeURIComponent: a legitimate literal
    // percent sign must not hide a dangerous escape elsewhere in the path. Keep
    // UTF-8 bytes encoded so Chinese filenames are not mistaken for controls.
    // Collapse repeated %25 layers at once to avoid quadratic work on them.
    const decoded = candidate.replace(/%(?:25)*([0-9a-f]{2})/gi, (_, hex: string) => {
      const byte = Number.parseInt(hex, 16);
      return byte < 0x80 ? String.fromCharCode(byte) : `%${hex}`;
    });
    if (decoded === candidate) return true;
    candidate = decoded;
  }
}

/**
 * Download a stored file (e.g. an async document-export archive) by its storage
 * key, from an operation's result_metadata.storage_key. We proxy it through the
 * dataplane with server-side auth and stream the bytes back so the browser
 * downloads it directly, whatever file storage backend the dataplane uses.
 */
export async function GET(request: NextRequest) {
  try {
    const { searchParams } = request.nextUrl;
    const key = searchParams.get("key");
    const path = searchParams.get("path");
    const url =
      key !== null
        ? dataplaneFileDownloadUrl(key)
        : isSafeDownloadPath(path)
          ? DATAPLANE_URL + path
          : null;
    if (!url) {
      return NextResponse.json(
        localizeApiErrorPayload(request, {
          error: "A valid file download path is required",
          errorKey: "api.errors.validation.downloadPathRequired",
        }),
        { status: 400 }
      );
    }

    const response = await fetch(url, { headers: getDataplaneHeaders() });
    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: response.statusText }));
      return upstreamErrorResponse(request, response.status, error, "api.errors.files.download");
    }

    const fallbackName = ((key ?? path ?? "").split("/").pop() || "download.zip").replace(
      /[^\x20-\x7e]|"/gu,
      (character) => encodeURIComponent(character)
    );
    // Always a download, never rendered: this route answers from the UI's own
    // origin, and a stored file's type is whatever it was stored with. The
    // dataplane's filename is kept; an "inline" disposition from it is not.
    const disposition = response.headers
      .get("content-disposition")
      ?.replace(/^\s*inline\b/i, "attachment");
    return new NextResponse(response.body, {
      status: 200,
      headers: {
        "Content-Type": response.headers.get("content-type") || "application/zip",
        "Content-Disposition": disposition?.startsWith("attachment")
          ? disposition
          : `attachment; filename="${fallbackName}"`,
        "Content-Security-Policy": "sandbox; default-src 'none'",
        "X-Content-Type-Options": "nosniff",
      },
    });
  } catch (error) {
    console.error("Error downloading file:", error);
    return NextResponse.json(
      localizeApiErrorPayload(request, {
        error: "Failed to download file",
        errorKey: "api.errors.files.download",
      }),
      { status: 500 }
    );
  }
}
