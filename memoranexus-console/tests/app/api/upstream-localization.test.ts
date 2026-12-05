import { NextRequest } from "next/server";
import { afterEach, describe, expect, it, vi } from "vitest";

vi.mock("@/lib/memoranexus-sdk", () => ({
  dataplaneBankUrl: (bank: string, path: string) => `http://dataplane/${bank}${path}`,
  getDataplaneHeaders: () => ({}),
}));

import { GET as getChunks } from "@/app/api/documents/chunks/route";
import { GET as getStats } from "@/app/api/stats/[agentId]/summary/route";
import { GET as getStatsTimeseries } from "@/app/api/stats/[agentId]/memories-timeseries/route";
import { POST as cloneBank } from "@/app/api/banks/[bankId]/clone/route";
import { GET as exportBank } from "@/app/api/banks/[bankId]/export/route";
import { POST as importBank } from "@/app/api/banks/[bankId]/import/route";
import { upstreamErrorResponse } from "@/lib/i18n/upstream-errors";

const chunksUrl = "http://localhost/api/documents/chunks?bank_id=b1&document_id=d1";

function request(url: string, locale?: string): NextRequest {
  return new NextRequest(
    url,
    locale ? { headers: { cookie: `NEXT_LOCALE=${locale}` } } : undefined
  );
}

afterEach(() => vi.restoreAllMocks());

describe("upstream error localization", () => {
  it("adds a Chinese operation title while preserving a raw 400 detail", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      new Response(JSON.stringify({ detail: "document has no chunks", code: "NO_CHUNKS" }), {
        status: 400,
      })
    );

    const response = await getChunks(request(chunksUrl));
    expect(response.status).toBe(400);
    expect(decodeURIComponent(response.headers.get("x-memoranexus-error-title") || "")).toBe(
      "获取文档分块失败"
    );
    expect(await response.json()).toEqual({ detail: "document has no chunks", code: "NO_CHUNKS" });
  });

  it("uses the selected English locale and retains structured error details", async () => {
    const detail = { violations: [{ message: "restricted tag" }], count: 1 };
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      new Response(JSON.stringify({ detail }), { status: 429 })
    );

    const response = await getChunks(request(chunksUrl, "en"));
    expect(response.status).toBe(429);
    expect(decodeURIComponent(response.headers.get("x-memoranexus-error-title") || "")).toBe(
      "Failed to fetch document chunks"
    );
    expect(await response.json()).toEqual({ detail });
  });

  it("does not replace an existing upstream error code", async () => {
    const input = { error: "BANK_EXISTS", detail: "Target bank already exists" };
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      new Response(JSON.stringify(input), { status: 409 })
    );
    const req = new NextRequest("http://localhost/api/banks/b1/clone", {
      method: "POST",
      headers: { "content-type": "application/json", cookie: "NEXT_LOCALE=zh-CN" },
      body: JSON.stringify({ target_bank_id: "b2" }),
    });

    const response = await cloneBank(req, { params: Promise.resolve({ bankId: "b1" }) });
    expect(response.status).toBe(409);
    expect(decodeURIComponent(response.headers.get("x-memoranexus-error-title") || "")).toBe(
      "克隆记忆库失败"
    );
    expect(await response.json()).toEqual(input);
  });

  it("does not expose a non-JSON upstream 502 response", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      new Response("unparseable private body", { status: 502, statusText: "Bad Gateway" })
    );

    const response = await getChunks(request(chunksUrl, "en"));
    expect(response.status).toBe(502);
    expect(decodeURIComponent(response.headers.get("x-memoranexus-error-title") || "")).toBe(
      "Failed to fetch document chunks"
    );
    expect(await response.json()).toEqual({ error: "Failed to fetch document chunks" });
  });

  it("localizes stats failures without changing successful payloads", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    fetchSpy.mockResolvedValueOnce(
      new Response(JSON.stringify({ detail: "not ready" }), { status: 503 })
    );
    const bad = await getStats(request("http://localhost/api/stats/b1/summary"), {
      params: Promise.resolve({ agentId: "b1" }),
    });
    expect(bad.status).toBe(503);
    expect(decodeURIComponent(bad.headers.get("x-memoranexus-error-title") || "")).toBe(
      "获取统计摘要失败"
    );
    expect(await bad.json()).toEqual({ error: "获取统计摘要失败" });

    const data = { documents: 3, bank_id: "b1" };
    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify(data), { status: 200 }));
    const good = await getStats(request("http://localhost/api/stats/b1/summary"), {
      params: Promise.resolve({ agentId: "b1" }),
    });
    expect(good.status).toBe(200);
    expect(await good.json()).toEqual(data);
  });

  it.each([
    { path: "summary", handler: getStats, status: 502 },
    { path: "memories-timeseries", handler: getStatsTimeseries, status: 503 },
  ])("keeps the upstream status for a non-JSON stats $path failure", async ({
    path,
    handler,
    status,
  }) => {
    const secret = "private upstream failure";
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(new Response(secret, { status }));

    const response = await handler(request(`http://localhost/api/stats/b1/${path}`, "en"), {
      params: Promise.resolve({ agentId: "b1" }),
    });
    expect(response.status).toBe(status);
    const title = decodeURIComponent(response.headers.get("x-memoranexus-error-title") || "");
    const text = await response.text();
    expect(JSON.parse(text)).toEqual({ error: title });
    expect(text).not.toContain(secret);
  });

  it.each([
    { operation: "export", handler: exportBank, status: 502 },
    { operation: "import", handler: importBank, status: 503 },
  ])("keeps a non-JSON $operation failure status without exposing details", async ({
    operation,
    handler,
    status,
  }) => {
    const secret = "private bank operation failure";
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(new Response(secret, { status }));
    const req = new NextRequest(`http://localhost/api/banks/b1/${operation}`, {
      method: operation === "import" ? "POST" : "GET",
      headers: { cookie: "NEXT_LOCALE=en", "content-type": "application/json" },
      ...(operation === "import" ? { body: JSON.stringify({}) } : {}),
    });

    const response = await handler(req, { params: Promise.resolve({ bankId: "b1" }) });
    expect(response.status).toBe(status);
    const title = decodeURIComponent(response.headers.get("x-memoranexus-error-title") || "");
    const text = await response.text();
    expect(JSON.parse(text)).toEqual({ error: title });
    expect(text).not.toContain(secret);
  });

  it.each([
    {
      name: "stats summary",
      run: () =>
        getStats(request("http://localhost/api/stats/b1/summary"), {
          params: Promise.resolve({ agentId: "b1" }),
        }),
    },
    {
      name: "stats timeseries",
      run: () =>
        getStatsTimeseries(request("http://localhost/api/stats/b1/memories-timeseries"), {
          params: Promise.resolve({ agentId: "b1" }),
        }),
    },
    {
      name: "bank export",
      run: () =>
        exportBank(request("http://localhost/api/banks/b1/export"), {
          params: Promise.resolve({ bankId: "b1" }),
        }),
    },
    {
      name: "bank import",
      run: () =>
        importBank(
          new NextRequest("http://localhost/api/banks/b1/import", {
            method: "POST",
            headers: { "content-type": "application/json" },
            body: "{}",
          }),
          { params: Promise.resolve({ bankId: "b1" }) }
        ),
    },
  ])("preserves a text/plain 400 detail for $name", async ({ run }) => {
    const detail = "原始错误：memory bank is not ready";
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      new Response(detail, {
        status: 400,
        statusText: "Bad Request",
        headers: { "content-type": "text/plain; charset=utf-8" },
      })
    );

    const response = await run();
    expect(response.status).toBe(400);
    expect(await response.json()).toEqual({ detail });
  });

  it("preserves a structured JSON 4xx failure", async () => {
    const detail = { error: "INVALID_TEMPLATE", detail: { field: "schema" } };
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      new Response(JSON.stringify(detail), { status: 422 })
    );
    const req = new NextRequest("http://localhost/api/banks/b1/import", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: "{}",
    });

    const response = await importBank(req, { params: Promise.resolve({ bankId: "b1" }) });
    expect(response.status).toBe(422);
    expect(await response.json()).toEqual(detail);
  });

  it("redacts a structured JSON 503 from the stats route", async () => {
    const secret = "private nested stack trace";
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      new Response(JSON.stringify({ detail: { stack: secret }, error: secret }), { status: 503 })
    );

    const response = await getStats(request("http://localhost/api/stats/b1/summary", "en"), {
      params: Promise.resolve({ agentId: "b1" }),
    });
    expect(response.status).toBe(503);
    const title = decodeURIComponent(response.headers.get("x-memoranexus-error-title") || "");
    expect(title).toBeTruthy();
    expect(title).not.toContain(secret);
    const text = await response.text();
    expect(JSON.parse(text)).toEqual({ error: title });
    expect(text).not.toContain(secret);
  });

  it.each([
    { locale: "zh-CN", title: "获取文档分块失败" },
    { locale: "en", title: "Failed to fetch document chunks" },
  ])("returns a safe upstream 500 body in $locale", async ({ locale, title }) => {
    const secret = "private database stack trace";
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      new Response(JSON.stringify({ detail: secret }), { status: 500 })
    );

    const response = await getChunks(request(chunksUrl, locale));
    expect(response.status).toBe(500);
    expect(decodeURIComponent(response.headers.get("x-memoranexus-error-title") || "")).toBe(
      title
    );
    const text = await response.text();
    expect(JSON.parse(text)).toEqual({ error: title });
    expect(text).not.toContain(secret);
  });

  it("preserves the shape of a non-object JSON error", async () => {
    const response = upstreamErrorResponse(
      request(chunksUrl, "en"),
      422,
      ["bad input"],
      "api.errors.documents.chunks"
    );
    expect(response.status).toBe(422);
    expect(decodeURIComponent(response.headers.get("x-memoranexus-error-title") || "")).toBe(
      "Failed to fetch document chunks"
    );
    expect(await response.json()).toEqual(["bad input"]);
  });
});
