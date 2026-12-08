// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";

const state = vi.hoisted(() => ({ push: vi.fn(), knowledgeEnabled: true }));

vi.mock("next/navigation", () => ({ useRouter: () => ({ push: state.push }) }));
vi.mock("next-intl", () => ({ useTranslations: () => (key: string) => key }));
vi.mock("@/lib/bank-context", () => ({ useBank: () => ({ currentBank: null }) }));
vi.mock("@/lib/features-context", () => ({
  useFeatures: () => ({ features: { knowledge_banks: state.knowledgeEnabled } }),
}));
vi.mock("@/lib/api", () => ({
  client: { getVersion: () => Promise.resolve({ api_version: "1.0.0" }) },
}));

const { OverviewSidebar } = await import("@/components/overview-sidebar");
const { SidebarMenuButton } = await import("@/components/sidebar");

afterEach(() => {
  cleanup();
  state.push.mockReset();
  state.knowledgeEnabled = true;
});

describe("overview navigation", () => {
  it("shows usable bank navigation before a bank is selected", () => {
    render(<OverviewSidebar kind="memory" />);

    const memory = screen.getByRole("link", { name: "memory" });
    const knowledge = screen.getByRole("link", { name: "knowledge" });
    expect(memory.getAttribute("aria-current")).toBe("page");
    expect(memory.getAttribute("href")).toBe("/dashboard");
    expect(knowledge.getAttribute("href")).toBe("/knowledge-banks");
    expect(screen.getByRole("button", { name: "collapseSidebar" }).getAttribute("aria-expanded")).toBe("true");

    fireEvent.click(knowledge);
    expect(state.push).toHaveBeenCalledWith("/knowledge-banks");
  });

  it("does not link to a disabled knowledge-bank feature", () => {
    state.knowledgeEnabled = false;
    render(<OverviewSidebar kind="memory" />);
    expect(screen.queryByRole("link", { name: "knowledge" })).toBeNull();
  });

  it("opens and closes the mobile navigation drawer", () => {
    render(<><SidebarMenuButton /><OverviewSidebar kind="memory" /></>);
    fireEvent.click(screen.getByRole("button", { name: "openNavigation" }));
    const drawer = screen.getByRole("dialog");
    fireEvent.click(within(drawer).getByRole("link", { name: "knowledge" }));
    expect(state.push).toHaveBeenCalledWith("/knowledge-banks");
    expect(screen.queryByRole("dialog")).toBeNull();
  });
});
