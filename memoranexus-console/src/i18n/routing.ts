import { defineRouting } from "next-intl/routing";
import { locales, defaultLocale } from "./config";

export const routing = defineRouting({
  locales,
  defaultLocale,
  // Remember the user's explicit choice across browser sessions.
  localeCookie: { maxAge: 60 * 60 * 24 * 365 },
  // Never expose the locale in the URL. The active locale is resolved from the
  // NEXT_LOCALE cookie, or Simplified Chinese for a first visit. Middleware
  // normalizes the preference before next-intl performs its internal rewrite,
  // so paths stay clean (/banks/x, never /es/banks/x).
  localePrefix: "never",
});
