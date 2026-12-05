"use client";

import { useEffect, useState, type ReactNode } from "react";
import { Monitor } from "lucide-react";
import { t, type Locale } from "@/lib/i18n";

export interface DesktopGuardProps {
  children: ReactNode;
  locale: Locale;
  viewportWidth?: number;
}

export function DesktopGuard({ children, locale, viewportWidth }: DesktopGuardProps) {
  const [measuredWidth, setMeasuredWidth] = useState<number>(viewportWidth ?? 1440);

  useEffect(() => {
    if (viewportWidth !== undefined) {
      setMeasuredWidth(viewportWidth);
      return;
    }
    const update = () => setMeasuredWidth(window.innerWidth);
    update();
    window.addEventListener("resize", update);
    return () => window.removeEventListener("resize", update);
  }, [viewportWidth]);

  const width = viewportWidth ?? measuredWidth;

  if (width < 1280) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-canvas p-6 text-primary">
        <div className="max-w-md rounded-lg border border-subtle bg-surface p-6 text-center">
          <Monitor className="mx-auto mb-3 h-8 w-8 text-accent" aria-hidden="true" />
          <p className="text-sm leading-relaxed text-primary">{t(locale, "desktopRequired")}</p>
        </div>
      </div>
    );
  }

  return <>{children}</>;
}
