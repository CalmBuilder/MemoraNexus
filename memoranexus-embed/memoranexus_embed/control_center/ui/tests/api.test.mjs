import test from "node:test";
import assert from "node:assert/strict";

const saved = {
  location: globalThis.location,
  history: globalThis.history,
  localStorage: globalThis.localStorage,
  fetch: globalThis.fetch,
};
test.after(() => {
  for (const [name, value] of Object.entries(saved)) {
    if (value === undefined) delete globalThis[name];
    else globalThis[name] = value;
  }
});

test("storage denial does not prevent using a launch token or clearing it", async () => {
  globalThis.location = new URL("http://localhost/control?token=synthetic-token&profile=demo");
  let replacedUrl = "";
  globalThis.history = { replaceState: (_a, _b, url) => { replacedUrl = url; } };
  globalThis.localStorage = {
    getItem: () => { throw new Error("denied"); },
    setItem: () => { throw new Error("denied"); },
    removeItem: () => { throw new Error("denied"); },
  };
  const tokens = [];
  globalThis.fetch = async (_path, options) => {
    tokens.push(options.headers["X-MemoraNexus-Control-Token"]);
    return new Response("{}", { status: 200 });
  };
  const module = await import("../src/api.js?storage-denied");
  assert.equal(replacedUrl, "/control?profile=demo");
  await module.api("GET", "/api/test");
  assert.equal(tokens[0], "synthetic-token");
  assert.doesNotThrow(() => module.forgetToken());
  await module.api("GET", "/api/test");
  assert.equal(tokens[1], "");
});
