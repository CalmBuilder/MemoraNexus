import { describe, expect, it } from "vitest";
import { resolveSavedLocale } from "@/i18n/config";
import { resolveApiErrorLocale, translateApiError } from "@/lib/i18n/api-errors";

describe("saved language preference", () => {
  it("defaults to Simplified Chinese and ignores invalid preferences", () => {
    expect(resolveSavedLocale()).toBe("zh-CN");
    expect(resolveSavedLocale("invalid-value")).toBe("zh-CN");
  });

  it("honors the first valid preference and normalizes known aliases", () => {
    expect(resolveSavedLocale("en", "ja")).toBe("en");
    expect(resolveSavedLocale("invalid", "ja")).toBe("ja");
    expect(resolveSavedLocale("constructor", "ja")).toBe("ja");
    expect(resolveSavedLocale("__proto__", "ja")).toBe("ja");
    expect(resolveSavedLocale("zh-Hant-HK")).toBe("yue-Hant");
    expect(resolveSavedLocale("zh-Hans")).toBe("zh-CN");
  });
});

describe("API error language", () => {
  const key = "api.errors.request.tooLarge";

  it("matches a first page visit even with an English Accept-Language", () => {
    const request = { headers: new Headers({ "accept-language": "en-US,en;q=0.9" }) };
    expect(resolveApiErrorLocale(request)).toBe("zh-CN");
    expect(translateApiError(key, undefined, request)).toMatch(/请求过大/);
  });

  it("uses the saved language rather than the browser header", () => {
    const request = {
      headers: new Headers({ cookie: "NEXT_LOCALE=en", "accept-language": "zh-CN" }),
    };
    expect(resolveApiErrorLocale(request)).toBe("en");
    expect(translateApiError(key, undefined, request)).toMatch(/Request too large/);
  });

  it("prefers the more specific path when cookie names are duplicated", () => {
    const request = {
      headers: new Headers({ cookie: "NEXT_LOCALE=fr; NEXT_LOCALE=en" }),
      cookies: { get: () => ({ value: "en" }) },
    };
    expect(resolveApiErrorLocale(request)).toBe("fr");
  });

  it("falls back to the legacy cookie when the new cookie is invalid", () => {
    const request = {
      headers: new Headers({ cookie: "NEXT_LOCALE=invalid; memoranexus_cp_locale=ja" }),
    };
    expect(resolveApiErrorLocale(request)).toBe("ja");
    const prototypeCookie = {
      headers: new Headers({ cookie: "NEXT_LOCALE=constructor; memoranexus_cp_locale=ja" }),
    };
    expect(resolveApiErrorLocale(prototypeCookie)).toBe("ja");
  });
});
