import test from "node:test";
import assert from "node:assert/strict";
import { LOCALE_KEY, initialLocale, translate, formatError, formatHealth } from "../src/i18n.js";

const originalStorage = globalThis.localStorage;
test.after(() => {
  if (originalStorage === undefined) delete globalThis.localStorage;
  else globalThis.localStorage = originalStorage;
});

test("defaults to Chinese without a saved preference", () => {
  globalThis.localStorage = { getItem: () => null };
  assert.equal(initialLocale(), "zh-CN");
  assert.equal(translate(initialLocale(), "quick"), "快速配置");
});

test("remembers the explicitly selected English language", () => {
  globalThis.localStorage = { getItem: (key) => (key === LOCALE_KEY ? "en" : null) };
  assert.equal(initialLocale(), "en");
  assert.equal(translate(initialLocale(), "quick"), "Quick config");
});

test("falls back safely if storage is unavailable", () => {
  globalThis.localStorage = { getItem: () => { throw new Error("storage unavailable"); } };
  assert.equal(initialLocale(), "zh-CN");
});

test("interpolates values without changing their contents", () => {
  assert.match(translate("zh-CN", "deleteConfirm", { name: "test-profile" }), /test-profile/);
  assert.equal(translate("en", "lineCount", { count: 200 }), "200 lines");
});

test("translates known errors and retains unknown diagnostic details", () => {
  assert.equal(formatError("zh-CN", "provider is required"), "请选择模型提供方。");
  assert.match(formatError("zh-CN", "HTTP 503"), /503/);
  assert.match(formatError("zh-CN", "custom backend detail"), /custom backend detail/);
  assert.equal(formatError("en", "provider is required"), "A provider is required.");
});

test("health labels respect the selected language", () => {
  assert.equal(formatHealth("zh-CN", "unreachable"), "无法连接");
  assert.equal(formatHealth("en", "unreachable"), "unreachable");
});
