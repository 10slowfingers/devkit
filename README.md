# DevKit

Ses-öncelikli, gerçek izole sandbox altyapılı yazılım mühendisliği mülakat simülatörü (Live Coding, Behavioral, System Design, Production Incident ER).

## Dokümantasyon Haritası

Kodlamadan önce ilgili referans dokümanlarına göz atın:

- **Ürün Vizyonu & Faz Planı:** [docs/devkit-mulakat-proje-dokumani.md](docs/devkit-mulakat-proje-dokumani.md)
- **Teknik Mimari & Sözleşmeler:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **Arayüz Tasarım Sistemi & Wireframe'ler:** [docs/DESIGN.md](docs/DESIGN.md)
- **Eleştirel Mimari Analiz (v1 → v2):** [docs/mimari-analiz-ve-degisiklikler.md](docs/mimari-analiz-ve-degisiklikler.md)
- **Geliştirme, TDD, Commit & Conflict Kuralları:** [AGENTS.md](AGENTS.md)

---

## Gerekli Araçlar (Kim Hangisini Kurmalı?)

| Araç | Minimum Sürüm | Kim Kurmalı? | Amaç |
|---|---|---|---|
| **Git + GitHub CLI (`gh`)** | Git 2.40+, `gh` 2.40+ | **Herkes** | Dal/PR yönetimi |
| **Docker + Docker Compose** | Docker 24+ / Compose v2 | **Herkes** | Yerel PostgreSQL, Redis, MinIO, LiveKit |
| **Node.js + `pnpm` / `pnx`** | Node 22+, `pnpm` 10+ | **Herkes** (`apps/web`, `packages/event-schema`) | Frontend ve şema paketleri (`npm`, `npx`, `yarn` kullanma — `npx` yerine `pnx` kullan) |
| **`uv`** | 0.5+ (Python 3.12+) | **Backend / AI** (`api`, `voice-agent`, `grader`) | Python bağımlılıkları ve `pytest` (`pip` kullanma) |
| **`bru` (Bruno CLI)** | 2+ | **Backend / API Test** | `tests/bruno/` API sözleşme testleri |
| **Go (`go`)** | 1.23+ | **`services/sandbox-orch`** | Sandbox Gateway & Orkestratör |
| **`runsc` (gVisor)** | Son sürüm | **Linux / WSL2 sandbox çalıştıranlar** | İzole kod çalıştırma runtime'ı (aşağıdaki OS notlarına bakın) |

---

## İşletim Sistemine Göre Kurulum

### 1. Linux (Arch / Ubuntu / Debian)

```bash
# Node/pnpm, uv, Go, GitHub CLI, Docker (dağıtım paket yöneticisiyle veya resmi script ile)
# Örnek: uv ve pnpm
curl -LsSf https://astral.sh/uv/install.sh | sh
corepack enable && corepack prepare pnpm@latest --activate
pnpm add -g @usebruno/cli
```

**gVisor (`runsc`) — Resmi Binary Kurulumu (AUR/paru kullanmayın, eski kalabiliyor):**
```bash
ARCH=$(uname -m)
URL="https://storage.googleapis.com/gvisor/releases/release/latest/${ARCH}"
mkdir -p /tmp/gvisor-install && cd /tmp/gvisor-install
curl -fSL -O "${URL}/gvisor.tar.zstd" -O "${URL}/gvisor.tar.zstd.sha512"
sha512sum -c gvisor.tar.zstd.sha512
sudo tar --zstd -xf gvisor.tar.zstd -C /usr/local/bin
sudo /usr/local/bin/runsc install
sudo systemctl restart docker
rm -rf /tmp/gvisor-install

# Doğrulama
docker run --rm --runtime=runsc hello-world
```

---

### 2. macOS (Apple Silicon / Intel)

```bash
# Homebrew ile temel araçlar
brew install git gh node@22 pnpm uv go
brew install --cask docker   # veya daha hafif alternatif: brew install --cask orbstack

# Bruno CLI
pnpm add -g @usebruno/cli
```

> **macOS & `runsc` (gVisor) Notu:** `runsc` Linux çekirdeği gerektirdiği için macOS'ta doğrudan çalışmaz.
> - Frontend (`apps/web`), `services/api`, `services/voice-agent` veya `services/grader` geliştirirken `runsc` kurmanıza gerek yoktur.
> - Yerel ortamda `services/sandbox-orch` entegrasyonunu çalıştırmak isterseniz iki seçenek vardır:
>   1. **Hızlı yerel dev (önerilen):** Yalnızca yerel geliştirme için `SANDBOX_RUNTIME=runc` ortam değişkeniyle çalıştırın (`--network=none` ve kaynak limitleri yine uygulanır; üretim/CI'da varsayılan her zaman `runsc`'dir).
>   2. **Gerçek gVisor:** `colima` veya `lima` Linux VM'i açıp yukarıdaki Linux `runsc` kurulumunu VM içine kurabilirsiniz.

---

### 3. Windows 11 (WSL2 Zorunlu)

Windows 11'de dosya izleme hızı, LF satır sonları ve Docker/Linux araç uyumu için projeyi **mutlaka WSL2 (Ubuntu) içine** klonlayın (`/mnt/c/` altına değil, `~/projects/devkit` gibi Linux dosya sistemine).

1. **PowerShell (Yönetici) ile WSL2 kurun:**
   ```powershell
   wsl --install -d Ubuntu
   ```
2. **Docker seçimi:**
   - **Seçenek A (Kolay):** Windows'ta **Docker Desktop** kurun → *Settings → Resources → WSL Integration* altından Ubuntu dağıtımını açın. (Bu seçenekte yerel sandbox testi için macOS'taki gibi `SANDBOX_RUNTIME=runc` kullanabilirsiniz.)
   - **Seçenek B (Tam `runsc` / gVisor desteği):** Docker Desktop yerine doğrudan WSL2 Ubuntu içine native **Docker Engine** + yukarıdaki Linux **`runsc`** kurulumunu yapın (`systemd=true` ile `/etc/wsl.conf`).
3. **WSL2 Ubuntu terminalinde araçları kurun:**
   ```bash
   sudo apt update && sudo apt install -y git curl ca-certificates zstd
   curl -LsSf https://astral.sh/uv/install.sh | sh
   # Node 22 + pnpm + Bruno CLI
   curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
   sudo apt install -y nodejs
   corepack enable && corepack prepare pnpm@latest --activate
   pnpm add -g @usebruno/cli
   # GitHub CLI
   sudo apt install -y gh
   # Go (yalnızca sandbox-orch geliştiriyorsanız: https://go.dev/dl/)
   ```
4. **Satır sonu (LF) ayarı:**
   ```bash
   git config --global core.autocrlf input
   ```

---

## Kurulum Doğrulama

Kendi terminalinizde (Windows 11'de WSL2 içinde) çalıştırın:

```bash
git --version
gh auth status
docker --version && docker compose version
node -v && pnpm -v
uv --version
bru --version
# sandbox-orch geliştiriyorsanız:
go version
runsc --version   # (Linux / WSL2 native Docker)
```

---

## Ekip Çalışma Kuralları (Özet)

Detaylar için [AGENTS.md](AGENTS.md) dosyasını okuyun:

- **Kapsam:** Önce **Faz 0 (MVP)** — Live Coding (Python/TS), 2D Behavioral, TR/EN sesli mülakatçı, Docker+gVisor sandbox, Redis Streams, deterministik Hint Rule Engine, Grader, B2C koçluk raporu.
- **TDD (Red → Green → Refactor):** Yeni özellik/hata düzeltmesi için önce başarısız testi (`uv run pytest`, `pnpm test`, `go test ./...`, `bru run`) yazıp çalıştırın, sonra minimum kodu yazın.
- **Commit Standardı:** Conventional Commits (`feat(api): ...`, `fix(web): ...`, `test(bruno): ...`, `docs(repo): ...`).
- **Dallar & PR:** `main`'e doğrudan `force-push` yapılmaz; `<type>/<scope>-<slug>` dallarıyla çalışıp `gh pr create` ile küçük PR'lar açılır.
- **Conflict Çözümü:** Lockfile'ları (`pnpm-lock.yaml`, `uv.lock`, `go.sum`) elle birleştirmeyin — manifest'i çözüp paket yöneticisiyle yeniden üretin; tüm testler geçmeden merge/rebase bitirmeyin.
