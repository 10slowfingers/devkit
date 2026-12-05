# DevKit — Ses-Öncelikli Gerçek Altyapılı Yazılım Mühendisliği Mülakat Simülatörü (Proje & Mimari Dokümanı)

**Çalışma Adı:** DevKit *(Referans ilham: `bedriyan/medkit-app`; alternatif marka önerileri Bölüm 12'dedir)*  
**Ürün Konumlandırması:** B2C Mülakat Pratik Platformu + B2B Enterprise Teknik Değerlendirme & Proctoring Suite  
**Desteklenen Diller:** Türkçe & İngilizce (teknik terim code-switching ve çok dilli STT/TTS destekli)  
**Mülakat Modları (Full Suite):** Live Coding & Debugging, System Design, Production Incident ("ER Modu"), Behavioral & Leadership  

---

## 1. Vizyon, Problem ve Medkit'ten Uyarlama

### Piyasadaki Boşluk
Mevcut yazılım mülakat platformları üç temel kırılma noktasına sahiptir:
1. **Statik Kodlama Platformları (LeetCode, HackerRank, Codility):** Sadece son çıktıyı ve birim test geçişini ölçer. Gerçek bir mühendislik mülakatının bel kemiği olan **sesli düşünme, gereksinim netleştirme, ipuçlarına tepki verme ve trade-off tartışma** boyutlarını tamamen ıskalar.
2. **Metin Tabanlı / Robotik AI Mülakat Botları:** Gerçek zamanlı sesli akışa, interaktif kod çalıştırma sandbox'ına veya canlı arıza çıkarabilecek bir Kubernetes/mikroservis ortamına sahip değildir; adayın yazdığı kodu gerçekten derleyip test edemez.
3. **İnsan Kaynaklı Teknik Mülakatlar:** Kıdemli mühendislerin zamanını tüketir, kalibrasyon tutarsızlığı taşır ve her adaya standart kanıt toplanmasını zorlaştırır.

### `bedriyan/medkit-app` Konseptinin Yazılım Mühendisliğine Uyarlanması

`bedriyan/medkit-app` projesinin gücü; düşük gecikmeli WebRTC ses iletişimini, muayene/tetkik araçlarını ve klinik kılavuzlara dayalı nesnel değerlendirmeyi tek bir gerçek zamanlı simülasyonda birleştirmesidir. **DevKit**, bu mimariyi doğrudan yazılım mühendisliği mülakatlarına uyarlar:

| `medkit-app` (Klinik Simülasyon) | DevKit (Yazılım Mühendisliği Simülasyonu) |
|---|---|
| **Sesli AI Hasta** (LiveKit + hızlı LLM) | **Sesli AI Mülakatçı** (gereksinim netleştiren, araya giren, seviye ayarlayan, ipucu merdiveni yöneten mühendislik lideri) |
| **3D Muayene Odası** (`Three.js`) | **Hibrit Arayüz** (Lobi ve Behavioral'da 3D toplantı odası + avatar; Coding, System Design ve Incident'ta tam ekran 2D çalışma alanı) |
| **Poliklinik Modu** (tekil düzenli muayene) | **Live Coding, System Design ve Behavioral Modları** |
| **Acil Servis / ER Modu** (zaman baskısı, çoklu sinyal, gecikmeli laboratuvar) | **Production Incident / On-Call Modu ("ER Modu")** — canlı ayağa kalkan izole Docker/K8s mikroservis ortamında akan log/metrikler ve gerçek zamanlı arıza müdahalesi |
| **Tetkik & Görüntüleme Motoru** | **Gerçek Kod Sandbox'ı + Ephemeral K8s Ortamı + Yapılandırılmış JSON Diyagram Tahtası** |
| **Attending Grader** (NICE/ESC kılavuzlarına dayalı halüsinasyonsuz değerlendirme) | **Kanıta Dayalı Hiring Committee Grader** (gerçek test sonuçları, terminal komut geçmişi, diyagram snapshot'ları ve zaman damgalı transkript alıntılarına bağlı rubrik puanlaması) |

---

## 2. Hedef Kitle ve İki Bacaklı Ürün Modeli (B2C + B2B Enterprise)

Platform, aynı çekirdek ses + sandbox + değerlendirme motoru üzerinde iki farklı kullanıcı deneyimi ve değer önerisi sunar:

### A. B2C — Bireysel Pratik & Koçluk Simülatörü
* **Hedef Kitle:** Junior'dan Staff/Principal seviyesine kadar teknik mülakatlara hazırlanan yazılım mühendisleri, SRE/DevOps ve sistem mimarları.
* **Akış:**
  1. Aday rolünü (Backend, Frontend, Full-Stack, SRE/Platform, Data), seviyesini (Junior/Mid/Senior/Staff), dilini (TR/EN) ve isterse CV/iş ilanını yükler.
  2. Senaryo motoru profiline göre uyarlanmış bir mülakat başlatır.
  3. Oturum sonunda yalnızca "geçtin/kaldın" yerine; **zaman damgalı koçluk raporu, kaçırılan edge case'ler, optimal referans çözüm/mimari karşılaştırması ve zayıf alanlara yönelik sonraki pratik planı** sunulur.

### B. B2B Enterprise — Kurumsal Teknik Değerlendirme & Proctoring Suite
* **Hedef Kitle:** Yüksek hacimli işe alım yapan teknoloji şirketleri, danışmanlık firmaları ve küresel mühendislik ekipleri.
* **Akış & Kurumsal Yetenekler:**
  1. **Çok Kiracılı (Multi-Tenant) Workspace & RBAC:** Şirkete özel organizasyon alanı, Recruiter, Hiring Manager, Bar Raiser ve Admin rolleri.
  2. **Özel Senaryo & Repo Tanımlama:** Şirketler kendi Git repository'lerini, domain problemlerini, özel rubrik ağırlıklarını ve mülakatçı persona tonunu (destekleyici vs. sıkıştırıcı Bar Raiser) tanımlayabilir.
  3. **Sıkı Proctoring & Bütünlük Doğrulaması:** Zorunlu kamera, tam ekran paylaşımı, göz/yüz/çoklu kişi tespiti, sekme/odak telemetrisi, tarayıcı kilidi ve ses-kod tutarlılığı çapraz sorgusu.
  4. **Hiring Committee Raporu & Replay:** Kalibre edilmiş `Strong Hire / Hire / Lean Hire / Lean No Hire / No Hire` önerisi, güven aralığı, senkronize ses/ekran/kod/terminal replay oynatıcısı ve tek tıkla ATS aktarımı.
  5. **Kurumsal Altyapı & Güvenlik:** SSO/SAML 2.0, SCIM, tam ATS entegrasyonu ve müşteri bulutunda **VPC / On-Prem** kurulum seçeneği.

---

## 3. Mülakat Modları (Full Suite) ve Hibrit Arayüz Tasarımı

İlk sürümden itibaren dört temel mülakat modu desteklenir. Arayüz yaklaşımı **Hibrit**tir: sosyal etkileşimin önde olduğu yerlerde 3D varlık hissi korunur; yoğun teknik üretim ekranlarında ise ergonomi ve okunabilirlik için tam ekran 2D çalışma alanı açılır.

### 1. Lobi & Behavioral / Leadership Modu (3D Görüşme Odası)
* **Arayüz:** `Three.js` (`@react-three/fiber`, `@react-three/drei`) ile hazırlanmış modern mühendislik toplantı odası. Mülakatçı avatarı TTS ses akışıyla senkron dudak/baş/el tepkisi verir (viseme/amplitude senkronizasyonu).
* **Akış:** STAR (Situation, Task, Action, Result) çerçevesinde geçmiş proje mimarisi, çatışma çözümü, teknik borç kararları ve liderlik deneyimi sorgulanır.
* **Dinamik Takip:** Mülakatçı yüzeysel yanıtları kabul etmez; *"Burada senin bireysel katkın neydi?", "O karardan 6 ay sonra hangi teknik borcu ödediniz?"* gibi derinleştirici sorular sorar.

### 2. Live Coding & Debugging Modu (Tam Ekran 2D IDE)
* **Arayüz:** `Monaco Editor` (VS Code çekirdeği) + dosya ağacı + gerçek terminal çıktı paneli + sağ üstte minimal Picture-in-Picture mülakatçı ses dalgası ve kamera doğrulama kutusu.
* **Çalışma Şekli:** Aday seçilen dilde (Python, Go, TypeScript/Node, Java, C++, Rust) kodu yazar ve gerçek izole sandbox'ta public unit testleri çalıştırır. Gizli (hidden) performans ve edge-case testleri değerlendirme aşamasında deterministik olarak koşulur.
* **AI Etkileşimi:** Aday sadece algoritmayı yazmakla kalmaz; karmaşıklık (`Big-O`), bellek tahsisi, yarış durumları (race condition) ve test stratejisini sesli savunur.

### 3. System Design Modu (Tam Ekran 2D Mimari Tahta)
* **Arayüz:** `Excalidraw` veya özelleştirilmiş `React Flow` tuvali + sağ kenarda yapılandırılmış Kapasite/QPS Hesaplama Not Defteri.
* **Çalışma Şekli:** Çizilen her kutu (Load Balancer, API Gateway, Kafka, Redis, Sharded Postgres), ok ve etiket anlık olarak **yapılandırılmış JSON grafına** çevrilir. Ek olarak önemli tasarım kırılımlarında tuvalin görsel snapshot'ı alınır.
* **AI Etkileşimi:** Mülakatçı tahtaya eklenen bileşenleri görür ve gerçek zamanlı sorgular: *"Cache katmanını tek Redis node olarak çizmişsin; hot-key oluşursa veya node düşerse ne olur?"*

### 4. Production Incident / On-Call Modu — "ER Modu" (Tam Ekran 2D Ops Konsolu)
* **Arayüz:** `xterm.js` tabanlı tam yetkili web terminali + canlı metrik grafikleri (p95 latency, 5xx hata oranı, CPU/RAM/Pod restart) + akan servis logları + gelen PagerDuty/Slack benzeri alert ve runbook paneli.
* **Gerçek Altyapı:** Bu mod simülasyon metinleriyle değil, **oturum başına ayağa kalkan gerçek izole Docker/Kubernetes mikroservis kümesi** üzerinde çalışır.
* **Kasıtlı Arıza Enjeksiyonu (Fault Injection):** Senaryo başlatıldığında altyapıda gerçek bir arıza tetiklenir. Örnekler:
  * PostgreSQL connection pool tükenmesi ve kaskad timeout,
  * Yanlış Kubernetes `NetworkPolicy` veya bozuk DNS yapılandırması,
  * Bellek sızıntısı kaynaklı `OOMKill` döngüsü,
  * Cache stampede veya hatalı canary deployment sonrası artan 502/504 hataları.
* **Başarı Kriteri:** Aday `kubectl`, `curl`, `psql`, `top/htop`, log inceleme komutlarıyla kök nedeni (RCA) bulur, geçici azaltma (mitigation) veya kod/konfigürasyon düzeltmesi uygular ve sistemin SLO metriklerinin gerçekten yeşile döndüğünü doğrulayarak mülakatçıya olay sonrası özet (postmortem) verir.

---

## 4. Sistem Mimarisi ve Teknoloji Yığını

Medkit'in düşük gecikmeli WebRTC + Python ses ajanı çekirdeği korunurken; gerçek sandbox orkestrasyonu, sıkı proctoring ve kurumsal VPC/On-Prem gereksinimleri için Go tabanlı izole iş yükü katmanı eklenmiştir.

```text
+-----------------------------------------------------------------------------------+
| FRONTEND (apps/web — Next.js App Router, React, TypeScript, Tailwind CSS)         |
|  ├─ Hibrit UI: Three.js 3D Oda (Lobi/Behavioral) + 2D IDE/Canvas/Ops Konsolu      |
|  ├─ Çalışma Alanları: Monaco Editor | Excalidraw / React Flow | xterm.js          |
|  ├─ Medya & Veri: livekit-client (WebRTC Audio/Video/Screen + Data Channels)      |
|  └─ Edge Proctoring: MediaPipe Face/Gaze/Multi-Person + Focus/Clipboard Telemetry |
+-------------------+-----------------------------------+---------------------------+
                    | WebRTC (Audio/Video/Screen)       | HTTPS / WSS (API & IDE/Term)
                    v                                   v
+-----------------------------------+   +-------------------------------------------+
| LIVEKIT SFU & EGRESS (WebRTC)     |   | API & CONTROL PLANE (services/api)        |
|  ├─ Düşük gecikmeli ses/video     |   | Python FastAPI                            |
|  └─ Egress Recorder -> S3/MinIO   |   |  ├─ Auth, SSO/SAML 2.0, OIDC, SCIM, RBAC  |
+---------+-------------------------+   |  ├─ LiveKit JWT Minting & Room Lifecycle  |
          |                             |  ├─ Kredi/Fatura Ledger & Org Yönetimi    |
          v                             |  ├─ Hibrit Senaryo Kataloğu & CV Adaptör  |
+-----------------------------------+   |  └─ ATS Connectors (Greenhouse/Lever/vb.) |
| VOICE AI WORKER                   |   +---------------------+---------------------+
| (services/voice-agent)            |                         | gRPC / REST / Queue
| Python livekit-agents             |                         v
|  ├─ Turn-Taking & Activity VAD    |   +-------------------------------------------+
|  ├─ Multilingual STT (TR/EN)      |   | SANDBOX & INCIDENT ORCHESTRATOR           |
|  ├─ Fast Persona LLM              |   | (services/sandbox-orch — Go + K8s)        |
|  ├─ Workspace Context Injector    |   |  ├─ Warm Pool Manager (<3 sn başlangıç)   |
|  └─ Multilingual TTS              |   |  ├─ Kata Containers / gVisor / Firecracker|
+---------+-------------------------+   |  ├─ Ephemeral Microservices (Incident ER) |
          |                             |  ├─ Fault Injector & SLO Verifier         |
          +--------------+--------------+  └─ Air-gapped NetworkPolicy & TTL Reaper |
                         | Oturum Bitiş Olayı + Ham Kanıtlar
                         v
+-----------------------------------------------------------------------------------+
| GRADER & REPLAY ENGINE (services/grader — Python Async Worker / Temporal)        |
|  ├─ Deterministik Toplayıcı: Hidden testler, terminal geçmişi, SLO metrik kanıtı |
|  ├─ Frontier Grader LLM: Kanıta bağlı rubrik puanlama + Hiring Committee raporu  |
|  └─ Proctoring Correlator: İhlal sinyalleri + ses/kod tutarlılık puanı           |
+-----------------------------------+-----------------------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------------------+
| VERİ & DEPOLAMA KATMANI (VPC / On-Prem Uyumlu)                                    |
|  ├─ PostgreSQL (Multi-tenant RLS, kullanıcılar, senaryolar, rubrikler, ledger)    |
|  ├─ Redis (Aktif oturum bağlamı, pub/sub, rate limit, warm pool kuyruğu)          |
|  └─ S3 / MinIO (Ses/video/ekran Egress kayıtları, replay event log, snapshot'lar) |
+-----------------------------------------------------------------------------------+
```

### Teknoloji Seçimleri ve Gerekçeleri

| Katman | Teknoloji | Neden Bu Seçim? |
|---|---|---|
| **Frontend** | Next.js (App Router), TypeScript, Tailwind, `Three.js` (`R3F`), `Monaco`, `Excalidraw`/`React Flow`, `xterm.js` | SEO + kurumsal panel için Next.js; Behavioral için 3D varlık; Coding/Design/Incident için sektör standardı 2D editörler. |
| **Ses Taşıma** | LiveKit SFU + `livekit-client` + LiveKit Egress | WebRTC jitter/echo yönetimi, Data Channel desteği ve B2B proctoring kayıtlarının doğrudan S3/MinIO'ya yazılması. |
| **Voice AI Pipeline** | Python `livekit-agents` (Modüler Pipeline) | TR/EN code-switching hassasiyeti, tam transkript kontrolü, B2B kayıt/denetim kolaylığı ve çalışma alanı bağlamını deterministik enjekte edebilme. |
| **STT / LLM / TTS** | STT: Deepgram Nova-3 / Soniox (TR/EN keyterm boosting) • Persona LLM: Claude Haiku / Gemini Flash • TTS: ElevenLabs Flash v2.5 / Cartesia Sonic-2 | Düşük gecikmeli (<700 ms ses-ses hedefi) modüler zincir; TR cümle içinde geçen `Kubernetes`, `mutex`, `idempotency` gibi terimleri doğru yakalama. |
| **API Control Plane** | Python FastAPI | `livekit-agents` ve `grader` ile aynı ekosistem, hızlı Pydantic şema doğrulaması ve yüksek async API performansı. |
| **Sandbox Orkestratörü** | Go + Kubernetes Operator + Kata Containers / gVisor / Firecracker | Gerçek kod çalıştırma ve oturum başına izole K8s mikroservis kümeleri için yüksek eşzamanlılık, düşük bellek ayak izi ve VM düzeyinde çekirdek izolasyonu. |
| **Grader Motoru** | Python + Temporal (veya Redis Streams) + Frontier LLM (Claude Opus / Gemini Pro) | Oturum sonu uzun bağlamlı (transkript + kod + terminal + diyagram + proctoring) derin muhakeme ve hata durumunda yeniden denenebilir (retryable) iş akışı. |
| **Veri Katmanı** | PostgreSQL (RLS), Redis, S3 / MinIO | Kurumsal tenant izolasyonu, düşük gecikmeli oturum durumu ve on-prem/VPC uyumlu nesne depolama. |

---

## 5. Gerçek Zamanlı Bağlam Senkronizasyonu (Voice + Workspace Loop)

Sesli mülakatçının yalnızca adayın söylediklerini duyması yetmez; **aynı anda ekranda ne yaptığını görmesi ve gereksiz yere sözünü kesmemesi** gerekir.

```text
[Aday: Kod yazar / Diyagram çizer / Terminalde komut çalıştırır]
          │
          ▼ (Debounce + Özetleme — Token şişmesini önler)
[LiveKit Data Channel / WSS Telemetri Akışı]
  ├─ CodeDiffEvent      (son değişen fonksiyon, satır aralığı, syntax durumu)
  ├─ TestRunEvent       (geçen/kalan testler, gerçek stderr/stack trace)
  ├─ DiagramGraphEvent  (eklenen/silinen node ve edge JSON diff + snapshot ref)
  └─ TerminalEvent      (çalıştırılan komut + kırpılmış stdout/stderr + exit code)
          │
          ▼
[Redis Ephemeral Session State + Rolling Context Builder]
          │
          ▼ (Sadece aktif tur öncesinde veya kritik olayda LLM sistem bağlamına enjekte edilir)
[Voice AI Worker — Activity-Aware Turn-Taking]
  ├─ Aday son 4 sn içinde hızlı kod yazıyorsa: "Bekleme eşiği" uzar (söz kesmez).
  ├─ Bir test fail ederse veya kritik pod crash görülürse: Doğal takip sorusu üretilir.
  └─ Guardrail: Cevabı doğrudan söyleme; yalnızca senaryodaki ipucu merdivenini izle.
```

### Kritik Tasarım Kuralları
1. **Activity-Aware Turn-Taking (Etkinlik Duyarlı Sıra Alma):** Standart VAD (Voice Activity Detection) adayın 1.5 saniye düşünüp kod yazmaya odaklandığı anlarda hemen konuşmaya başlar ve deneyimi bozar. Sistem, editördeki tuş vuruşu (typing activity) ve terminal yazma sinyallerini okuyarak aday aktif üretim yaparken sessiz kalma süresini dinamik olarak uzatır.
2. **Sıkıştırılmış Çalışma Alanı Özeti:** LLM bağlam penceresine her tuş vuruşu değil; son kararlı diff, son test/komut çıktısı ve güncel mimari graf JSON'u özetlenerek gönderilir. Bu sayede gecikme düşük, maliyet öngörülebilir kalır.
3. **Cevap Sızdırmayan Prompt Guardrail'leri:** Mülakatçı LLM'in sistem talimatında referans çözüm doğrudan açık metin olarak verilmez; onun yerine değerlendirme kriterleri ve kademeli **İpucu Merdiveni (Hint Ladder — Seviye 1/2/3)** verilir.

---

## 6. Hibrit Senaryo & İçerik Motoru

Senaryolar, hem gerçek altyapıda deterministik çalışabilmesi hem de B2C/B2B ihtiyaçlarına göre uyarlanabilmesi için üç katmanlı bir **Bildirimsel Senaryo Paketi (Declarative Scenario Package)** formatında tanımlanır.

### Standart Senaryo Paketi Yapısı (`scenario.yaml`)
```yaml
id: incident-pg-pool-exhaustion-v2
mode: production_incident
languages: [tr, en]
level: senior
duration_minutes: 45
persona:
  role: "Staff SRE / Incident Commander"
  tone: "calm_analytical"
infrastructure:
  cluster_template: "ecommerce-checkout-k8s"
  fault_script: "inject_pgbouncer_pool_starvation.sh"
  verification_slo:
    endpoint: "http://checkout-svc.internal/healthz"
    max_p95_ms: 250
    max_error_rate: 0.01
    sustain_seconds: 60
hint_ladder:
  - level: 1
    trigger: "10. dakikada henüz DB bağlantı metriklerine bakmadıysa"
    nudge: "Checkout servisindeki gecikme tek başına CPU kaynaklı görünmüyor; downstream bağımlılıkları kontrol etmek ister misin?"
  - level: 2
    trigger: "20. dakikada pgbouncer/pool ayarını fark etmediyse"
    nudge: "Veritabanı tarafındaki aktif bağlantı sayısını servis replikalarıyla karşılaştırabilirsin."
rubric_ref: "sre-incident-v2"
```

### 3 İçerik Kaynağı
1. **Küratörlü & Doğrulanmış Çekirdek Katalog:** Ekip tarafından yazılmış, test edilmiş ve deterministik olarak doğrulanmış hazır Coding, System Design, Behavioral ve K8s Incident senaryoları. Özellikle gerçek konteyner/K8s ortamı gerektiren Incident senaryolarında kalibrasyon ve stabilite bu katmanla garanti edilir.
2. **B2C Dinamik Adaptasyon:** Kullanıcının CV'si, hedeflediği rol ve iş ilanındaki teknolojiler (örn. *Go + Kafka + PostgreSQL*) analiz edilerek; kataloğun uyumlu şablonları üzerinden takip soruları, teknik bağlam ve zorluk seviyesi kişiselleştirilir.
3. **B2B Enterprise Özel İçerik:** Şirketler kendi Git repository'lerini (ör. gerçek bir microservice boilerplate'i veya bug'lı bir PR), özel soru havuzlarını ve kuruma özgü yetkinlik rubriklerini yükleyebilir; sistem bunları aynı izole sandbox ve değerlendirme hattında çalıştırır.

---

## 7. Değerlendirme Motoru (Hiring Committee Grader) & Rapor Formatı

Değerlendirme motoru iki aşamalı **Deterministik + Frontier LLM Hibrit** mimarisiyle çalışır. Amaç, Medkit'in klinik kılavuzlara dayalı halüsinasyonsuz puanlamasını mühendislik mülakatlarına taşımaktır.

### Aşama 1: Deterministik Kanıt Toplayıcı (LLM Öncesi)
Oturum biter bitmez şu nesnel metrikler otomatik çıkarılır:
* **Coding:** Public ve hidden test geçiş oranı (`14/16`), zaman/bellek sınır aşımı, statik analiz/linter bulguları.
* **Incident ("ER Modu"):** Kök nedene ulaşma süresi (TTD), ilk müdahale süresi (TTM), SLO'nun gerçekten yeşil kalıp kalmadığı (`sustain_seconds` doğrulaması), çalıştırılan diagnostik komutların isabeti.
* **System Design:** Diyagram bileşen bütünlüğü (SPOF tespiti, veri tabanı/cache/kuyruk ayrımı, kapasite hesabı tutarlılığı).
* **Proctoring & Bütünlük:** İhlal bayrakları, yapıştırma büyüklükleri, odak kaybı süresi.

### Aşama 2: Frontier Grader LLM & Katı Kanıt Bağlama Kuralı (Evidence Grounding)
* **Çekirdek Rubrik Boyutları (1–5 Puan + Ağırlıklı Skor):**
  1. *Problem Ayrıştırma & Gereksinim Netleştirme*
  2. *Teknik Uygulama, Kod/Altyapı Kalitesi & Doğrulama*
  3. *Ölçeklenebilirlik, Trade-off & Mimari Muhakeme*
  4. *Hata Ayıklama / Kök Neden Analizi (RCA) Disiplini*
  5. *İletişim, İpuçlarını Kullanma & İş Birliği*
* **Halüsinasyon Önleyici Kural:** Grader şeması gereği her puan gerekçesi, mutlaka oturum kaydından gerçek bir kanıt kimliğine (`transcript_segment_id`, `code_commit_ref`, `terminal_cmd_id` veya `diagram_snapshot_id`) bağlanmak zorundadır. Kanıt referansı olmayan iddia şema doğrulamasından geçemez.

### İki Farklı Çıktı Görünümü
* **B2C Koçluk Raporu:** Yetkinlik radarı, zaman çizelgesi üzerinde güçlü ve zayıf anlar, kaçırılan edge-case'ler, örnek optimal kod/diyagram/RCA çözüm yolu ve "Bir Sonraki Pratik Önerisi".
* **B2B Hiring Committee Raporu:** Kalibre edilmiş karar önerisi (`Strong Hire` / `Hire` / `Lean Hire` / `Lean No Hire` / `No Hire`), güven skoru, Bütünlük/Proctoring özeti, zaman damgalı **Senkronize Replay Oynatıcısı** (ses + kod + terminal + diyagram + kamera aynı zaman ekseninde) ve insan mülakatçı onay/override notu.

---

## 8. B2B Enterprise, Sıkı Proctoring, Güvenlik ve Uyumluluk

Kurumsal müşterilerin yüksek güvenlikli işe alım süreçleri için sıkı proctoring, anti-cheat çapraz doğrulaması ve tam Enterprise altyapısı birinci sınıf bileşen olarak tasarlanır.

### A. Sıkı Proctoring ve Bilişsel Bütünlük Doğrulaması
1. **Oturum Öncesi Kimlik & Donanım Doğrulaması:** Kamera, mikrofon, tek/çoklu monitör kontrolü, tam ekran paylaşımı izni ve kimlik/selfie eşleştirme adımı.
2. **Sürekli Çoklu Sinyal İzleme (Edge + Egress):**
   * **Görüntü (Tarayıcıda Edge MediaPipe + Şüpheli An Kaydı):** Yüz varlığı, çerçeve dışı kalma, ikinci kişi tespiti ve sürekli ekran dışı göz/baş yönelimi telemetrisi.
   * **Tarayıcı Kilidi & Olay Telemetrisi:** Tam ekran çıkış, sekme/pencere değiştirme (`blur/visibilitychange`), DevTools açma girişimi, kopyala/yapıştır olayları ve büyük blok yapıştırma tespiti. Yüksek güvenlikli kurumsal oturumlar için opsiyonel **Kilitli Masaüstü İstemcisi (Electron/Tauri Lockdown Wrapper)** desteği.
   * **Tam Medya Kaydı:** LiveKit Egress üzerinden kamera, mikrofon ve tam ekran akışının şifreli olarak S3/MinIO'ya kaydedilmesi.
3. **Ses-Kod Bilişsel Tutarlılık Analizi (En Güçlü Anti-Cheat Katmanı):**
   * Eğer aday editöre bir anda karmaşık bir çözüm yapıştırır veya açıklama yapmadan büyük bir değişiklik gerçekleştirirse, telemetri olayı anında Voice AI Worker'a bildirilir.
   * AI mülakatçı suçlayıcı olmadan doğal biçimde araya girer: *"Az önce yazdığın `LRUCache` bloğundaki çift yönlü bağlı liste güncellemesini satır satır anlatabilir misin; özellikle `evict` anında hangi pointer değişiyor?"*
   * Yapay zekaya dikte ettirilen kodu aday sesli olarak savunamadığında Grader bunu yüksek güvenilirlikli bir tutarsızlık kanıtı olarak raporlar.

### B. Tam Enterprise Suite
* **Tenant İzolasyonu & Şifreleme:** PostgreSQL Row-Level Security (RLS), kiracı bazlı KMS anahtarları ile at-rest şifreleme, transit TLS 1.3.
* **Kimlik & Erişim:** SSO (SAML 2.0, OIDC), SCIM ile otomatik kullanıcı/grup senkronizasyonu ve ayrıntılı RBAC.
* **Tam ATS Entegrasyonları:** Greenhouse, Lever, Ashby, Workday ve özel REST/Webhook API (aday daveti otomatik tetiklenir, rapor ve karar özeti ATS aday kartına geri yazılır).
* **VPC / On-Prem Dağıtım Paketi:** Finans, savunma ve regüle kurumlar için Helm Chart + Terraform modülleri. Self-hosted LiveKit, yerel MinIO, Kubernetes Kata/Firecracker worker havuzu ve müşterinin kendi LLM uç noktasına (AWS Bedrock, GCP Vertex AI, Azure OpenAI veya şirket içi vLLM) bağlanan **Zero-External-Egress** modu.

### C. Yasal Uyumluluk (KVKK / GDPR & EU AI Act)
* **KVKK & GDPR:** Biyometrik/kamera/ses verileri için açık rıza ekranı, veri saklama süresi (retention TTL — ör. 30/90/180 gün sonra otomatik imha), AB/TR veri yerleşimi seçenekleri ve unutulma hakkı silme hattı.
* **EU AI Act (İşe Alımda Yüksek Riskli Yapay Zeka):** Aday bilgilendirme şeffaflığı, otomatik kararın nihai olmadığına dair **zorunlu İnsan-in-the-Loop (Hiring Manager onay/override)** mekanizması ve puanların tam denetlenebilir kanıt zinciri.

---

## 9. Gelir Modeli ve Birim Ekonomi (Unit Economics / COGS)

Sesli AI ve oturum başına gerçek sandbox/Kubernetes altyapısı ciddi bir değişken maliyet (COGS) doğurur. Kârlılığı korumak için maliyetler mod bazında hesaplanır ve **ağırlıklı kredi + katmanlı abonelik** modeli uygulanır.

### Tahmini Oturum Başına Değişken Maliyet (45 Dakikalık Tam Mülakat)

*Not: Aşağıdaki değerler güncel bulut STT/LLM/TTS ve yönetilen bulut/node fiyat aralıkları baz alınarak çıkarılmış mühendislik bütçe tahminidir.*

| Maliyet Bileşeni | Behavioral (3D) | Live Coding | System Design | Production Incident (ER) |
|---|---|---|---|---|
| **LiveKit WebRTC + Egress Kayıt** | ~$0.08 | ~$0.08 | ~$0.08 | ~$0.08 |
| **Multilingual STT (VAD kapılı ~20 dk aktif konuşma)** | ~$0.12 | ~$0.10 | ~$0.12 | ~$0.10 |
| **Fast Persona LLM (Prompt caching ile)** | ~$0.08 | ~$0.14 | ~$0.16 | ~$0.18 |
| **Multilingual TTS (~15 dk mülakatçı konuşması)** | ~$0.18 | ~$0.15 | ~$0.16 | ~$0.15 |
| **Frontier Grader LLM (Oturum sonu derin rapor)** | ~$0.12 | ~$0.18 | ~$0.22 | ~$0.25 |
| **Sandbox / Ephemeral K8s + Warm Pool Amortismanı** | $0.00 | ~$0.05 | ~$0.01 | ~$0.25 – $0.45 |
| **Toplam Tahmini COGS / 45 dk Oturum** | **~$0.58** | **~$0.70** | **~$0.75** | **~$1.01 – $1.21** |

### Fiyatlandırma ve Paket Kurgusu

#### B2C (Freemium + Abonelik + Kredi Katmanı)
* **Kredi Katsayısı Mantığı:** Maliyeti yüksek olan **Production Incident (ER)** oturumu `2 Kredi`, Coding/System Design `1 Kredi`, Behavioral/kısa tarama `0.5 Kredi` tüketir.
* **Free:** 1 adet kısa tanıtım/Live Coding denemesi (kısıtlı süre, temel rapor).
* **Pro (Aylık Abonelik):** Aylık sabit kredi havuzu (ör. 10 kredi) + tam koçluk raporları + CV adaptasyonu + TR/EN tüm modlar.
* **Top-up Kredi Paketi:** Yoğun mülakat haftalarında abonelik üstüne ek kredi satın alma.

#### B2B Enterprise (Koltuk + Kullanım Bazlı + Kurumsal Paket)
* **Growth / Scale:** Aylık veya yıllık değerlendirme koltuğu + tamamlanan mülakat/kredi başına kullanım ücreti (aday oturumu tamamlamazsa kredi düşmez veya düşük platform bedeli uygulanır).
* **Enterprise Yıllık Kontrat:** Özel senaryo/repo kurulumu, sıkı Proctoring & Lockdown, SSO/SAML, tam ATS entegrasyonu, özel SLA ve VPC/On-Prem lisans ücreti.

### Maliyet Optimizasyon Kaldıraçları
1. **VAD-Gated STT Akışı:** Sessiz anlarda ve aday kod yazarken STT sunucusuna boş ses akışı gönderilmez (%40–55 STT tasarrufu).
2. **Prompt Caching & Bağlam Kırpma:** Senaryo talimatları ve rubrik önbelleğe alınır; aktif turda yalnızca delta bağlam gönderilir.
3. **KEDA + Hafif Warm Pool:** Incident ortamları için tam dolu K8s kümesi yerine k3s/vCluster + Kata üzerinde yalnızca önceden çekilmiş container imajlı (pre-pulled image) sıcak node havuzu tutulur; boşta bekleme maliyeti minimuma iner.

---

## 10. Çekirdek Veri Modeli (PostgreSQL Şema Özeti)

Tüm B2B tabloları `org_id` üzerinden PostgreSQL Row-Level Security (RLS) ile izole edilir:

* **`organizations`:** `id`, `name`, `plan_tier`, `sso_config_enc`, `retention_days`, `vpc_mode`, `created_at`
* **`users` & `org_memberships`:** `id`, `email`, `auth_provider`, `role` (`candidate`, `recruiter`, `interviewer`, `admin`), `org_id`
* **`scenarios` & `scenario_versions`:** `id`, `org_id` (nullable = global katalog), `mode` (`behavioral`, `coding`, `system_design`, `incident`), `language_support`, `manifest_yaml`, `infra_image_ref`, `rubric_id`, `is_verified`
* **`interview_sessions`:** `id`, `org_id`, `candidate_id`, `scenario_version_id`, `mode`, `language`, `status` (`provisioning`, `active`, `grading`, `completed`, `aborted`), `proctoring_level`, `sandbox_pod_ref`, `livekit_room_name`, `egress_recording_uri`, `started_at`, `ended_at`
* **`session_events`:** `id`, `session_id`, `timestamp_ms`, `event_type` (`code_diff`, `test_run`, `terminal_cmd`, `diagram_diff`, `proctoring_flag`, `hint_used`), `payload_jsonb`
* **`transcript_segments`:** `id`, `session_id`, `speaker` (`candidate`, `interviewer`), `start_ms`, `end_ms`, `text`, `language_detected`
* **`evaluation_reports` & `rubric_scores`:** `id`, `session_id`, `overall_score`, `recommendation` (`strong_hire`..`no_hire`), `confidence`, `deterministic_metrics_jsonb`, `summary_md`, `human_override_decision`, `rubric_scores` (`dimension`, `score`, `evidence_refs[]`)
* **`credit_ledger`:** `id`, `owner_type` (`user`, `org`), `owner_id`, `delta`, `reason`, `session_id`, `created_at`
* **`ats_integrations` & `audit_logs`:** Webhook/API token'ları, senkronizasyon durumları ve değiştirilemez kurumsal denetim günlükleri.

---

## 11. Teknik Risk Matrisi ve Önlemler

| Risk Alanı | Somut Etki | Önlem / Mühendislik Çözümü |
|---|---|---|
| **TR/EN Code-Switching STT Hataları** | Türkçe cümle içinde *"Kubernetes ingress controller timeout veriyor"* dendiğinde kelimelerin bozulması. | Çok dilli STT'de özel mühendislik sözlüğü (keyterm boosting) + LLM katmanında fonetik teknik terim düzeltme bağlamı. |
| **Gecikme & Adayın Sözünü Kesme** | Aday düşünürken veya kod yazarken AI'ın konuşmaya girmesi mülakat akışını bozar. | Editör/terminal aktivitesine bağlı dinamik VAD bekleme penceresi + düşük gecikmeli streaming TTS. |
| **Sandbox / K8s Kaçış Riski (Security)** | Adayın terminal veya kod üzerinden host düğüme, ağa veya diğer oturumlara erişmesi. | Kata Containers / Firecracker microVM izolasyonu, air-gapped `NetworkPolicy` (sıfır dış internet çıkışı), drop-all capabilities, PID/disk/CPU limitleri ve agresif TTL reaper. |
| **Incident Warm Pool Maliyeti** | Boşta bekleyen K8s ortamlarının bulut faturasını şişirmesi. | Trafik tahminine göre KEDA ölçekleme + önceden çekilmiş imajlı hafif taban düğümler üzerinde saniyeler içinde namespace/vCluster klonlama. |
| **Sıkı Proctoring Yanlış Pozitifleri & Aday Tepkisi** | Gözlük yansıması veya ikinci monitör sebebiyle adayın haksız yere elenmesi. | Proctoring ihlalleri **otomatik eleme yapmaz**; yalnızca zaman damgalı uyarı bayrağı ve video klibi üretir, nihai değerlendirmeyi **ses-kod tutarlılığı + insan Hiring Manager** kararı belirler. |

---

## 12. İsim / Marka Önerileri ve Sonraki Adımlar

`DevKit` çalışma adı `medkit-app` ile doğrudan simetri kurduğu için teknik olarak çok nettir; ancak global B2B/B2C marka tescili ve akılda kalıcılık için şu alternatifler değerlendirilebilir:

1. **DevKit** *(Medkit mirasını doğrudan taşır; B2C geliştirici topluluğunda samimi ve net)*
2. **CodeWard** *(Medkit'teki acil servis/hastane çağrışımını "Incident Ward / On-Call" ile birleştirir)*
3. **BarRaiser AI** veya **BenchKit** *(B2B Enterprise değerlendirme ve kalibrasyon odaklı)*
4. **Simulacode** *(Sesli teknik simülasyon vurgusu)*
5. **OnCallSim** *(Production Incident & Systems odaklı ayrışmak istenirse)*
6. **VocaCode** *(Voice-first kodlama ve teknik mülakat kimliği)*

### Önerilen Sonraki Adım
Bu doküman temel alınarak sonraki adımda şu üç yoldan biriyle devam edilebilir:
1. **Teknik Tasarım (RFC) & Repo İskeleti:** Monorepo (`apps/web`, `services/api`, `services/voice-agent`, `services/sandbox-orch`) kurulumu ve ilk çalışan LiveKit sesli mülakat + Monaco kodlama prototipi.
2. **Senaryo & Rubrik Kataloğu Tasarımı:** Her 4 mod için ilk 3'er adet detaylı `scenario.yaml` ve Hiring Committee rubrik şemasının yazılması.
3. **Altyapı & Sandbox PoC:** Go + Kubernetes/Kata Containers üzerinde `<3 sn` Incident ortamı ayağa kaldırma ve arıza enjeksiyonu prototipi.
