// @vitest-environment jsdom
import { act, cleanup, renderHook } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

const refresh = vi.hoisted(() => vi.fn());
vi.mock("next-intl", () => ({
  useLocale: () => "zh-CN",
  useTranslations: () => (key: string) => key,
}));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ refresh }),
}));

import { useSwitchLocale } from "@/components/language-switcher";

afterEach(() => {
  cleanup();
  refresh.mockClear();
});

describe("language switching", () => {
  it("keeps the current view, filters and anchor", () => {
    window.history.replaceState(null, "", "/banks/a?view=documents&tag=a%20b#results");
    const { result } = renderHook(() => useSwitchLocale());
    act(() => result.current.switchLocale("en"));
    expect(document.cookie).toContain("NEXT_LOCALE=en");
    expect(window.location.pathname + window.location.search + window.location.hash).toBe(
      "/banks/a?view=documents&tag=a%20b#results"
    );
    expect(refresh).toHaveBeenCalledOnce();
  });
});
