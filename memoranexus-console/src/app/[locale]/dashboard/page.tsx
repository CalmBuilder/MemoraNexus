"use client";

import { useEffect } from "react";
import { BankSelector } from "@/components/bank-selector";
import { BanksOverview } from "@/components/banks-overview";
import { OverviewSidebar } from "@/components/overview-sidebar";
import { useBank } from "@/lib/bank-context";

export default function DashboardPage() {
  const { setCurrentBank } = useBank();

  // This page is the "all banks" view, so nothing is selected while it is open.
  // The selection survives navigating back here from a bank page otherwise, and the
  // header would keep offering bank-scoped actions for a bank that is not on screen.
  useEffect(() => {
    setCurrentBank(null);
  }, [setCurrentBank]);

  return (
    <div className="h-dvh overflow-hidden bg-background flex flex-col">
      <div className="shrink-0">
        <BankSelector showOverviewNavigation />
      </div>
      <div className="flex flex-1 min-h-0 overflow-hidden">
        <OverviewSidebar kind="memory" />
        <main className="flex-1 min-w-0 overflow-y-auto">
          <BanksOverview />
        </main>
      </div>
    </div>
  );
}
