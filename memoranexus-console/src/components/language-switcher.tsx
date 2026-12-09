"use client";

import { useLocale } from "next-intl";
import { useRouter } from "next/navigation";
import { locales, localeNames, type Locale } from "@/i18n/config";
import { normalizeBasePath } from "@/lib/base-path";
import { useTranslations } from "next-intl";
import { Languages } from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Button } from "@/components/ui/button";

/** The current locale and a function that switches the app to another one. */
export function useSwitchLocale() {
  const locale = useLocale();
  const router = useRouter();
  const switchLocale = (newLocale: Locale) => {
    // Routes have no locale prefix. Refreshing the same route after setting the
    // cookie preserves its query and hash; a locale-prefixed redirect loses
    // fragments because browsers do not send them to the server.
    const path = normalizeBasePath() || "/";
    document.cookie = `NEXT_LOCALE=${encodeURIComponent(newLocale)}; Path=${path}; Max-Age=31536000; SameSite=Lax`;
    router.refresh();
  };
  return { locale, switchLocale };
}

export function LanguageSwitcher() {
  const t = useTranslations("common");
  const { locale, switchLocale } = useSwitchLocale();

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon" title={t("changeLanguage")}>
          <Languages className="h-4 w-4" />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        {locales.map((l) => (
          <DropdownMenuItem
            key={l}
            onClick={() => switchLocale(l)}
            className={l === locale ? "bg-accent" : ""}
          >
            {localeNames[l]}
          </DropdownMenuItem>
        ))}
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
