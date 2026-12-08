import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { respondWithSdk, type SdkResult } from "@/lib/sdk-response";

const HTTP_OK = 200;
const HTTP_CREATED = 201;
const HTTP_UPSTREAM_503 = 503;
const HTTP_UPSTREAM_429 = 429;
const HTTP_UPSTREAM_500 = 500;
const HTTP_DEFAULT_FAILURE = 502;

function makeResponse(status: number): Response {
  return new Response(null, { status });
}

function ok<T>(data: T, status = HTTP_OK): SdkResult<T> {
  return { data, error: undefined, response: makeResponse(status) };
}

function fail(error: unknown, status: number): SdkResult<never> {
  return { data: undefined, error, response: makeResponse(status) };
}

describe("respondWithSdk", () => {
  let consoleErrorSpy: ReturnType<typeof vi.spyOn>;

  beforeEach(() => {
    consoleErrorSpy = vi.spyOn(console, "error").mockImplementation(() => {});
  });

  afterEach(() => {
    consoleErrorSpy.mockRestore();
  });

  describe("success path", () => {
    it("returns 200 with the data when result is successful", async () => {
      const data = { foo: "bar", count: 42 };
      const response = respondWithSdk(ok(data), "Failed to fetch foo");
      expect(response.status).toBe(HTTP_OK);
      await expect(response.json()).resolves.toEqual(data);
      expect(consoleErrorSpy).not.toHaveBeenCalled();
    });

    it("honors custom success status (e.g. 201 for creates)", async () => {
      const data = { id: "new-resource" };
      const response = respondWithSdk(ok(data), "Failed to create", HTTP_CREATED);
      expect(response.status).toBe(HTTP_CREATED);
      await expect(response.json()).resolves.toEqual(data);
    });

    it("returns 200 with array data", async () => {
      const data = [{ id: 1 }, { id: 2 }];
      const response = respondWithSdk(ok(data), "Failed to list");
      expect(response.status).toBe(HTTP_OK);
      await expect(response.json()).resolves.toEqual(data);
    });

    it("returns 200 with empty-object data (not treated as failure)", async () => {
      const data = {};
      const response = respondWithSdk(ok(data), "Failed to fetch");
      expect(response.status).toBe(HTTP_OK);
      await expect(response.json()).resolves.toEqual(data);
    });
  });

  describe("failure path", () => {
    it.each([
      [
        "Failed to test bank LLM connectivity",
        "测试模型连接失败",
        "Failed to test model connectivity",
      ],
      [
        "Failed to fetch knowledge bank config",
        "获取文档库配置失败",
        "Failed to fetch knowledge bank config",
      ],
      ["Failed to search knowledge bank", "搜索文档库失败", "Failed to search knowledge bank"],
      ["Failed to list knowledge banks", "获取文档库列表失败", "Failed to list knowledge banks"],
      ["Failed to get observation tree", "列出观察失败", "Failed to list observations"],
    ])("localizes %s while preserving upstream detail", async (label, expectedZh, expectedEn) => {
      const response = respondWithSdk(
        fail({ detail: "original detail" }, HTTP_UPSTREAM_429),
        label,
        {
          request: new Request("http://localhost", { headers: { cookie: "NEXT_LOCALE=zh-CN" } }),
        }
      );
      const body = await response.json();
      expect(body.error).toBe(expectedZh);
      expect(body.details).toBe("original detail");

      const english = respondWithSdk(
        fail({ detail: "original detail" }, HTTP_UPSTREAM_429),
        label,
        {
          request: new Request("http://localhost", { headers: { cookie: "NEXT_LOCALE=en" } }),
        }
      );
      expect((await english.json()).error).toBe(expectedEn);
    });

    it("does NOT throw TypeError when SDK returns undefined data (regression for upstream bug)", () => {
      // The original bug: NextResponse.json(undefined, ...) throws
      // `TypeError: Value is not JSON serializable`. This helper must short-
      // circuit before reaching that call site, so no throw should escape.
      expect(() =>
        respondWithSdk(fail({ detail: "boom" }, HTTP_UPSTREAM_500), "Failed to fetch stats")
      ).not.toThrow();
    });

    it("passes the upstream HTTP status through (5xx)", async () => {
      const response = respondWithSdk(
        fail({ detail: "internal server error" }, HTTP_UPSTREAM_500),
        "Failed to fetch stats"
      );
      expect(response.status).toBe(HTTP_UPSTREAM_500);
    });

    it("passes the upstream HTTP status through (503)", async () => {
      const response = respondWithSdk(
        fail({ detail: "unavailable" }, HTTP_UPSTREAM_503),
        "Failed to fetch banks"
      );
      expect(response.status).toBe(HTTP_UPSTREAM_503);
    });

    it("passes the upstream HTTP status through (429)", async () => {
      const response = respondWithSdk(
        fail({ detail: "rate limited" }, HTTP_UPSTREAM_429),
        "Failed to reflect"
      );
      expect(response.status).toBe(HTTP_UPSTREAM_429);
    });

    it("includes upstream error detail in the response body for 4xx responses", async () => {
      const upstreamError = { detail: "Invalid retain config" };
      const response = respondWithSdk(
        fail(upstreamError, HTTP_UPSTREAM_429),
        "Failed to update bank config"
      );
      const body = await response.json();
      expect(body).toEqual({
        error: "更新记忆库配置失败",
        details: "Invalid retain config",
        upstream: {
          status: HTTP_UPSTREAM_429,
          detail: upstreamError,
        },
      });
    });

    it("localizes audit entry failures for both locales without losing 4xx detail", async () => {
      for (const [locale, title] of [
        ["zh-CN", "获取审计日志条目失败"],
        ["en", "Failed to get audit log entry"],
      ]) {
        const request = { headers: new Headers({ cookie: `NEXT_LOCALE=${locale}` }) };
        const response = respondWithSdk(
          fail({ detail: "audit record missing" }, 404),
          "Failed to get audit log entry",
          { request }
        );
        expect(response.status).toBe(404);
        expect(await response.json()).toMatchObject({
          error: title,
          details: "audit record missing",
        });
      }
    });

    it("does not expose upstream error detail in the response body for 5xx responses", async () => {
      const response = respondWithSdk(
        fail(new Error("ECONNREFUSED"), HTTP_UPSTREAM_503),
        "Failed to fetch stats"
      );
      const body = await response.json();
      expect(body.details).toBeNull();
      expect(body.upstream.detail).toBeNull();
    });

    it("passes a 503's reason on when the caller exposes it, and only a 503's", async () => {
      const unavailable = respondWithSdk(
        fail({ detail: "knowledge embedder unavailable" }, HTTP_UPSTREAM_503),
        "Failed to search knowledge bank",
        { exposeUnavailable: true }
      );
      expect(unavailable.status).toBe(HTTP_UPSTREAM_503);
      expect((await unavailable.json()).details).toBe("knowledge embedder unavailable");

      const crashed = respondWithSdk(
        fail({ detail: "Traceback ..." }, HTTP_UPSTREAM_500),
        "Failed to search knowledge bank",
        { exposeUnavailable: true }
      );
      expect((await crashed.json()).details).toBeNull();
    });

    it("logs the upstream status and error to console.error", () => {
      const upstreamError = { detail: "boom" };
      respondWithSdk(fail(upstreamError, HTTP_UPSTREAM_500), "Failed to fetch stats");
      expect(consoleErrorSpy).toHaveBeenCalledWith("Failed to fetch stats:", {
        upstreamStatus: HTTP_UPSTREAM_500,
        upstreamError,
      });
    });

    it("falls back to 502 when result has no Response (network-level failure)", async () => {
      // SDK call resolved but neither data nor a usable Response — treat as
      // "couldn't reach upstream" rather than masking as 500 (which implies
      // upstream answered).
      const result: SdkResult<unknown> = {
        data: undefined,
        error: new Error("ECONNREFUSED"),
      };
      const response = respondWithSdk(result, "Failed to reach API");
      expect(response.status).toBe(HTTP_DEFAULT_FAILURE);
      const body = await response.json();
      expect(body.upstream.status).toBe(HTTP_DEFAULT_FAILURE);
    });

    it("treats undefined data + undefined error as a failure (defensive)", async () => {
      // Should not happen with a well-behaved SDK, but if both are missing we
      // can't return undefined as JSON — treat as failure so the route doesn't
      // silently 200 with `null`.
      const result: SdkResult<unknown> = {
        data: undefined,
        error: undefined,
        response: makeResponse(HTTP_UPSTREAM_503),
      };
      const response = respondWithSdk(result, "Failed to fetch");
      expect(response.status).toBe(HTTP_UPSTREAM_503);
      const body = await response.json();
      expect(body.error).toBe("Failed to fetch");
      expect(body.details).toBeNull();
      expect(body.upstream.detail).toBeNull();
    });
  });
});
