import { readUpstreamError, upstreamErrorResponse } from "@/lib/i18n/upstream-errors";
import { NextRequest, NextResponse } from "next/server";
import { localizeApiErrorPayload } from "@/lib/i18n/api-errors";
import { dataplaneBankUrl, getDataplaneHeaders } from "@/lib/memoranexus-sdk";

export async function GET(
  request: NextRequest,
  { params }: { params: Promise<{ agentId: string }> }
) {
  try {
    const { agentId } = await params;
    const period = request.nextUrl.searchParams.get("period") || "7d";
    const timeField = request.nextUrl.searchParams.get("time_field") || "created_at";
    const url = dataplaneBankUrl(
      agentId,
      `/stats/memories-timeseries?period=${encodeURIComponent(period)}&time_field=${encodeURIComponent(timeField)}`
    );
    const upstream = await fetch(url, { headers: getDataplaneHeaders() });
    const body = upstream.ok ? await upstream.json() : await readUpstreamError(upstream);
    if (!upstream.ok)
      return upstreamErrorResponse(
        request,
        upstream.status,
        body,
        "api.errors.stats.memoriesTimeseries"
      );
    return NextResponse.json(body, { status: upstream.status });
  } catch (error) {
    console.error("Error fetching memories timeseries:", error);
    return NextResponse.json(
      localizeApiErrorPayload(request, {
        error: "Failed to fetch memories timeseries",
        errorKey: "api.errors.stats.memoriesTimeseries",
      }),
      { status: 500 }
    );
  }
}
