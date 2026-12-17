// @vitest-environment jsdom
import { afterEach, describe, expect, it } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import { renderToStaticMarkup } from "react-dom/server";
import { NextIntlClientProvider } from "next-intl";
import { PageSearchResult, type PageSearchHit } from "@/components/page-search-result";
import { formatBucketLabel, formatBucketTooltip } from "@/components/bank-stats-view";

const hit: PageSearchHit = {
  id: "p1",
  name: "Memory",
  snippet: "Example",
  scores: { final: 1 },
  updated_at: "2026-08-19T12:38:00Z",
};

function result(locale: string, updatedLabel: string) {
  return (
    <NextIntlClientProvider locale={locale} messages={{ pages: { updatedLabel } }}>
      <PageSearchResult hit={hit} rank={1} path="/" onClick={() => {}} />
    </NextIntlClientProvider>
  );
}

afterEach(cleanup);

describe("page timestamps follow the selected UI language", () => {
  it("changes the displayed date when the locale changes", () => {
    const view = render(result("zh-CN", "更新"));
    expect(screen.getByText(/2026年/)).toBeTruthy();
    view.rerender(result("en", "Updated"));
    expect(screen.getByText(/Updated.*Aug/)).toBeTruthy();
  });

  it("renders the selected locale to static markup", () => {
    const html = renderToStaticMarkup(result("zh-CN", "更新"));
    expect(html).toContain("2026年");
    expect(html).toContain("更新");
  });

  it("formats chart buckets in the selected language while preserving UTC parsing", () => {
    const timestamp = "2026-08-19T12:38:00";
    const date = new Date(`${timestamp}Z`);
    for (const locale of ["zh-CN", "en"]) {
      expect(formatBucketLabel(timestamp, "day", locale)).toBe(
        date.toLocaleDateString(locale, { month: "short", day: "numeric" })
      );
      expect(formatBucketTooltip(timestamp, "day", locale)).toBe(
        date.toLocaleDateString(locale, { weekday: "short", month: "short", day: "numeric" })
      );
    }
    expect(formatBucketLabel(timestamp, "day", "zh-CN")).not.toBe(
      formatBucketLabel(timestamp, "day", "en")
    );
  });
});
