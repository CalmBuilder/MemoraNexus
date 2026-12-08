export const locales = [
  "en",
  "es",
  "fr",
  "de",
  "pt",
  "ja",
  "ko",
  "zh-CN",
  "zh-TW",
  "yue-Hant",
] as const;
export type Locale = (typeof locales)[number];
export const defaultLocale: Locale = "zh-CN";

// Keep both the current selector cookie and the former control-plane cookie
// working. The page middleware and API errors share this mapping so they do
// not show different languages for the same request.
const localeAliases: Record<string, Locale> = {
  "zh-hans": "zh-CN",
  "zh-hans-cn": "zh-CN",
  "zh-sg": "zh-CN",
  "zh-hant": "zh-TW",
  "zh-hant-tw": "zh-TW",
  yue: "yue-Hant",
  "yue-hant-hk": "yue-Hant",
  "yue-hant-mo": "yue-Hant",
  "yue-hk": "yue-Hant",
  "yue-mo": "yue-Hant",
  "zh-hk": "yue-Hant",
  "zh-hant-hk": "yue-Hant",
  "zh-mo": "yue-Hant",
  "zh-hant-mo": "yue-Hant",
};

/** Read the first cookie with each name. Browsers send the more specific path first. */
export function parseLocaleCookieHeader(header: string | null | undefined): Map<string, string> {
  const result = new Map<string, string>();
  if (!header) return result;
  for (const part of header.split(";")) {
    const separator = part.indexOf("=");
    if (separator < 0) continue;
    const name = part.slice(0, separator).trim();
    if ((name !== "NEXT_LOCALE" && name !== "memoranexus_cp_locale") || result.has(name)) continue;
    const value = part.slice(separator + 1).trim();
    try {
      result.set(name, decodeURIComponent(value));
    } catch {
      result.set(name, value);
    }
  }
  return result;
}

/** Resolve saved preferences only; new users start in Simplified Chinese. */
export function resolveSavedLocale(...values: Array<string | undefined>): Locale {
  for (const value of values) {
    if (!value) continue;
    const normalized = value.toLowerCase();
    const exact = locales.find((locale) => locale.toLowerCase() === normalized);
    if (exact) return exact;
    if (Object.prototype.hasOwnProperty.call(localeAliases, normalized))
      return localeAliases[normalized];
    const language = normalized.split("-")[0];
    if (language === "zh") return "zh-CN";
    if (language === "yue") return "yue-Hant";
    const match = locales.find((locale) => locale.toLowerCase().split("-")[0] === language);
    if (match) return match;
  }
  return defaultLocale;
}

export const localeNames: Record<Locale, string> = {
  en: "English",
  es: "Español",
  fr: "Français",
  de: "Deutsch",
  pt: "Português",
  ja: "日本語",
  ko: "한국어",
  "zh-CN": "简体中文",
  "zh-TW": "正體中文（臺灣）",
  "yue-Hant": "粵語（繁體）",
};
