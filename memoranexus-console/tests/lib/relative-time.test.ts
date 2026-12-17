import { afterAll, afterEach, beforeAll, describe, expect, it, vi } from "vitest";

import {
  formatAbsoluteDateTime,
  formatDurationMs,
  formatLocalDate,
  formatRelativeTime,
  formatWatermark,
  operationDurationMs,
} from "@/lib/relative-time";

describe("formatDurationMs", () => {
  it("picks a unit that fits", () => {
    expect(formatDurationMs(850)).toBe("850ms");
    expect(formatDurationMs(12_400)).toBe("12.4s");
    expect(formatDurationMs(185_000)).toBe("3m 05s");
    expect(formatDurationMs(7_620_000)).toBe("2h 07m");
  });
});

describe("operationDurationMs", () => {
  const start = "2026-01-15T10:31:00Z";
  it("is null until a worker starts the operation", () => {
    expect(operationDurationMs(null, null, Date.parse(start))).toBeNull();
  });
  it("measures start to end once it ended", () => {
    expect(operationDurationMs(start, "2026-01-15T10:33:00Z", 0)).toBe(120_000);
  });
  it("counts up to now while it runs", () => {
    expect(operationDurationMs(start, null, Date.parse(start) + 5000)).toBe(5000);
  });
});

afterEach(() => {
  vi.useRealTimers();
});

/** Pin "now" so the today/this-year/earlier-year branches are decidable. */
function at(now: string) {
  vi.useFakeTimers();
  vi.setSystemTime(new Date(now));
}

describe("locale-aware dates", () => {
  it("renders relative past and future times in the selected language", () => {
    at("2026-08-19T18:00:00Z");
    expect(formatRelativeTime("2026-08-19T17:50:00Z", "zh-CN")).toContain("10分钟前");
    expect(formatRelativeTime("2026-08-19T17:50:00Z", "en")).toBe("10 minutes ago");
    expect(formatRelativeTime("2026-08-19T20:00:00Z", "zh-CN")).toContain("2小时后");
    expect(formatRelativeTime("2026-08-19T20:00:00Z", "en")).toBe("in 2 hours");
    expect(formatRelativeTime("2026-08-19T17:50:00Z", "fr")).toContain("minutes");
  });

  it("formats absolute dates using the supplied locale without a browser", () => {
    expect(typeof window).toBe("undefined");
    expect(formatAbsoluteDateTime("2026-08-19T12:38:00Z", "zh-CN")).toContain("2026年");
    expect(formatAbsoluteDateTime("2026-08-19T12:38:00Z", "en")).toContain("2026");
    expect(formatAbsoluteDateTime("invalid", "zh-CN")).toBe("—");
  });

  it("formats a watermark using the selected locale", () => {
    at("2026-08-19T18:00:00Z");
    expect(formatWatermark("2026-08-18T08:38:00Z", "zh-CN")).toContain("月");
    expect(formatWatermark("2026-08-18T08:38:00Z", "en")).toMatch(/Aug/);
  });
});

describe("formatWatermark", () => {
  it("shows only the clock time for today", () => {
    // Local dates make this the same calendar day in every test time zone.
    at("2026-08-19T18:00:00");
    expect(formatWatermark("2026-08-19T12:38:00")).toMatch(/^\d{2}:\d{2}$/);
  });

  it("includes the day when a recent watermark crosses local midnight", () => {
    at("2026-08-20T00:01:00");
    expect(formatWatermark("2026-08-19T23:59:00")).not.toMatch(/^\d{2}:\d{2}$/);
  });

  it("keeps the time when the day differs but the year does not", () => {
    at("2026-08-19T18:00:00Z");
    // Dropping the time here was the bug: "3 Aug" hid how far behind the model
    // actually was within that day.
    const out = formatWatermark("2026-08-18T08:38:00Z");
    expect(out).toMatch(/\d{2}:\d{2}$/);
    expect(out).not.toMatch(/^\d{2}:\d{2}$/);
    expect(out).not.toContain("2026");
  });

  it("carries the year once the watermark is from an earlier one", () => {
    at("2026-08-19T18:00:00Z");
    // Without this, a watermark from last August rendered identically to this
    // August — the same string for a year-old document and a fresh one.
    expect(formatWatermark("2025-08-19T12:38:00Z")).toContain("2025");
  });

  it("distinguishes two moments that read the same relatively", () => {
    at("2026-08-19T15:19:00Z");
    // The reason this is absolute at all: 11:19 and 09:18 both render as
    // "4 hours ago", which made "refreshed 4 hours ago · read to 4 hours ago"
    // look like the same fact printed twice.
    expect(formatWatermark("2026-08-19T11:19:00Z")).not.toBe(
      formatWatermark("2026-08-19T09:18:00Z")
    );
  });
});

describe("formatLocalDate", () => {
  // Pinned east of UTC: CI runs in UTC, where the local and UTC day always agree.
  const original = process.env.TZ;
  beforeAll(() => {
    process.env.TZ = "Asia/Singapore";
  });
  afterAll(() => {
    // Assigning undefined would set the string "undefined", so unset it instead.
    if (original === undefined) delete process.env.TZ;
    else process.env.TZ = original;
  });

  it("names the viewer's calendar day, not the UTC one", () => {
    // 16:30Z on Nov 30 is 00:30 on Dec 1 in Singapore, as Timeline shows it.
    expect(formatLocalDate(Date.parse("2026-11-30T16:30:00Z"))).toBe("2026-12-01");
  });

  it("keeps the same day when local and UTC agree", () => {
    expect(formatLocalDate(new Date("2026-12-02T04:00:00Z"))).toBe("2026-12-02");
  });
});
