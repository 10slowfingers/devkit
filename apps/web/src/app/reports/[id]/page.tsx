"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { CoachingReportView, type CoachingReportData } from "@/components/CoachingReportView";
import { FALLBACK_REPORT, fetchReport } from "@/lib/api";

export default function CoachingReportPage() {
  const params = useParams<{ id: string }>();
  const [report, setReport] = useState<CoachingReportData>({
    ...FALLBACK_REPORT,
    sessionId: params.id,
  });

  useEffect(() => {
    void fetchReport(params.id).then((loaded) => {
      if (loaded) setReport(loaded);
    });
  }, [params.id]);

  return (
    <div className="min-h-screen bg-canvas">
      <header className="border-b border-subtle bg-surface">
        <div className="mx-auto flex h-12 max-w-5xl items-center justify-between px-6 text-sm">
          <Link href="/" className="font-semibold text-primary">
            ● DevKit
          </Link>
          <Link
            href="/setup"
            className="rounded-sm bg-accent px-3 py-1 text-xs font-medium text-canvas"
          >
            Yeni Pratik
          </Link>
        </div>
      </header>
      <CoachingReportView report={report} locale="tr" />
    </div>
  );
}
