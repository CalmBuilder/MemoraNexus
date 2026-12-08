"use client";

import { useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { Brain, Library } from "lucide-react";

import type { BankKind } from "@/components/bank-kind-switch";
import { Sidebar, type SidebarItem } from "@/components/sidebar";
import { useFeatures } from "@/lib/features-context";

const overviewPath = (kind: BankKind) =>
  kind === "memory" ? "/dashboard" : "/knowledge-banks";

/** Navigation that remains available before a particular bank is selected. */
export function OverviewSidebar({ kind }: { kind: BankKind }) {
  const router = useRouter();
  const t = useTranslations("knowledgeBanks.kindSwitch");
  const { features } = useFeatures();
  const items: SidebarItem<BankKind>[] = [
    { id: "memory", label: t("memory"), icon: Brain },
  ];
  if (features?.knowledge_banks) {
    items.push({ id: "knowledge", label: t("knowledge"), icon: Library });
  }

  return (
    <Sidebar
      currentTab={kind}
      onTabChange={(next) => {
        if (next !== kind) router.push(overviewPath(next));
      }}
      items={items}
      hrefFor={overviewPath}
      title={t("label")}
      description={t("label")}
      initiallyCollapsed={false}
    />
  );
}
