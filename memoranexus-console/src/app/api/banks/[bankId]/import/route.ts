import { readUpstreamError, upstreamErrorResponse } from "@/lib/i18n/upstream-errors";
import { NextRequest, NextResponse } from "next/server";
import { localizeApiErrorPayload } from "@/lib/i18n/api-errors";
import { dataplaneBankUrl, getDataplaneHeaders } from "@/lib/memoranexus-sdk";

export async function POST(
  request: NextRequest,
  { params }: { params: Promise<{ bankId: string }> }
) {
  try {
    const { bankId } = await params;
    const body = await request.json();
    const dryRun = request.nextUrl.searchParams.get("dry_run") === "true";

    // Direct fetch since the SDK doesn't have this operation yet
    const url = dataplaneBankUrl(bankId, `/import${dryRun ? "?dry_run=true" : ""}`);
    const response = await fetch(url, {
      method: "POST",
      headers: getDataplaneHeaders({ "Content-Type": "application/json" }),
      body: JSON.stringify(body),
    });

    const data = response.ok ? await response.json() : await readUpstreamError(response);
    if (!response.ok) {
      return upstreamErrorResponse(
        request,
        response.status,
        data,
        "api.errors.banks.importTemplate"
      );
    }

    return NextResponse.json(data, { status: 200 });
  } catch (error) {
    console.error("Error importing bank template:", error);
    return NextResponse.json(
      localizeApiErrorPayload(request, {
        error: "Failed to import bank template",
        errorKey: "api.errors.banks.importTemplate",
      }),
      { status: 500 }
    );
  }
}
