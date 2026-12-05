import { NextRequest } from "next/server";
import { afterEach, describe, expect, it, vi } from "vitest";

vi.mock("@/lib/memoranexus-sdk", () => ({
  DATAPLANE_URL: "http://dataplane",
  getDataplaneHeaders: () => ({}),
}));

import { GET } from "@/app/api/banks/[bankId]/attachments/[attachmentId]/route";

async function serve(contentType: string) {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(new Response("bytes", { headers: { "content-type": contentType } }))
  );
  return GET(new NextRequest("http://localhost/api/banks/b/attachments/0123456789ab"), {
    params: Promise.resolve({ bankId: "b", attachmentId: "0123456789ab" }),
  });
}

describe("GET /api/banks/[bankId]/attachments/[attachmentId]", () => {
  afterEach(() => vi.unstubAllGlobals());

  it.each(["image/png", "image/jpeg", "image/webp", "audio/mpeg", "video/mp4"])(
    "shows %s in the browser",
    async (type) => {
      const res = await serve(type);
      expect(res.headers.get("content-disposition")).toBe("inline");
      expect(res.headers.get("content-security-policy")).toContain("sandbox");
    }
  );

  it.each(["text/html", "image/svg+xml", "application/pdf", "application/xhtml+xml", "x-made/up"])(
    "sends %s as a download, sandboxed",
    async (type) => {
      const res = await serve(type);
      expect(res.headers.get("content-type")).toBe(type);
      expect(res.headers.get("content-disposition")).toBe("attachment");
      expect(res.headers.get("content-security-policy")).toContain("sandbox");
      expect(res.headers.get("x-content-type-options")).toBe("nosniff");
    }
  );

  it("reads the media type past its parameters and case", async () => {
    expect((await serve("Image/PNG; charset=binary")).headers.get("content-disposition")).toBe("inline");
    expect((await serve("text/html; charset=utf-8")).headers.get("content-disposition")).toBe("attachment");
  });

  it.each([
    ["zh-CN", "需要有效的附件 ID"],
    ["en", "A valid attachment ID is required"],
  ])("explains an invalid attachment ID in %s", async (locale, message) => {
    const fetchSpy = vi.fn();
    vi.stubGlobal("fetch", fetchSpy);
    const response = await GET(
      new NextRequest("http://localhost/api/banks/b/attachments/bad", {
        headers: { cookie: `NEXT_LOCALE=${locale}` },
      }),
      { params: Promise.resolve({ bankId: "b", attachmentId: "bad" }) }
    );
    expect(response.status).toBe(400);
    expect((await response.json()).error).toBe(message);
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it.each([
    ["zh-CN", "获取附件失败"],
    ["en", "Failed to fetch attachment"],
  ])("explains an attachment service failure in %s", async (locale, message) => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("network error")));
    const consoleError = vi.spyOn(console, "error").mockImplementation(() => {});
    try {
      const response = await GET(
        new NextRequest("http://localhost/api/banks/b/attachments/0123456789ab", {
          headers: { cookie: `NEXT_LOCALE=${locale}` },
        }),
        { params: Promise.resolve({ bankId: "b", attachmentId: "0123456789ab" }) }
      );
      expect(response.status).toBe(500);
      expect((await response.json()).error).toBe(message);
    } finally {
      consoleError.mockRestore();
    }
  });

  it("preserves a 404 detail while hiding an upstream 500 stack trace", async () => {
    const request = new NextRequest("http://localhost/api/banks/b/attachments/0123456789ab");
    const params = { params: Promise.resolve({ bankId: "b", attachmentId: "0123456789ab" }) };
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json({ detail: "not found" }, { status: 404 })));
    const missing = await GET(request, params);
    expect(missing.status).toBe(404);
    expect(await missing.json()).toEqual({ detail: "not found" });

    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json({ detail: "private stack trace" }, { status: 500 })));
    const failed = await GET(request, params);
    expect(failed.status).toBe(500);
    expect(await failed.json()).toEqual({ error: "获取附件失败" });
  });
});
