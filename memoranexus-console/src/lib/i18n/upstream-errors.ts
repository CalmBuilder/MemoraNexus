import { NextResponse } from "next/server";
import { translateApiError, type RequestLike } from "@/lib/i18n/api-errors";
import { LOCALIZED_ERROR_TITLE_HEADER } from "@/lib/i18n/error-headers";

/** Read an upstream failure once, preserving JSON or the original text detail. */
export async function readUpstreamError(response: Response): Promise<unknown> {
  try {
    const body = await response.text();
    try {
      return JSON.parse(body);
    } catch {
      return { detail: body || response.statusText };
    }
  } catch {
    return { detail: response.statusText };
  }
}

/**
 * Keep the upstream body for 4xx responses. For 5xx responses, return only a
 * localized safe title and preserve the status. Percent-encode the title in
 * the header because HTTP headers cannot contain arbitrary Unicode.
 */
export function upstreamErrorResponse(
  request: RequestLike | undefined,
  status: number,
  payload: unknown,
  errorKey: string
): NextResponse {
  const title = translateApiError(errorKey, undefined, request);
  // Upstream 5xx payloads may contain stack traces or other internal details.
  // Only the localized operation title and status may reach the browser.
  return NextResponse.json(status >= 500 && status < 600 ? { error: title } : payload, {
    status,
    headers: { [LOCALIZED_ERROR_TITLE_HEADER]: encodeURIComponent(title) },
  });
}
