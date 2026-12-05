# DevKit — Teknik Mimari Dokümanı (`ARCHITECTURE.md`)

**Sürüm:** v2 (Mimari Referans)  
**İlgili Dokümanlar:** Ürün & vizyon — [devkit-mulakat-proje-dokumani.md](devkit-mulakat-proje-dokumani.md) • Eleştirel mimari analiz ve değişiklik gerekçeleri — [mimari-analiz-ve-degisiklikler.md](mimari-analiz-ve-degisiklikler.md) • Arayüz tasarımı — [DESIGN.md](DESIGN.md)

---

## 1. Amaç ve Kapsam

Bu doküman, DevKit platformunun **tek teknik mimari referansıdır**. Ürün gereksinimlerini ve fazlı teslim hedeflerini tanımlayan [devkit-mulakat-proje-dokumani.md](devkit-mulakat-proje-dokumani.md) (v2) ve eleştirel kararları belgeleyen [mimari-analiz-ve-degisiklikler.md](mimari-analiz-ve-degisiklikler.md) ile tam uyumludur.

Kapsam: sistem sınırları, servis sorumlulukları, API/gRPC/WSS sözleşmeleri, tek sıralı olay modeli, oturum durum makinesi, PostgreSQL veri şeması, değerlendirme (Grader) hattı, güvenlik/izolasyon katmanları, dağıtım topolojisi, SLO'lar, hata modları ve Faz 0 (MVP) mimari dilimi.

---

## 2. Mimari İlkeler

1. **Sunucu-Otoriter Kanıt:** Değerlendirmeye giren test çalıştırma, terminal komutu, kod snapshot ve SLO doğrulama olayları istemciden değil, sunucu tarafındaki Sandbox Gateway ve orkestratörden üretilir.
2. **Tek Sıralı Olay Kaydı:** Tüm oturum olayları sunucu tarafından atanan monoton `seq` ve sunucu zaman damgası (`server_ts_ms`) ile tek bir `Redis Streams` (`session:{id}:events`) akışında birleşir; replay ve kanıt referansları bu kaynağa dayanır.
3. **Önce Deterministik, Sonra LLM:** Gizli test oranları, TTD/TTM süreleri, SLO uyumu ve ipucu tetikleyicileri deterministik kodla hesaplanır; LLM yalnızca muhakeme ve doğal dil üretiminde kullanılır.
4. **Cevap Sızdırmayan Persona:** Mülakatçı LLM'in sistem bağlamında referans çözüm asla yer almaz; yalnızca rubrik kriterleri ve deterministik Hint Rule Engine tarafından açılan kademeli ipucu yönlendirmeleri bulunur.
5. **Katmanlı İzolasyon:** Coding iş yükleri hızlı **gVisor** konteynerlerinde, tam çekirdek/K8s gerektiren Incident iş yükleri oturum başına **vCluster + Kata/Firecracker** içinde, gizli testler ise ayrı ağsız temiz sandbox'ta koşulur.
6. **On-Prem Uyumlu Sade Altyapı:** Ek stateful bağımlılıklardan kaçınılır (ör. Grader iş kuyruğu için PostgreSQL `SKIP LOCKED`), tüm depolama ve medya bileşenleri VPC/On-Prem içinde çalışabilir.
7. **Fazlı Teslim:** Çekirdek değer olan ses + çalışma alanı döngüsü (Faz 0) doğrulanmadan yüksek maliyetli Incident (Faz 2) ve Enterprise (Faz 3) katmanlarına geçilmez.

---

## 3. Sistem Bağlamı

```mermaid
flowchart LR
    Candidate["Aday (Tarayıcı / Lockdown İstemci)"]
    B2BUser["Recruiter / Hiring Manager (B2B Paneli)"]
    DevKit["DevKit Platformu"]
    STT["Harici STT / TTS Sağlayıcıları (Deepgram / Soniox / ElevenLabs / Cartesia)"]
    LLM["Harici veya On-Prem LLM (Persona LLM + Frontier Grader LLM)"]
    IdP["Kurumsal IdP (SAML 2.0 / OIDC / SCIM)"]
    ATS["ATS Sistemleri (Greenhouse / Lever / Ashby / Workday)"]
    Obj["Nesne Depolama (S3 / MinIO)"]

    Candidate -- "WebRTC Ses/Video/Ekran + HTTPS/WSS" --> DevKit
    B2BUser -- "HTTPS (Senaryo, Aday Yönetimi, Replay, Override)" --> DevKit
    DevKit -- "Streaming Ses Akışı" --> STT
    DevKit -- "Prompt + Bağlam / Kanıt Paketi" --> LLM
    IdP -- "Kimlik Doğrulama & Grup Senkronu" --> DevKit
    DevKit -- "Aday Daveti & Karar Özeti" --> ATS
    DevKit -- "Kayıtlar & Snapshot Artifact'leri" --> Obj
```

---

## 4. Konteyner Görünümü

```mermaid
flowchart TD
    FE["Frontend - apps/web (Next.js, 3D Oda + Monaco / React Flow / xterm.js, Edge Proctoring)"]
    LK["LiveKit SFU (Egress yalnızca B2B proctored)"]
    VA["Voice AI Worker - services/voice-agent (STT, Persona LLM, TTS, Hint Rule Engine, Context Builder)"]
    API["API & Control Plane - services/api (FastAPI: Auth/SSO/RBAC, LiveKit JWT, senaryo, kredi, oturum yaşam döngüsü, diyagram ve proctoring olay girişi)"]
    GW["Sandbox Gateway + Orchestrator - services/sandbox-orch (Go: WSS PTY/dosya/test, K8s Operator SandboxPool/SandboxClaim, gVisor Coding / Kata+vCluster Incident, Fault Injector, SLO Verifier, TTL Reaper)"]
    EV[("Session Event Log - Redis Streams session:id:events (sunucu seq + sunucu zamanı)")]
    GR["Grader & Replay - services/grader (Python, Postgres iş kuyruğu: deterministik toplayıcı, Frontier LLM, kanıt doğrulayıcı, proctoring correlator)"]
    DB[("PostgreSQL RLS + S3/MinIO")]

    FE -- "WebRTC ses/video/ekran" --> LK
    LK <--> VA
    FE -- "HTTPS / WSS: diyagram, aktivite, proctoring olayları" --> API
    FE -- "WSS: terminal PTY, dosya senkronu, test çalıştırma" --> GW
    API -- "gRPC: provision / claim / release" --> GW
    API --> EV
    GW -- "sunucu-otoriter olaylar: terminal, test, kod snapshot" --> EV
    VA -- "transkript, hint_used" --> EV
    EV -- "kritik olay push + rolling context" --> VA
    EV -- "oturum sonu: kalıcılaştırma + grading işi" --> GR
    GR --> DB
    API --> DB
```

*Not: İstemci telemetrisi LiveKit Data Channel'dan geçmez; Data Channel yalnızca ajan → UI ipuçları içindir.*

### Konteyner Açıklamaları

- **`apps/web`:** Next.js App Router tabanlı istemci; LiveKit WebRTC medya bağlantısını, Monaco / React Flow / xterm.js çalışma alanlarını ve tarayıcı içi MediaPipe proctoring telemetrisini yönetir.
- **LiveKit SFU (& Egress):** Düşük gecikmeli WebRTC ses/video yönlendirici. Egress kaydı yalnızca B2B proctored oturumlarda S3/MinIO'ya tam video/ekran yazar; B2C'de yalnızca ses kaydı tutulur.
- **`services/voice-agent`:** `livekit-agents` üzerinde çalışan modüler ses işçisi. Etkinlik-duyarlı sıra alma (turn-taking), TR/EN STT, Prompt Cache'li Persona LLM, deterministik Hint Rule Engine ve streaming TTS adımlarını yürütür.
- **`services/api`:** FastAPI kontrol düzlemi. Auth/SSO/SCIM/RBAC, senaryo kataloğu, kredi defteri (`reserve/capture/release`), oturum yaşam döngüsü ve istemci kaynaklı diyagram/aktivite/proctoring olay girişinden sorumludur.
- **`services/sandbox-orch`:** Go tabanlı Sandbox Gateway ve K8s orkestratörü. Adayın `xterm.js` PTY, dosya senkronu ve test çalıştırma WSS bağlantılarını doğrudan karşılar; `SandboxPool`/`SandboxClaim` CRD'leri ile Coding (`gVisor`) ve Incident (`vCluster + Kata`) ortamlarını yönetir.
- **Redis Streams (`session:{id}:events`):** Oturum sırasındaki tüm olayların tek sıralı akışı ve aktif oturum önbelleği.
- **`services/grader`:** PostgreSQL iş kuyruğu (`SKIP LOCKED`) tüketen Python değerlendirme işçisi. Oturum sonunda olayları kalıcılaştırır, gizli test/SLO sonuçlarını toplar, Frontier LLM (`N=3`) ile puanlar ve kanıt alıntılarını doğrular.
- **PostgreSQL + S3/MinIO:** RLS ile kiracı bazında izole ilişkisel veri ve ses/video/snapshot nesne depolaması.

---

## 5. Bileşen Sorumlulukları

| Servis / Bileşen | Dil / Çatı | Temel Sorumluluk | Sahip Olduğu Veri | Arayüzler |
|---|---|---|---|---|
| `apps/web` | TypeScript, Next.js, React, Tailwind | Hibrit UI (2D çalışma alanları + Faz 1 3D lobi), cihaz kontrolü, Edge MediaPipe proctoring, rapor/replay ekranları | İstemci UI durumu | WebRTC (LiveKit), HTTPS/WSS (`services/api`), WSS (`services/sandbox-orch`) |
| `services/api` | Python, FastAPI, Pydantic | Auth/SSO/RBAC, LiveKit & Gateway token üretimi, senaryo/rubrik yönetimi, oturum yaşam döngüsü, kredi işlemleri, ATS webhook | `organizations`, `users`, `scenarios`, `rubrics`, `interview_sessions`, `credit_ledger`, `ats_integrations`, `audit_logs` | REST/WSS (dış), gRPC istemcisi (`sandbox-orch`), Redis Streams yazıcısı, SQL (Postgres) |
| `services/voice-agent` | Python, `livekit-agents` | Activity-aware turn-taking, TR/EN STT, Context Builder, deterministik Hint Rule Engine, Persona LLM, TTS | Geçici konuşma belleği (stream'den rehydrate edilebilir) | LiveKit SFU (WebRTC + Data Channel), Redis Streams okuyucu/yazıcı, STT/LLM/TTS API'leri |
| `services/sandbox-orch` | Go, `client-go` / `controller-runtime` | Sandbox Gateway (PTY, dosya, public test WSS), K8s Operator (`SandboxPool`/`SandboxClaim`), gVisor & vCluster+Kata yönetimi, fault injection, SLO verifier, TTL reaper, gizli test koşumu | CRD durumları (`SandboxPool`, `SandboxClaim`), aktif pod/vCluster eşleşmeleri | WSS (istemci Gateway), gRPC sunucusu (`SandboxService`), Redis Streams yazıcısı, S3/MinIO (snapshot/test raporu) |
| `services/grader` | Python, Async Worker | Olayların Postgres/S3'e kalıcılaştırılması, deterministik metrik çıkarımı, Frontier LLM (`N=3`) puanlama, kanıt/alıntı doğrulama, proctoring korelasyonu | `session_events`, `session_artifacts`, `transcript_segments`, `evaluation_reports`, `rubric_scores` | Postgres `SKIP LOCKED` iş kuyruğu, Frontier LLM API, S3/MinIO |
| LiveKit SFU | Go (LiveKit) | WebRTC medya yönlendirme, Data Channel (ajan→UI), B2B proctored Egress | Medya oturumu durumu | WebRTC, LiveKit Server API, S3/MinIO (Egress) |
| Redis | Redis 7+ (Streams + AOF) | Sıralı oturum olay akışı (`session:{id}:events`), aktif oturum çalışma alanı bağlamı, rate limit | Geçici oturum akışları | Redis RESP |
| PostgreSQL | PostgreSQL 16+ (RLS) | Çok kiracılı ilişkisel kayıtlar, aylık partition'lı `session_events`, iş kuyruğu, değiştirilemez denetim kayıtları | Tüm kalıcı sistem kayıtları | SQL (TLS) |
| S3 / MinIO | S3 Uyumlu Nesne Depolama | Egress ses/video/ekran kayıtları, `session_artifacts` (kod/diyagram snapshot, gizli test raporu), büyük terminal çıktıları | İkili dosyalar ve büyük metin artifact'leri | S3 HTTPS API |

---

## 6. Arayüz Sözleşmeleri

### 6.1 Control Plane REST API (`services/api`)

Tüm uç noktalar `/v1` öneki altındadır; kimlik doğrulama Bearer JWT (oturum/kullanıcı kapsamlı) ile yapılır.

| Uç Nokta | Yöntem | Amaç | Girdi / Çıktı Özeti |
|---|---|---|---|
| `/v1/sessions` | `POST` | Yeni oturum başlatır, kredi `reserve` eder, sandbox hazırlar ve token'ları döner | Girdi: `scenario_version_id`, `mode`, `language` (`tr`\|`en`), `proctoring_level` • Çıktı: `session_id`, `status`, `livekit_token`, `gateway_token`, `gateway_wss_url` |
| `/v1/sessions/{id}` | `GET` | Oturum durumunu ve sandbox hazırlık ilerlemesini döner (lobi polling/SSE) | Çıktı: `status`, `sandbox_ready`, `ready_eta_seconds`, `expires_at` |
| `/v1/sessions/{id}/events` | `POST` | İstemci kaynaklı olayları (`diagram_diff`, `activity`, `proctoring_flag`) alır | Girdi: `type`, `client_ts_ms`, `payload` • Çıktı: `seq`, `server_ts_ms` |
| `/v1/sessions/{id}/end` | `POST` | Oturumu sonlandırır, gizli test ve grading işini kuyruğa alır | Çıktı: `status: "grading"`, `job_id` |
| `/v1/reports/{session_id}` | `GET` | Tamamlanmış koçluk veya Hiring Committee raporunu döner | Çıktı: `overall_score`, `recommendation`, `confidence`, `needs_human_review`, `rubric_scores[]`, `deterministic_metrics`, `artifacts[]` |
| `/v1/reports/{id}/override` | `POST` | B2B Hiring Manager onay/override kararını kaydeder (`EU AI Act` zorunluluğu) | Girdi: `decision`, `rationale` • Çıktı: güncellenmiş rapor + `audit_logs` kaydı |

### 6.2 gRPC `SandboxService` (`services/api` → `services/sandbox-orch`)

```protobuf
service SandboxService {
  rpc Provision(ProvisionRequest) returns (ProvisionResponse);      // Incident ön-hazırlık veya soğuk başlatma
  rpc Claim(ClaimRequest) returns (ClaimResponse);                  // Warm pool'dan gVisor Coding sandbox tahsisi
  rpc Release(ReleaseRequest) returns (ReleaseResponse);            // Oturum sonu veya iptalde kaynak iadesi
  rpc GetStatus(GetStatusRequest) returns (GetStatusResponse);      // Hazırlık durumu & sağlık kontrolü
  rpc RunHiddenTests(HiddenTestsRequest) returns (HiddenTestsResponse); // Son workspace snapshot üzerinde ağsız gizli test koşumu
  rpc InjectFault(InjectFaultRequest) returns (InjectFaultResponse);    // Incident senaryosu arıza scripti tetikleme
  rpc VerifySlo(VerifySloRequest) returns (VerifySloResponse);      // sustain_seconds boyunca SLO metrik doğrulaması
}
```

### 6.3 Sandbox Gateway WSS Kanalları (`services/sandbox-orch`)

Bağlantı el sıkışmasında `Authorization: Bearer <gateway_token>` doğrulanır. Token **oturum-kapsamlı** ve **kısa ömürlüdür** (15 dk TTL, oturum aktifken `services/api` üzerinden sessizce yenilenir).

- `wss://<gateway>/ws/sessions/{id}/pty` — Çift yönlü `xterm.js` PTY akışı; yürütülen komutlar ve kırpılmış stdout/stderr sunucu tarafından `terminal_cmd` olayı olarak Redis Streams'e yazılır.
- `wss://<gateway>/ws/sessions/{id}/fs` — Monaco dosya ağacı okuma/yazma ve debounce'lu sunucu-tarafı `code_diff` / `code_snapshot` üretimi.
- `wss://<gateway>/ws/sessions/{id}/tests` — Public unit test tetikleme ve gerçek çıkış kodu + stderr akışından `test_run` olayı üretimi.

### 6.4 LiveKit Data Channel (`services/voice-agent` → `apps/web`)

Yalnızca ajan → UI tek yönlü arayüz ipuçları taşınır (oturum kanıtı veya telemetri taşımaz):

- `agent_state`: `{"state": "listening" | "thinking" | "speaking" | "waiting_typing", "ts_ms": ...}`
- `highlight_lines`: `{"file": "solution.py", "start_line": 12, "end_line": 24}`
- `hint_shown`: `{"level": 1 | 2 | 3, "nudge": "..."}`

---

## 7. Olay Modeli

### 7.1 Ortak Olay Zarfı

Tüm olay tiplerinin şeması monorepo içindeki tek doğruluk kaynağı olan `packages/event-schema` altında **JSON Schema** olarak tanımlanır; TypeScript (`apps/web`), Python (`services/api`, `services/voice-agent`, `services/grader`) ve Go (`services/sandbox-orch`) modelleri buradan otomatik üretilir.

```json
{
  "session_id": "01JFA9X2M7Q8V3K9P1R4W6Z8YB",
  "seq": 142,
  "server_ts_ms": 1796452841205,
  "client_ts_ms": 1796452841120,
  "source": "sandbox",
  "type": "test_run",
  "payload": {
    "suite": "public",
    "passed": 14,
    "failed": 2,
    "duration_ms": 430,
    "stderr_excerpt": "AssertionError: expected capacity eviction order [2, 3]"
  }
}
```

- `source` değerleri: `client` | `sandbox` | `agent` | `system`.
- `seq` değeri `Redis Streams` girişinde atomik sayaç/stream sırasıyla sunucu tarafından atanır; istemci saatine güvenilmez (`client_ts_ms` yalnızca gecikme telemetrisi için opsiyoneldir).

### 7.2 Olay Tipleri Kataloğu

| `type` | Yetkili `source` | Postgres/S3'e Kalıcılaşır mı? | Voice Agent İçin Kritik Push mu? | Açıklama |
|---|---|---|---|---|
| `code_diff` | `sandbox` | Evet (`session_events`) | Hayır (Rolling Context) | Debounce edilmiş AST/satır fark özeti |
| `code_snapshot` | `sandbox` | Evet (`session_artifacts` S3) | Hayır | Anlamlı kırılımlarda ve oturum sonunda tam kod arşivi |
| `test_run` | `sandbox` | Evet (`session_events`) | Evet (fail durumunda) | Public/hidden test çalıştırma sonucu ve çıkış kodu |
| `terminal_cmd` | `sandbox` | Evet (`session_events`, büyük çıktı S3) | Evet (crash/hata varsa) | Komut, exit code ve kırpılmış stdout/stderr |
| `diagram_diff` | `client` | Evet (`session_events` + S3 snapshot) | Evet (önemli düğüm eklendiğinde) | React Flow tipli düğüm/kenar JSON farkı |
| `activity` | `client` | **Hayır** (yalnızca anlık VAD eşiği) | Hayır (doğrudan turn-taking) | Son 4 sn tuş vuruşu/terminal yazma yoğunluğu |
| `proctoring_flag` | `client` | Evet (`session_events`) | Evet (büyük yapıştırmada) | Odak kaybı, çoklu kişi, büyük kod yapıştırma sinyali |
| `transcript` | `agent` | Evet (`transcript_segments`) | — | Konuşmacı, zaman aralığı, metin, algılanan dil |
| `hint_used` | `agent` | Evet (`session_events`) | — | Hint Rule Engine tetiklemesi ve `give_hint(level)` çağrısı |
| `session_state` | `system` | Evet (`session_events`) | Evet | `provisioning`, `active`, `reconnecting`, `grading`, `completed`, `aborted` geçişleri |

**Akış:** Olaylar `Redis Streams` (`session:{id}:events`) üzerine yazılır → oturum sırasında `Rolling Context Builder` ve `Hint Rule Engine` tüketir → oturum sonunda `services/grader` akışı baştan sona okuyarak PostgreSQL `session_events` / `transcript_segments` tablolarına ve büyük payload'ları S3/MinIO'ya kalıcılaştırır.

---

## 8. Ana Akışlar

### 8.1 Oturum Oluşturma ve Provisioning

```mermaid
sequenceDiagram
    actor Aday
    participant Web as "apps/web"
    participant API as "services/api"
    participant DB as "PostgreSQL"
    participant Orch as "services/sandbox-orch"

    Aday->>Web: "Senaryo + Mod + Dil seçip Başlat'a tıklar"
    Web->>API: "POST /v1/sessions"
    API->>DB: "credit_ledger: reserve (idempotency_key)"
    alt "Live Coding (gVisor Warm Pool)"
        API->>Orch: "gRPC Claim(session_id, template)"
        Orch-->>API: "Hazır (<3 sn) + gateway endpoint"
    else "Production Incident (vCluster + Kata)"
        API->>Orch: "gRPC Provision(session_id, prewarm=true)"
        Orch-->>API: "Provisioning başlatıldı (hedef <60 sn)"
    end
    API->>DB: "interview_sessions kaydı (provisioning/active)"
    API-->>Web: "session_id + LiveKit JWT + Gateway Token"
    Web->>Aday: "Lobi: Cihaz kontrolü & brifing gösterilir"
    loop "Incident ise hazır olana kadar"
        Web->>API: "GET /v1/sessions/{id}"
        API->>Orch: "gRPC GetStatus"
        Orch-->>API: "ready / progress"
    end
    Web->>Orch: "WSS bağlanır (/pty, /fs, /tests)"
    Web->>API: "LiveKit odasına katılır -> status: active"
```

### 8.2 Gerçek Zamanlı Konuşma Turu, Aktivite Bekleme ve Hint Rule Engine

```mermaid
sequenceDiagram
    actor Aday
    participant Web as "apps/web"
    participant API as "services/api"
    participant GW as "services/sandbox-orch"
    participant Stream as "Redis Streams"
    participant VA as "services/voice-agent"

    Aday->>Web: "Kod yazar (hızlı tuş vuruşları)"
    Web->>API: "POST /events (activity: typing)"
    API->>Stream: "activity (seq=N)"
    Stream-->>VA: "Bekleme eşiği uzatılır -> Data Channel: waiting_typing"
    Aday->>GW: "WSS /tests: testleri çalıştır"
    GW->>GW: "gVisor içinde pytest koşar"
    GW->>Stream: "test_run (passed=14, failed=2, seq=N+1)"
    Stream-->>VA: "Kritik olay push + Rolling Context güncellenir"
    VA->>VA: "Hint Rule Engine kuralları kontrol eder (after_minutes & unless_any)"
    alt "İpucu koşulu sağlandı"
        VA->>VA: "Persona LLM give_hint(level=1) tool call üretir"
        VA->>Stream: "hint_used (level=1, seq=N+2)"
        VA-->>Web: "LiveKit Data Channel: hint_shown + Sesli TTS nudge"
    else "Normal takip sorusu"
        VA-->>Web: "LiveKit Data Channel: speaking + Sesli TTS takip sorusu"
    end
    VA->>Stream: "transcript (speaker=interviewer, seq=N+3)"
```

### 8.3 Oturum Bitişi, Gizli Testler ve Değerlendirme (Grader)

```mermaid
sequenceDiagram
    actor Aday
    participant Web as "apps/web"
    participant API as "services/api"
    participant Orch as "services/sandbox-orch"
    participant DB as "PostgreSQL + S3"
    participant Grader as "services/grader"

    Aday->>Web: "Bitir'e tıklar"
    Web->>API: "POST /v1/sessions/{id}/end"
    API->>Orch: "gRPC RunHiddenTests(session_id) / VerifySlo"
    Orch->>Orch: "Son workspace snapshot'ı temiz ağsız sandbox'ta koşar"
    Orch->>DB: "hidden_test_report / SLO kanıtı -> S3 + session_artifacts"
    API->>DB: "interview_sessions: status=grading & grading işi enqueue"
    API-->>Web: "202 Accepted (Değerlendiriliyor ekranı)"
    Grader->>DB: "SKIP LOCKED ile işi alır (key=session_id)"
    Grader->>DB: "Redis Stream olaylarını session_events ve S3'e kalıcılaştırır"
    Grader->>Grader: "Deterministik toplayıcı (test oranı, TTD/TTM, SLO, proctoring)"
    Grader->>Grader: "Frontier Grader LLM x3 bağımsız koşu + N=3 konsensüs"
    Grader->>Grader: "3 katmanlı doğrulayıcı: oturum aitliği + birebir quote eşleşmesi"
    Grader->>DB: "evaluation_reports + rubric_scores + credit_ledger: capture"
    Web->>API: "GET /v1/reports/{session_id}"
    API-->>Web: "B2C Koçluk / B2B Hiring Committee Raporu"
```

---

## 9. Oturum Durum Makinesi

```mermaid
stateDiagram-v2
    [*] --> provisioning : "POST /v1/sessions (kredi reserve)"
    provisioning --> active : "Sandbox hazır + LiveKit bağlantısı kuruldu"
    provisioning --> aborted : "Hazırlık zaman aşımı veya kullanıcı iptali (kredi release)"
    active --> reconnecting : "WebRTC veya Gateway WSS bağlantısı koptu"
    reconnecting --> active : "TTL içinde yeniden bağlandı (stream rehydrate)"
    reconnecting --> aborted : "TTL aşıldı ve oturum tamamlanamadı (kredi release)"
    active --> grading : "Bitir çağrısı veya süre dolumu"
    grading --> completed : "Rapor üretildi ve doğrulandı (kredi capture)"
    grading --> aborted : "Kurtarılamaz sistem hatası (kredi release)"
    completed --> [*]
    aborted --> [*]
```

---

## 10. Veri Modeli

Tüm kiracı tabloları `org_id` (`NOT NULL`, yalnızca global katalog senaryoları ve global rubrikler hariç) üzerinden PostgreSQL Row-Level Security (RLS) ile izole edilir. B2C kullanıcılar için kayıt anında `org_type = 'personal'` olan bir organizasyon oluşturulur; böylece RLS tek tip çalışır.

```mermaid
erDiagram
    organizations {
        uuid id PK
        text org_type
        text plan_tier
        int retention_days
        bool vpc_mode
    }
    users {
        uuid id PK
        text email
        text auth_provider
    }
    org_memberships {
        uuid id PK
        uuid org_id FK
        uuid user_id FK
        text role
    }
    scenarios {
        uuid id PK
        uuid org_id FK
        text mode
        bool is_verified
    }
    scenario_versions {
        uuid id PK
        uuid scenario_id FK
        uuid rubric_id FK
        text manifest_yaml
        text infra_image_ref
    }
    rubrics {
        uuid id PK
        uuid org_id FK
        text mode
    }
    rubric_versions {
        uuid id PK
        uuid rubric_id FK
        jsonb dimensions_jsonb
    }
    interview_sessions {
        uuid id PK
        uuid org_id FK
        uuid candidate_id FK
        uuid scenario_version_id FK
        text mode
        text status
        text proctoring_level
    }
    session_events {
        uuid id PK
        uuid session_id FK
        bigint seq
        text source
        bigint server_ts_ms
        text event_type
    }
    session_artifacts {
        uuid id PK
        uuid session_id FK
        text kind
        bigint seq
        text s3_uri
        text sha256
    }
    transcript_segments {
        uuid id PK
        uuid session_id FK
        text speaker
        bigint start_ms
        bigint end_ms
        text text
    }
    evaluation_reports {
        uuid id PK
        uuid session_id FK
        numeric overall_score
        text recommendation
        numeric confidence
        bool needs_human_review
        text human_override_decision
    }
    rubric_scores {
        uuid id PK
        uuid report_id FK
        text dimension
        numeric score
        jsonb evidence_refs
    }
    credit_ledger {
        uuid id PK
        uuid owner_id
        text entry_type
        numeric delta
        text idempotency_key
        uuid session_id FK
    }

    organizations ||--o{ org_memberships : "üyeler"
    users ||--o{ org_memberships : "katılır"
    organizations ||--o{ scenarios : "sahip_olabilir"
    organizations ||--o{ rubrics : "sahip_olabilir"
    scenarios ||--o{ scenario_versions : "sürümler"
    rubrics ||--o{ rubric_versions : "sürümler"
    rubrics ||--o{ scenario_versions : "referans"
    scenario_versions ||--o{ interview_sessions : "çalıştırılır"
    users ||--o{ interview_sessions : "aday"
    organizations ||--o{ interview_sessions : "kiracı"
    interview_sessions ||--o{ session_events : "olaylar_partitioned"
    interview_sessions ||--o{ session_artifacts : "snapshot_ve_kayıt"
    interview_sessions ||--o{ transcript_segments : "konuşma"
    interview_sessions ||--|| evaluation_reports : "rapor"
    evaluation_reports ||--o{ rubric_scores : "boyut_puanları"
    interview_sessions ||--o{ credit_ledger : "rezervasyon_ve_tahsilat"
```

Notlar:
- `session_events` aylık zaman/oturum aralıklarıyla partition'lanır; büyük terminal çıktıları S3/MinIO'ya yazılıp `payload_jsonb` içinde referans tutulur.
- `credit_ledger.idempotency_key` üzerinde `UNIQUE` kısıt bulunur; aynı oturum için çift `reserve` veya çift `capture` engellenir.

---

## 11. Grader Pipeline

Grader hattı `services/grader` içinde idempotent olarak çalışır (iş anahtarı `session_id`):

1. **Olay Kalıcılaştırma ve Deterministik Toplayıcı:** Redis Streams'teki tüm olaylar PostgreSQL'e yazılır; LLM çağrısından önce deterministik metrikler (`public/hidden` test geçiş oranı, TTD/TTM, SLO `sustain_seconds` doğrulaması, diyagram bileşen bütünlüğü, proctoring sinyalleri) hesaplanır. Bu metrikler LLM'e tekrar puanlatılmaz.
2. **Frontier Grader LLM (`N=3` Koşu):** Aynı kanıt paketi + `rubric_version` + `reference_solution_ref` üzerinde 3 bağımsız değerlendirme koşusu yapılır. Skorların uyumu ve varyansı `confidence` değerini üretir; uyum eşiğin altındaysa rapor `needs_human_review = true` olarak işaretlenir.
3. **3 Katmanlı Kanıt Doğrulayıcı:**
   - **Oturum Aitliği:** `evidence_refs[]` içindeki her `id` (`transcript_segment_id`, `code_commit_ref`, `terminal_cmd_id`, `diagram_snapshot_id`) gerçekten bu `session_id`'ye ait olmalıdır.
   - **Birebir Alıntı Eşleşmesi:** Her `{type, id, quote}` kaydındaki `quote` metni, referans gösterilen segment veya çıktıda string eşleşmesiyle bulunmalıdır; geçemeyen gerekçe reddedilir/yeniden üretilir.
   - **Deterministik Tutarlılık:** Test/SLO sonucuyla çelişen sözel iddia şema doğrulamasından geçemez.
4. **Altın Set Kalibrasyonu:** Her mod için insan mühendislerin puanladığı sabit altın set bulunur; her model veya prompt değişikliğinde eşikler (`Strong Hire` .. `No Hire`) bu set üzerinde regresyon testine sokulur.
5. **Yeniden Deneme (Retry) ve Idempotency:** Geçici LLM/ağ hatalarında PostgreSQL iş kuyruğu (`SKIP LOCKED`) işi üstel geri çekilme (exponential backoff) ile yeniden dener; `evaluation_reports.session_id` üzerindeki `UNIQUE` kısıtı kısmi yazmaları önler.

---

## 12. Güvenlik

### 12.1 Sandbox ve Çalışma Alanı İzolasyonu

| Bağlam | İzolasyon Teknolojisi | Ağ Politikası | Kaynak ve Yaşam Süresi Sınırı |
|---|---|---|---|
| **Live Coding (Aday)** | **gVisor** (`runsc`) konteyner | Sıfır dış internet çıkışı (air-gapped) | Sıkı CPU, RAM, PID, disk kotası; drop-all Linux capabilities; agresif TTL reaper |
| **Gizli Test Koşumu** | Ayrı temiz **gVisor** konteyneri | Tamamen ağsız | Gizli test dosyaları aday sandbox'ına asla bağlanmaz; yalnız son snapshot kopyalanır |
| **Production Incident (ER)** | Oturum başına **vCluster** + **Kata/Firecracker** pod'ları | Air-gapped K8s `NetworkPolicy`; dış egress kapalı; `kubectl` yalnız kendi vCluster API'sine bağlı | Namespace/vCluster bazında ResourceQuota, LimitRange ve TTL reaper |

### 12.2 Token Türleri, RLS ve Gizlilik

| Token Türü | Üretici | Kapsam | Ömür (TTL) |
|---|---|---|---|
| **Kullanıcı / Oturum JWT** | `services/api` (veya SSO) | Kullanıcı kimliği, `org_id`, RBAC rolü | Kısa ömürlü access (15 dk) + refresh |
| **LiveKit Oda JWT** | `services/api` | Yalnızca ilgili `livekit_room_name` odası; ses/video yayın izni | Oturum süresi + 10 dk tampon |
| **Gateway Token** | `services/api` | Yalnızca ilgili `session_id` için `/pty`, `/fs`, `/tests` | **15 dk** (aktif oturumda sessiz yenileme) |

- **Veri İzolasyonu:** Tüm çok kiracılı tablolarda PostgreSQL RLS aktiftir; B2B Enterprise kiracılar için KMS anahtarlarıyla at-rest şifreleme ve TLS 1.3 uygulanır.
- **Persona Prompt Güvenliği:** Referans çözümler (`reference_solution_ref`) yalnızca `services/grader` tarafından okunur; `services/voice-agent` prompt'larına hiçbir koşulda enjekte edilmez.
- **KVKK / GDPR & EU AI Act:** Biyometrik şablon saklanmaz; yüz/ses verisinden duygu, stres veya kişilik çıkarımı yapılmaz; B2B kararlarında insan onayı/override zorunludur.

---

## 13. Dağıtım Topolojisi

### 13.1 Yönetilen Bulut (Cloud SaaS)

Kubernetes kümesi üç ayrı düğüm havuzuna (node pool) bölünür:
- `system`: `apps/web`, `services/api`, `services/voice-agent`, `services/grader`, LiveKit SFU, OpenTelemetry toplayıcıları.
- `sandbox-gvisor`: `runsc` runtimeClass aktif düğümler; `SandboxPool` warm pool pod'ları.
- `incident-kata`: Nested virtualization / bare-metal destekli Kata Containers düğümleri; **KEDA** ile oturum yoğunluğuna göre otomatik ölçekleme ve önceden çekilmiş (pre-pulled) taban imajlar.

### 13.2 B2B VPC / On-Prem (Zero-External-Egress)

Regüle kurumlar için `deploy/helm` (Helm Chart) ve `deploy/terraform` modülleriyle müşteri bulutunda veya veri merkezinde tek paket kurulum sağlanır:
- Self-hosted LiveKit SFU, yerel MinIO, yönetilen veya yerel PostgreSQL + Redis.
- Ek karmaşık orchestration bağımlılığı (ör. ayrı bir Temporal kümesi) gerektirmez.
- Tüm STT/TTS/LLM çağrıları müşterinin kendi uç noktalarına (AWS Bedrock, GCP Vertex AI, Azure OpenAI veya şirket içi vLLM/Whisper) yönlendirilir (**Zero-External-Egress**).

---

## 14. Gözlemlenebilirlik ve SLO'lar

Tüm servisler **OpenTelemetry** ile iz (trace), metrik ve yapılandırılmış JSON log üretir; her oturum `session_id` ve her konuşma turu `turn_id` ile etiketlenir.

| Gösterge / SLO | Hedef | Ölçüm Yeri |
|---|---|---|
| **Ses-Ses Gecikmesi** | **p50 ≈ 1 sn, p95 < 1,6 sn** | `services/voice-agent` (endpointing + STT + LLM TTFT + TTS TTFB + ağ; etkinlik-duyarlı bekleme hariç) |
| **Coding Sandbox Hazırlık** | **< 3 sn** | `services/sandbox-orch` (`Claim` RPC süresi, gVisor warm pool) |
| **Incident Ortamı Hazırlık** | **< 60 sn** | `services/sandbox-orch` (`Provision` → `GetStatus=ready`, lobi brifingi arkasında) |
| **Olay Alım Gecikmesi** | **p95 < 200 ms** | İstemci/Gateway → `Redis Streams` yazma süresi |
| **Oturum Bitişi → Rapor** | **p95 < 5 dk** | `POST /end` → `evaluation_reports` hazır olma süresi |

---

## 15. Hata Modları ve Kurtarma

| Hata Modu | Etki | Sistem Davranışı ve Kurtarma |
|---|---|---|
| **`services/voice-agent` çökmesi** | Sesli mülakatçı kısa süreliğine düşer | LiveKit odaya yeni worker atar; worker `session:{id}:events` ve `transcript_segments` üzerinden bağlamı yeniden kurar (**rehydrate**) ve kaldığı yerden devam eder. |
| **Aday ağ bağlantısı kopması** | WebRTC ve WSS düşer | Oturum `reconnecting` durumuna geçer; sandbox TTL penceresi (ör. 5 dk) içinde korunur. Aday geri bağlandığında çalışma alanı ve sohbet korunarak `active` duruma döner. |
| **STT / LLM / TTS sağlayıcı hatası** | Konuşma turunda zaman aşımı veya 5xx | Kısa zaman aşımından sonra yedek (fallback) sağlayıcıya geçilir; kesinti sürerse adaya sesli bilgilendirme yapılıp oturum güvenle duraklatılır. |
| **Sandbox konteyner çökmesi** | Çalışma alanı yanıt vermez | Orkestratör yeni gVisor/vCluster ortamı açar ve son `code_snapshot` artifact'ini geri yükler. |
| **Grader LLM hatası veya şema reddi** | Rapor gecikir | PostgreSQL `SKIP LOCKED` işçisi exponential backoff ile yeniden dener; 3 katmanlı doğrulamadan geçemeyen çıktılar otomatik yeniden istenir veya `needs_human_review` bayrağı alır. |
| **Redis kesintisi / veri kaybı** | Aktif oturum olay akışı riski | **Kritik risk:** Redis **AOF (appendonly everysec)** ile çalıştırılır; oturum bitişinde tüm akış PostgreSQL'e boşaltılır. Tam Redis kaybında aktif oturum güvenli biçimde `aborted` olarak kapatılır ve kredi `release` edilir. |

---

## 16. Monorepo Yerleşimi (Hedef Yapı)

*Not: Bu ağaç hedef kod yerleşimini gösterir; dokümantasyon aşamasında klasörler henüz oluşturulmamıştır.*

```text
devkit/
├── apps/
│   └── web/                  # Next.js App Router (3D oda, Monaco, React Flow, xterm.js, rapor/replay)
├── services/
│   ├── api/                  # Python FastAPI Control Plane (Auth/SSO, LiveKit/Gateway JWT, kredi, API)
│   ├── voice-agent/          # Python livekit-agents (STT/LLM/TTS, Hint Rule Engine, Context Builder)
│   ├── sandbox-orch/         # Go Sandbox Gateway (WSS) + K8s Operator (gVisor & vCluster+Kata)
│   └── grader/               # Python Async Worker (Postgres kuyruğu, deterministik toplayıcı, LLM x3)
├── packages/
│   └── event-schema/         # Tek doğruluk kaynağı JSON Schema -> TS / Python / Go tip üretimi
├── scenarios/                # Bildirimsel scenario.yaml paketleri, testler, fault script'leri, rubrikler
├── deploy/
│   ├── helm/                 # Bulut ve B2B On-Prem/VPC Helm chart'ları
│   └── terraform/            # Yönetilen K8s, node pool ve ağ altyapısı modülleri
├── AGENTS.md                 # Ajan geliştirme kuralları, araç zinciri ve TDD iş akışı
└── docs/
    ├── devkit-mulakat-proje-dokumani.md
    ├── mimari-analiz-ve-degisiklikler.md
    ├── ARCHITECTURE.md
    └── DESIGN.md             # Arayüz tasarım sistemi ve wireframe'ler
```

---

## 17. Faz 0 (MVP) Mimari Dilimi

Faz 0'ın amacı çekirdek hipotezi (**sesli mülakatçı + canlı çalışma alanı döngüsü**) en düşük altyapı karmaşıklığıyla doğrulamaktır:

- **Kapsam:** Live Coding (Python + TypeScript), 2D Behavioral (avatar yok, ses dalgası), TR/EN sesli mülakatçı, B2C koçluk raporu, yalnızca yapıştırma/odak telemetrisi.
- **Orkestratör Sadeleştirmesi:** `services/sandbox-orch`, tam Kubernetes CRD operator'ı yerine tek host üzerinde **Docker + gVisor (`runsc`)** "docker modu" ile çalışır; ancak `services/api` ile aynı `SandboxService` **gRPC** arayüzünü ve aynı **Sandbox Gateway WSS** uç noktalarını sunar. Böylece Faz 2'de Kubernetes + vCluster/Kata'ya geçiş üst katman sözleşmelerini değiştirmez.
- **Yerel Altyapı:** PostgreSQL, Redis, MinIO ve LiveKit tek `docker-compose` yığınıyla çalışır.
- **Kapsam Dışı (Faz 0):** 3D Three.js oda, React Flow System Design, Incident/vCluster, SSO/SCIM, LiveKit Egress video kaydı, kredi faturalama ve ATS bağlantıları.

| Faz | Eklenen Mimari Bileşenler |
|---|---|
| **Faz 1** | `React Flow` bileşen tuvali, `Three.js` 3D lobi/avatar, CV adaptasyon servisi, `credit_ledger` (`reserve/capture/release`) |
| **Faz 2** | Kubernetes Operator (`SandboxPool` / `SandboxClaim`), `vCluster + Kata`, Fault Injector, SLO Verifier, KEDA ölçekleme |
| **Faz 3** | Multi-tenant B2B yönetim paneli, SAML/OIDC/SCIM, Edge MediaPipe + LiveKit Egress video kaydı, Replay oynatıcısı, ATS connector'ları, Helm/Terraform On-Prem paketi |

---

## 18. Mimari Karar Kayıtları (ADR Özeti)

| Karar Alanı | Seçilen Yaklaşım | Reddedilen Alternatifler | Kısa Gerekçe |
|---|---|---|---|
| **Ses Mimarisi** | Modüler `STT → LLM → TTS` pipeline (`livekit-agents`) | Uçtan uca Speech-to-Speech modeller | Türkçe cümle içinde İngilizce teknik terim (code-switching) kontrolü, tam transkript kaydı ve çalışma alanı bağlamı enjeksiyonu için zorunlu. |
| **Olay Otobüsü** | `Redis Streams` (sunucu `seq` + zaman damgası) | LiveKit Data Channel veya ayrı Kafka kümesi | Data Channel dayanıklı değil ve ajan çökünce kaybolur; Kafka küçük/on-prem kurulumlar için aşırı ağır. |
| **System Design Tuvali** | `React Flow` tipli bileşen paleti | Serbest `Excalidraw` çizimi | Yapılandırılmış JSON graf doğrudan veri modelidir; serbest çizimden güvenilir mimari graf çıkarmak kırılgan ve pahalıdır. |
| **Sandbox İzolasyonu** | Coding: `gVisor` • Incident: `Kata/Firecracker + vCluster` | Düz Docker konteyneri | Düz Docker çekirdek paylaşımı nedeniyle kaçış riski taşır; Coding'de gVisor hız/maliyet, Incident'ta vCluster+Kata tam K8s izolasyonu sağlar. |
| **Grader İş Kuyruğu** | PostgreSQL (`SKIP LOCKED`) | Bağımsız Temporal kümesi | On-prem kurulumlarda ek stateful sistem eklemez; ileride çok adımlı uzun akışlar gerekirse Temporal'a geçiş kapısı açıktır. |
| **Orkestratör Dili** | Go (`client-go` / `controller-runtime`) | Python | K8s operator ekosistemiyle doğrudan uyum ve yüksek eşzamanlı WSS PTY/gRPC performansı. |
| **Incident K8s Sınırı** | Oturum başına `vCluster` | Paylaşılan K8s API üzerinde namespace RBAC | Adaya `kubectl` verildiğinde API sunucusu düzeyinde tam izolasyon ve çapraz oturum sızıntısını önleme. |

---

## 19. Açık Sorular

1. **TR/EN Code-Switching STT Benchmark:** Deepgram Nova-3, Soniox ve alternatif modeller arasında teknik terimli Türkçe konuşma korpusunda **WER** kıyaslaması yapılmalıdır.
2. **3D Avatar Değeri vs. Maliyeti:** Faz 0'daki 2D ses dalgası arayüzüne kıyasla `Three.js` 3D odasının kullanıcı tutundurmasına katkısı Faz 1 öncesi ölçülmelidir.
3. **Maliyet Varsayımlarının Kalibrasyonu:** Dokümandaki `$0.58 – $1.21` oturum başı COGS tahminleri pilot oturumların gerçek sağlayıcı faturalarıyla doğrulanmalıdır.
4. **Redis Dayanıklılık Seviyesi:** Yüksek hacimde Redis AOF yerine kritik olayların eşzamanlı olarak PostgreSQL/WAL'a yazılıp yazılmayacağı yük testiyle netleştirilmelidir.
