import Link from "next/link";
import { ArrowRight, Code2, Mic, ShieldAlert } from "lucide-react";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-canvas text-primary">
      <header className="border-b border-subtle bg-surface">
        <div className="mx-auto flex h-14 max-w-6xl items-center justify-between px-6">
          <div className="flex items-center gap-2 font-semibold">
            <span className="h-2.5 w-2.5 rounded-full bg-accent" aria-hidden="true" />
            <span>DevKit</span>
          </div>
          <nav className="flex items-center gap-6 text-sm text-muted">
            <Link href="/setup" className="hover:text-primary">
              Modlar
            </Link>
            <Link
              href="/setup"
              className="rounded-sm bg-accent px-3.5 py-1.5 text-xs font-medium text-canvas"
            >
              Ücretsiz Pratik Başlat
            </Link>
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-20">
        <div className="max-w-2xl">
          <h1 className="text-4xl font-bold tracking-tight text-primary sm:text-5xl">
            Gerçek Kod, Gerçek Altyapı. Sesli AI Mühendislik Mülakatı.
          </h1>
          <p className="mt-5 text-base leading-relaxed text-muted">
            Kod yazarken sözünü kesmeyen, terminalini ve mimarini gören, kanıta dayalı koçluk
            raporu sunan mühendislik mülakat simülatörü.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link
              href="/setup"
              className="inline-flex items-center gap-2 rounded-sm bg-accent px-5 py-2.5 text-sm font-medium text-canvas"
            >
              <span>Mülakat Başlat</span>
              <ArrowRight className="h-4 w-4" aria-hidden="true" />
            </Link>
          </div>
        </div>

        <section className="mt-16 grid gap-4 md:grid-cols-3">
          <div className="rounded-md border border-subtle bg-surface p-5">
            <Code2 className="mb-3 h-5 w-5 text-accent" aria-hidden="true" />
            <h2 className="text-sm font-semibold">Live Coding (gVisor)</h2>
            <p className="mt-1 text-xs leading-relaxed text-muted">
              Python ve TypeScript için izole unit test sandbox&apos;ı + deterministik gizli test
              doğrulaması.
            </p>
          </div>
          <div className="rounded-md border border-subtle bg-surface p-5">
            <Mic className="mb-3 h-5 w-5 text-status-success" aria-hidden="true" />
            <h2 className="text-sm font-semibold">Behavioral (TR / EN)</h2>
            <p className="mt-1 text-xs leading-relaxed text-muted">
              STAR çerçevesinde derinleştirici teknik liderlik ve mimari borç takip soruları.
            </p>
          </div>
          <div className="rounded-md border border-subtle bg-surface p-5 opacity-75">
            <ShieldAlert className="mb-3 h-5 w-5 text-status-warning" aria-hidden="true" />
            <h2 className="text-sm font-semibold">Incident ER (Faz 2)</h2>
            <p className="mt-1 text-xs leading-relaxed text-muted">
              vCluster + Kata üzerinde canlı K8s arıza enjeksiyonu ve SLO doğrulaması (yakında).
            </p>
          </div>
        </section>
      </main>
    </div>
  );
}
