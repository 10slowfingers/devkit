"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { CheckCircle2, Loader2 } from "lucide-react";
import { fetchReport } from "@/lib/api";

const STEPS = [
  "1. Gizli testler ve son kontroller",
  "2. Olay ve transkript kanıtlarının toplanması",
  "3. Rubrik değerlendirmesi ve kanıt doğrulaması",
  "4. Koçluk raporunun hazırlanması",
];

export default function GradingProgressPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const [stepIdx, setStepIdx] = useState(1);

  useEffect(() => {
    const timer = setInterval(() => {
      setStepIdx((prev) => (prev < 3 ? prev + 1 : prev));
    }, 800);

    const poll = setTimeout(async () => {
      await fetchReport(params.id);
      router.push(`/reports/${params.id}`);
    }, 1800);

    return () => {
      clearInterval(timer);
      clearTimeout(poll);
    };
  }, [params.id, router]);

  return (
    <div className="flex min-h-screen items-center justify-center bg-canvas px-6 text-primary">
      <div className="w-full max-w-md rounded-md border border-subtle bg-surface p-6">
        <h1 className="text-lg font-semibold">Oturumun Değerlendiriliyor</h1>
        <p className="mt-1 text-xs text-muted">Tahmini kalan süre: ~45 saniye</p>

        <ul className="mt-6 space-y-3 text-sm">
          {STEPS.map((label, idx) => {
            const done = idx < stepIdx;
            const active = idx === stepIdx;
            return (
              <li key={label} className="flex items-center gap-2.5 text-xs">
                {done ? (
                  <CheckCircle2 className="h-4 w-4 text-status-success" aria-hidden="true" />
                ) : active ? (
                  <Loader2 className="h-4 w-4 animate-spin text-accent" aria-hidden="true" />
                ) : (
                  <span className="h-4 w-4 rounded-full border border-subtle" aria-hidden="true" />
                )}
                <span className={done || active ? "text-primary" : "text-muted"}>{label}</span>
              </li>
            );
          })}
        </ul>
      </div>
    </div>
  );
}
