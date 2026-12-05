import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "DevKit — Ses-Öncelikli Mühendislik Mülakat Simülatörü",
  description:
    "Gerçek sandbox altyapılı, sesli AI mülakatçı ve kanıta dayalı değerlendirme platformu.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="tr" className="dark">
      <body className="min-h-screen bg-canvas text-primary antialiased">{children}</body>
    </html>
  );
}
