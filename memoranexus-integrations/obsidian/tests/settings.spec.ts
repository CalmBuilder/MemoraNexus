import { beforeEach, describe, expect, it, vi } from "vitest";

const { fields } = vi.hoisted(() => ({
  fields: [] as Array<{
    name: string;
    description: string;
    input?: { inputEl: { type: string }; change?: (value: string) => Promise<void> };
  }>,
}));

vi.mock("obsidian", () => {
  class Control {
    inputEl = { type: "text" };
    change?: (value: string) => Promise<void>;
    setPlaceholder() {
      return this;
    }
    setValue() {
      return this;
    }
    addOptions() {
      return this;
    }
    setButtonText() {
      return this;
    }
    onChange(fn: (value: string) => Promise<void>) {
      this.change = fn;
      return this;
    }
    onClick() {
      return this;
    }
  }
  class Setting {
    field = { name: "", description: "", input: undefined as Control | undefined };
    constructor() {
      fields.push(this.field);
    }
    setName(name: string) {
      this.field.name = name;
      return this;
    }
    setDesc(description: string) {
      this.field.description = description;
      return this;
    }
    addText(fn: (control: Control) => void) {
      const control = new Control();
      this.field.input = control;
      fn(control);
      return this;
    }
    addToggle(fn: (control: Control) => void) {
      fn(new Control());
      return this;
    }
    addDropdown(fn: (control: Control) => void) {
      fn(new Control());
      return this;
    }
    addButton(fn: (control: Control) => void) {
      fn(new Control());
      return this;
    }
  }
  return {
    PluginSettingTab: class {
      containerEl = { empty: vi.fn() };
    },
    Setting,
    Notice: class {},
  };
});

import { DEFAULT_SETTINGS, MemoraNexusSettingTab } from "../src/settings";
import type MemoraNexusPlugin from "../src/main";

describe("connection and bank settings", () => {
  beforeEach(() => {
    fields.length = 0;
  });

  it("shows local connection defaults and the actual authorization boundary", async () => {
    const plugin = {
      settings: { ...DEFAULT_SETTINGS },
      saveSettings: vi.fn().mockResolvedValue(undefined),
      getBankId: () => "obsidian",
    } as unknown as MemoraNexusPlugin;
    new MemoraNexusSettingTab({} as never, plugin).display();

    const url = fields.find((field) => field.name === "API URL")!;
    const key = fields.find((field) => field.name === "API key")!;
    const bank = fields.find((field) => field.name === "Bank name")!;
    expect(plugin.settings.apiUrl).toBe("http://localhost:8888");
    expect(url.description).toContain("reachable from Obsidian");
    expect(key.description).toContain("if your server requires one");
    expect(key.input?.inputEl.type).toBe("password");
    expect(bank.description).toContain("do not enforce permissions");
    expect(bank.description).toContain("authentication and authorization separately");

    await url.input!.change!("  http://memory-server:8888  ");
    expect(plugin.settings.apiUrl).toBe("http://memory-server:8888");
    expect(plugin.saveSettings).toHaveBeenCalledOnce();
  });
});
