"use client";

import { useEffect } from "react";
import { BankSelector } from "@/components/bank-selector";
import { KnowledgeBanksList } from "@/components/knowledge-banks-list";
import { OverviewSidebar } from "@/components/overview-sidebar";
import { useBank } from "@/lib/bank-context";

export default function KnowledgeBanksPage() {
  const { setCurrentBank } = useBank();

  // No memory bank is on screen here, so none stays selected in the header state.
  useEffect(() => {
    setCurrentBank(null);
  }, [setCurrentBank]);

  return (
    <div className="h-dvh overflow-hidden bg-background flex flex-col">
      <div className="shrink-0">
        <BankSelector kind="knowledge" showOverviewNavigation />
      </div>
      <div className="flex flex-1 min-h-0 overflow-hidden">
        <OverviewSidebar kind="knowledge" />
        <main className="flex-1 min-w-0 overflow-y-auto">
          <KnowledgeBanksList />
        </main>
      </div>
    </div>
  );
}
