"use client";

import { useRouter } from "next/navigation";
import { useTranslations } from "next-intl";

import type { BankKind } from "@/components/bank-kind-switch";
import { Sidebar, type SidebarItem } from "@/components/sidebar";
import { useFeatures } from "@/lib/features-context";
import { FEATURE_ICONS } from "@/lib/feature-icons";

const overviewPath = (kind: BankKind) => (kind === "memory" ? "/dashboard" : "/knowledge-banks");

/** Navigation that remains available before a particular bank is selected. */
export function OverviewSidebar({ kind }: { kind: BankKind }) {
  const router = useRouter();
  const t = useTranslations("knowledgeBanks.kindSwitch");
  const { features } = useFeatures();
  const items: SidebarItem<BankKind>[] = [
    { id: "memory", label: t("memory"), icon: FEATURE_ICONS.memoryBanks },
  ];
  if (features?.knowledge_banks) {
    items.push({ id: "knowledge", label: t("knowledge"), icon: FEATURE_ICONS.knowledgeBanks });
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
