import { NextResponse } from "next/server";
import {
  defaultLocale,
  parseLocaleCookieHeader,
  resolveSavedLocale,
  type Locale,
} from "@/i18n/config";

import de from "@/messages/de.json";
import en from "@/messages/en.json";
import es from "@/messages/es.json";
import fr from "@/messages/fr.json";
import ja from "@/messages/ja.json";
import ko from "@/messages/ko.json";
import pt from "@/messages/pt.json";
import yueHant from "@/messages/yue-Hant.json";
import zhCN from "@/messages/zh-CN.json";
import zhTW from "@/messages/zh-TW.json";

type CookieValue = string | { value?: string } | undefined;
export type RequestLike = {
  headers?: Headers;
  cookies?: {
    get: (name: string) => CookieValue;
  };
};

type ApiErrorPayload = Record<string, unknown> & {
  errorKey: string;
};

const resources = {
  de,
  en,
  es,
  fr,
  ja,
  ko,
  pt,
  "zh-CN": zhCN,
  "zh-TW": zhTW,
  "yue-Hant": yueHant,
} satisfies Record<Locale, Record<string, unknown>>;

const localizedErrorFields = ["error", "message", "detail", "details"] as const;
const localeCookieNames = ["NEXT_LOCALE", "memoranexus_cp_locale"] as const;

function getCookieLocales(request: RequestLike | undefined): Array<string | undefined> {
  const parsedCookies = parseLocaleCookieHeader(request?.headers?.get("cookie"));
  return localeCookieNames.map((cookieName) => {
    const fromHeader = parsedCookies.get(cookieName);
    if (fromHeader !== undefined) return fromHeader;
    const cookieValue = request?.cookies?.get(cookieName);
    if (typeof cookieValue === "string") return cookieValue;
    return cookieValue?.value;
  });
}

export function resolveApiErrorLocale(request?: RequestLike): Locale {
  // Match page routing: a saved selection wins, and a first visit is Chinese
  // even when the browser advertises a different preferred language.
  return resolveSavedLocale(...getCookieLocales(request));
}

function getTranslationValue(locale: Locale, key: string): string | undefined {
  let current: unknown = resources[locale];

  for (const part of key.split(".")) {
    if (!current || typeof current !== "object" || !(part in current)) {
      return undefined;
    }
    current = (current as Record<string, unknown>)[part];
  }

  return typeof current === "string" ? current : undefined;
}

function getFallbackMessage(payload: ApiErrorPayload): string | undefined {
  for (const field of localizedErrorFields) {
    const value = payload[field];
    if (typeof value === "string" && value.trim().length > 0) {
      return value;
    }
  }

  return undefined;
}

export function translateApiError(
  errorKey: string,
  fallbackMessage?: string,
  request?: RequestLike
): string {
  const locale = resolveApiErrorLocale(request);

  return (
    getTranslationValue(locale, errorKey) ??
    getTranslationValue(defaultLocale, errorKey) ??
    fallbackMessage ??
    errorKey
  );
}

export function localizeApiErrorPayload<TPayload extends ApiErrorPayload>(
  request: RequestLike | undefined,
  payload: TPayload
): TPayload {
  const message = translateApiError(payload.errorKey, getFallbackMessage(payload), request);
  const localizedPayload: Record<string, unknown> = { ...payload };
  delete localizedPayload.errorKey;
  let updatedExistingField = false;

  for (const field of localizedErrorFields) {
    if (field in localizedPayload && typeof localizedPayload[field] === "string") {
      localizedPayload[field] = message;
      updatedExistingField = true;
    }
  }

  if (!updatedExistingField) {
    localizedPayload.error = message;
  }

  return localizedPayload as TPayload;
}

/** 400 response for a missing required query parameter on a control-plane route. */
export function missingQueryParam(
  request: RequestLike | undefined,
  name: "bank_id" | "document_id" | "chunk_id"
): NextResponse {
  return NextResponse.json(
    localizeApiErrorPayload(request, {
      error: `${name} is required`,
      errorKey:
        name === "bank_id"
          ? "api.errors.validation.bankIdRequired"
          : "api.errors.validation.missingRequestData",
    }),
    { status: 400 }
  );
}
