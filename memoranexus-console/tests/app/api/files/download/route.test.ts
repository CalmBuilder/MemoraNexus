import { NextRequest } from "next/server";
import { afterEach, describe, expect, it, vi } from "vitest";

vi.mock("@/lib/memoranexus-sdk", async (importOriginal) => ({
  ...(await importOriginal<typeof import("@/lib/memoranexus-sdk")>()),
  getDataplaneHeaders: () => ({}),
}));

import { DATAPLANE_URL } from "@/lib/memoranexus-sdk";
import { GET } from "@/app/api/files/download/route";

// A real storage key: bank segment percent-encoded by key_segment(), dot included.
const KEY = "tenants/public/banks/my%2Ebank/exports/x/a.zip";

async function download(headers: Record<string, string>, key = KEY) {
  const fetchMock = vi.fn().mockResolvedValue(new Response("bytes", { headers }));
  vi.stubGlobal("fetch", fetchMock);
  const res = await GET(
    new NextRequest(`http://localhost/api/files/download?key=${encodeURIComponent(key)}`)
  );
  return { res, fetchMock };
}

function requestForPath(path: string | null): NextRequest {
  const url = new URL("http://localhost/api/files/download");
  if (path !== null) url.searchParams.set("path", path);
  return new NextRequest(url);
}

describe("GET /api/files/download", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("proxies the storage key to the dataplane, keeping the key's own escapes", async () => {
    const { res, fetchMock } = await download({ "content-type": "application/zip" });
    expect(res.status).toBe(200);
    expect(fetchMock.mock.calls[0][0]).toBe(
      `${DATAPLANE_URL}/v1/default/files/download/tenants/public/banks/my%252Ebank/exports/x/a.zip`
    );
    expect(await res.text()).toBe("bytes");
  });

  it.each(["", "banks/../../v1/default/banks", "banks/./x", "/banks/x"])(
    "refuses a key that could leave the download endpoint: %j",
    async (key) => {
      const { res, fetchMock } = await download({}, key);
      expect(res.status).toBe(400);
      expect(fetchMock).not.toHaveBeenCalled();
    }
  );

  it("keeps the dataplane's filename on a download", async () => {
    const { res } = await download({ "content-type": "application/zip", "content-disposition": 'attachment; filename="b.zip"' });
    expect(res.headers.get("content-disposition")).toBe('attachment; filename="b.zip"');
    expect(res.headers.get("content-security-policy")).toContain("sandbox");
  });

  it("turns an inline file into a download", async () => {
    const { res } = await download({ "content-type": "text/html", "content-disposition": 'inline; filename="x.html"' });
    expect(res.headers.get("content-disposition")).toBe('attachment; filename="x.html"');
    expect(res.headers.get("x-content-type-options")).toBe("nosniff");
  });

  it("names the download after the key when the dataplane gives no disposition", async () => {
    const { res } = await download({ "content-type": "image/svg+xml" });
    expect(res.headers.get("content-disposition")).toBe('attachment; filename="a.zip"');
  });

  it.each([
    null,
    "https://example.com/file.zip",
    "/v1/default/banks",
    "/v1/default/files/download/../../banks",
    "/v1/default/files/download/./file.zip",
    "/v1/default/files/download/%2e%2e/banks",
    "/v1/default/files/download/%2E%2e%2fbanks",
    "/v1/default/files/download/%252e%252e%252fbanks",
    "/v1/default/files/download/%2525252e%2525252e%2525252fbanks",
    "/v1/default/files/download/%25gg%252e%252e%252fbanks/../../banks",
    "/v1/default/files/download/%25gg/%252e%252e%252fbanks",
    "/v1/default/files/download/%25%32%65%25%32%65%25%32%66banks",
    "/v1/default/files/download/..\\banks",
    "/v1/default/files/download/%5cbanks",
    "/v1/default/files/download/%255cbanks",
    "/v1/default/files/download/%25255cbanks",
    "/v1/default/files/download/name\n.zip",
    "/v1/default/files/download/name%0d.zip",
    "/v1/default/files/download/name%2509.zip",
    "/v1/default/files/download/name%257f.zip",
    "/v1/default/files/download/name\u0085.zip",
    "/v1/default/files/download/name%C2%85.zip",
    "/v1/default/files/download/name%25C2%2585.zip",
    "/v1/default/files/download/file.zip?another=path",
    "/v1/default/files/download/file.zip#fragment",
  ])("rejects an unsafe download path without contacting the dataplane: %s", async (path) => {
    const fetchSpy = vi.fn();
    vi.stubGlobal("fetch", fetchSpy);

    const res = await GET(requestForPath(path));

    expect(res.status).toBe(400);
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("rejects a deeply encoded traversal without a fixed decoding limit", async () => {
    const dot = `%${"25".repeat(1024)}2e`;
    const fetchSpy = vi.fn();
    vi.stubGlobal("fetch", fetchSpy);

    const res = await GET(requestForPath(`/v1/default/files/download/${dot}${dot}/banks`));

    expect(res.status).toBe(400);
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it.each([
    "/v1/default/files/download/banks/b/exports/x/a.zip",
    "/v1/default/files/download/banks/100%25/exports/a%20b.zip",
    "/v1/default/files/download/banks/name%252Fwith%252Fslash/exports/a.zip",
    "/v1/default/files/download/banks/100%/exports/a.zip",
    "/v1/default/files/download/banks/%E4%B8%AD%E6%96%87/exports/a.zip",
    "/v1/default/files/download/banks/b/exports/%E6%8A%A5%E5%91%8A.zip",
    "/v1/default/files/download/banks/b/exports/a%3Fb%23c.zip",
    "/v1/default/files/download/banks/记忆/exports/报告 2026.zip",
  ])("forwards a legitimate path unchanged: %s", async (path) => {
    const fetchSpy = vi.fn().mockResolvedValue(new Response("bytes"));
    vi.stubGlobal("fetch", fetchSpy);

    const res = await GET(requestForPath(path));

    expect(res.status).toBe(200);
    expect(await res.text()).toBe("bytes");
    expect(fetchSpy).toHaveBeenCalledWith(`${DATAPLANE_URL}${path}`, { headers: {} });
  });

  it("supplies a valid fallback header for a raw Unicode filename", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("bytes")));
    const res = await GET(requestForPath("/v1/default/files/download/报告 2026.zip"));
    expect(res.headers.get("content-disposition")).toBe('attachment; filename="%E6%8A%A5%E5%91%8A 2026.zip"');
  });

  it("preserves the dataplane's error status and response", async () => {
    const detail = { detail: "File not found" };
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json(detail, { status: 404 })));

    const res = await GET(requestForPath("/v1/default/files/download/banks/b/missing.zip"));

    expect(res.status).toBe(404);
    expect(await res.json()).toEqual(detail);
  });

  it("hides upstream download service internals on a 500 response", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(Response.json({ detail: "private stack trace" }, { status: 500 }))
    );
    const res = await GET(requestForPath("/v1/default/files/download/banks/b/file.zip"));
    expect(res.status).toBe(500);
    expect(await res.json()).toEqual({ error: "下载文件失败" });
  });

  it.each([
    ["zh-CN", "下载文件失败"],
    ["en", "Failed to download file"],
  ])("localizes an unexpected download error for %s", async (locale, expected) => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("network failed")));
    vi.spyOn(console, "error").mockImplementation(() => {});
    const request = requestForPath("/v1/default/files/download/banks/b/exports/a.zip");
    request.headers.set("cookie", `NEXT_LOCALE=${locale}`);

    const res = await GET(request);

    expect(res.status).toBe(500);
    expect(await res.json()).toEqual({ error: expected });
  });
});
