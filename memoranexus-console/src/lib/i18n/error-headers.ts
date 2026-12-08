/** ASCII-safe carrier for a localized UI operation title. */
export const LOCALIZED_ERROR_TITLE_HEADER = "x-memoranexus-error-title";

export function decodeErrorTitle(value: string | null): string | undefined {
  if (!value) return undefined;
  try {
    return decodeURIComponent(value) || undefined;
  } catch {
    return undefined;
  }
}
