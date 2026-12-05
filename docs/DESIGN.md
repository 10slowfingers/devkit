# DevKit — Arayüz Tasarım Sistemi ve Ekran Rehberi (`DESIGN.md`)

**Sürüm:** v2 (Faz 0 – Faz 3)  
**İlgili Dokümanlar:** Ürün vizyonu — [devkit-mulakat-proje-dokumani.md](devkit-mulakat-proje-dokumani.md) • Teknik mimari — [ARCHITECTURE.md](ARCHITECTURE.md)

---

## 1. Tasarım Vizyonu ve Atmosfer

DevKit, görsel gürültüden arınmış **"sakin, odaklı bir mühendislik aracı"** olarak tasarlanır. Linear, Vercel ve Warp benzeri koyu, yüksek kontrastlı ama göz yormayan bir çalışma yüzeyi sunar.

- **Mülakatçı Varlığı:** Sesli AI mülakatçı her çalışma ekranında hissedilir (Picture-in-Picture pencere veya odak halkası), ancak kod yazma, mimari çizme veya terminalde hata ayıklama akışını asla bölmez.
- **Moda Göre Atmosfer:** Coding ve System Design modları soğukkanlı ve analitiktir; **Production Incident ("ER Modu")** ise `medkit-app` acil servis mirasını koruyarak üst şeritte kırmızı aciliyet vurgusu, canlı alert akışı ve SLO durum göstergeleriyle kontrollü bir baskı hissi verir.

---

## 2. Tasarım İlkeleri

1. **İşe Odak:** Aktif mülakat sırasında çalışma alanı (IDE, tuval veya ops konsolu) ekran alanının **en az %75'ini** kaplar; süsleyici chrome ve gereksiz yan paneller gizlenir/daraltılır.
2. **Mülakatçı Durumu Her An Görünür:** Aday gözünü koddan ayırmadan mülakatçının dinlediğini, düşündüğünü, konuştuğunu veya kendisinin yazmasını beklediğini tek bakışta anlar.
3. **Sakin Aciliyet:** Incident modunda bile yanıp sönen rahatsız edici uyarılar yerine net renk şeritleri, öncelik rozetleri ve sakin zaman sayaçları kullanılır.
4. **Renk Tek Gösterge Değildir:** Her durum, uyarı ve SLO sonucu renk yanında mutlaka ikon ve kısa metin etiketiyle ifade edilir.
5. **TR / EN Eşit Vatandaş:** Arayüz metinleri Türkçe ve İngilizce için baştan tasarlanır; teknik terimler (`mutex`, `OOMKill`, `p95 latency`) her iki dilde de özgün haliyle kalır.
6. **Suçlamayan Dil:** Proctoring telemetri sinyalleri adaya uyarı/suçlama penceresi olarak gösterilmez; gerekirse mülakatçı doğal bir sesli takip sorusuyla doğrulama yapar.

---

## 3. Renk Paleti ve Rolleri

### 3.1 Varsayılan Koyu Tema (Çalışma Alanları ve Lobi)

| Token | Hex | Kullanım Rolü |
|---|---|---|
| `--bg` | `#0B0D12` | Ana sayfa arka planı ve oturum tuvali zemini |
| `--surface` | `#12151C` | Üst çubuk, paneller, kenar çubukları, kartlar |
| `--surface-2` | `#1A1E27` | Hover yüzeyi, aktif sekme, PiP kartı, giriş alanları |
| `--border` | `#262B36` | 1 px panel ayırıcıları ve kart çerçeveleri |
| `--text` | `#E6E8EE` | Birincil gövde metni, başlıklar, aktif kod/log |
| `--text-muted` | `#9AA3B2` | İkincil açıklamalar, zaman damgaları, pasif etiketler |
| `--accent` | `#5B8CFF` | Birincil eylem butonları, odak halkaları, mülakatçı `speaking` |
| `--success` | `#3DD68C` | Geçen testler, yeşil SLO, mülakatçı `listening` |
| `--warning` | `#F5B83D` | Süre uyarısı, ipucu toast'u, mülakatçı `thinking` |
| `--danger` | `#FF5C5C` | Kalan testler, Incident aciliyet şeridi, `No Hire` / hata |
| `--info` | `#4CC9F0` | Sistem bildirimleri, bilgilendirme rozetleri, Replay işaretçileri |

### 3.2 Mülakatçı Durum Renkleri

| Durum | Token | Etiket (TR / EN) |
|---|---|---|
| `listening` | `--success` (`#3DD68C`) | `Dinliyor` / `Listening` |
| `thinking` | `--warning` (`#F5B83D`) | `Düşünüyor` / `Thinking` |
| `speaking` | `--accent` (`#5B8CFF`) | `Konuşuyor` / `Speaking` |
| `waiting_typing` | `--info` (`#4CC9F0`) | `Yazmanı bekliyor` / `Waiting while you type` |
| `muted` / `offline` | `--text-muted` (`#9AA3B2`) | `Sessizde` / `Muted` |

### 3.3 Açık Tema (Yalnızca B2C Rapor Okuma & B2B Yönetim Paneli — Faz 3 Opsiyonel)

| Koyu Token | Açık Karşılık | Kullanım |
|---|---|---|
| `--bg` | `#F7F8FA` | Rapor ve tablo sayfa zemini |
| `--surface` | `#FFFFFF` | Rapor kartları ve B2B aday tabloları |
| `--surface-2` | `#EEF1F6` | Tablo satır hover ve filtre çubukları |
| `--border` | `#DCE1EA` | İnce kenarlıklar |
| `--text` | `#111827` | Ana metin |
| `--text-muted` | `#525E70` | Yardımcı etiketler |

*Erişilebilirlik notu: Tüm metin–yüzey eşleşmeleri en az **WCAG 2.2 AA** (`≥ 4.5:1` normal metin, `≥ 3:1` büyük metin ve UI bileşen kenarları) kontrast oranını sağlar.*

---

## 4. Tipografi

- **UI Yazı Tipi:** `Inter` (Türkçe glifler `ğ, ü, ş, ı, İ, ö, ç` tam destekli; `font-feature-settings: "cv02", "cv03", "cv04", "cv11"`).
- **Kod, Terminal ve Metrikler:** `JetBrains Mono` (`tabular-nums` geri sayım sayaçları, satır numaraları ve metrik tabloları için zorunlu).

| Ölçek | Boyut / Satır Yüksekliği | Ağırlık | Kullanım Yeri |
|---|---|---|---|
| `xs` | `12px / 16px` | 400–500 | Durum rozetleri, kısayol ipuçları, zaman damgaları |
| `sm` | `14px / 20px` | 400–500 | Panel başlıkları, dosya ağacı, canlı altyazı, kod/terminal |
| `base` | `16px / 24px` | 400–500 | Problem açıklaması, koçluk raporu gövdesi, form alanları |
| `lg` | `20px / 28px` | 600 | Bölüm başlıkları, rapor kartı başlıkları |
| `xl` | `24px / 32px` | 600 | Ekran/sihirbaz başlıkları, lobi başlığı |
| `2xl` | `32px / 40px` | 700 | Rapor genel skor değeri, Landing alt başlık |
| `3xl` | `48px / 56px` | 700 | Landing ana başlık (hero) |

---

## 5. Boşluk, Grid, Köşe ve Derinlik

- **Temel Birim:** `4 px` ölçek (`4, 8, 12, 16, 20, 24, 32, 48, 64`).
- **Köşe Yuvarlaklıkları:** `6 px` (butonlar, input'lar, rozetler), `10 px` (paneller, PiP kartı, modal'lar), `16 px` (Landing kartları, 2D Behavioral küre kapsayıcısı).
- **Derinlik:** Gölge (`box-shadow`) yerine `--bg` → `--surface` → `--surface-2` yüzey katmanlaşması ve `1 px solid var(--border)` kenarlıklar kullanılır. Yalnızca açılır menüler ve `HintToast` üzerinde hafif kenarlık + `0 8px 24px rgba(0,0,0,0.4)` uygulanır.
- **Düzen (Grid):** Tüm aktif mülakat ekranları `100vh` taşmasız CSS Grid ile kurulur (`48px` üst çubuk + esnek çalışma alanı; kaydırma yalnızca panel içlerinde olur).

---

## 6. Hareket (Motion)

- **Süre ve Eğri:** Arayüz geçişleri `150 ms – 250 ms`, `cubic-bezier(0.2, 0.8, 0.2, 1)`.
- **Ses Dalga Formu:** Mülakatçının gerçek zamanlı ses genliğine (amplitude) göre `60 fps` yumuşak çubuk/küre tepkisi; konuşma yokken yavaş nefes alma (idle pulse) animasyonu.
- **Azaltılmış Hareket:** `@media (prefers-reduced-motion: reduce)` aktifse dalga formu animasyonları statik seviye göstergesine döner ve panel geçiş süreleri `0 ms` olur.

---

## 7. Bileşen Kataloğu

| Bileşen | Amaç | Anatomi | Durumlar |
|---|---|---|---|
| `SessionTopBar` | Oturum kimliği, süre ve çıkış kontrolü | Sol: logo + mod rozeti + senaryo adı + seviye • Orta: `tabular-nums` geri sayım + ipucu sayacı (`1/3`) • Sağ: `[Bitir]` butonu | `normal`, `warning` (<5 dk kala sarı), `incident_alert` (kırmızı şerit), `reconnecting` |
| `InterviewerPresence` | Sağ üst PiP mülakatçı modülü | Durum noktası + etiket, ses dalga formu, `[Mikrofon]` + `[Altyazı CC]` hızlı tuşları, ince bilgi satırı | `listening`, `thinking`, `speaking`, `waiting_typing` ("Yazmanı bekliyorum"), `muted` |
| `LiveCaptions` | Çift dilli akan konuşma altyazısı | Konuşmacı etiketi (`Sen` / `Mülakatçı`), TR/EN teknik terim vurgulu son 2–3 cümle | `open`, `collapsed`, `translating/finalizing` |
| `HintToast` | Deterministik ipucu merdiveni bildirimi | Seviye rozeti (`İpucu 1/3`), `nudge` metni, kapat/sabitle butonu (sesli okuma ile eşzamanlı çıkar) | `visible` (12 sn veya kapatılana dek), `dismissed` |
| `ProblemPanel` | Görev tanımı, kısıtlar ve örnekler | Markdown gövdesi, giriş/çıkış örnekleri, daraltılabilir akordeon | `expanded`, `collapsed` |
| `FileTree` | Sandbox dosya gezgini | Klasör/dosya ikonları, değiştirilmiş dosya noktası | `default`, `selected`, `dirty` |
| `EditorPane` | `Monaco Editor` kapsayıcısı | Sekme çubuğu, kod alanı, ajan tarafından tetiklenen satır vurgulama şeridi | `editing`, `ai_highlighted`, `readonly` |
| `BottomPanel` | Terminal, test ve çıktı merkezi | Sekmeler (`Terminal`, `Testler 14/16`, `Çıktı`), sağda `Ctrl+Enter ▶ Çalıştır` butonu | `terminal`, `tests_pass`, `tests_fail`, `running` |
| `ComponentPalette` | System Design sürüklenebilir bileşen listesi | Kategorili tipli düğümler (LB, Gateway, Servis, Kafka, Redis, Postgres, S3) | `default`, `dragging` (Faz 1) |
| `DesignCanvas` | `React Flow` mimari tuvali | Tip başına renk/ikonlu düğümler, etiketli oklar, zoom/fit kontrolleri | `editing`, `snapshot_taken` (Faz 1) |
| `CapacityNotebook` | Yapılandırılmış QPS/depolama hesaplayıcı | Trafik, payload, okuma/yazma oranı satırları ve otomatik özet | `editable`, `synced` (Faz 1) |
| `MetricChart` | Incident canlı telemetri grafikleri | p95 gecikme, 5xx oranı, CPU/RAM ve Pod restart mini çizgi grafikleri + SLO eşik çizgisi | `breaching` (kırmızı), `recovering`, `healthy` (yeşil) (Faz 2) |
| `AlertFeed` | PagerDuty/Slack tarzı gelen alarmlar | Önem rozeti, servis adı, ilk tetiklenme zamanı | `firing`, `acknowledged`, `resolved` (Faz 2) |
| `LogStream` | Akan servis log görüntüleyici | Zaman damgası, seviye (`INFO`/`WARN`/`ERROR`), servis filtresi, metin arama | `streaming`, `paused` (Faz 2) |
| `RunbookPanel` | Incident prosedür ve mimari özeti | Sekmeli markdown runbook ve servis bağımlılık şeması | `default` (Faz 2) |
| `ProvisioningProgress` | Incident ortamı hazırlık göstergesi | Adım ilerleme çubuğu (`Küme` → `Arıza enjeksiyonu` → `Hazır`), `34/60 sn` sayacı | `provisioning`, `ready`, `failed` (Faz 2) |
| `ConsentDialog` | KVKK / GDPR açık rıza penceresi | Ses/ekran/kamera kapsam açıklaması, saklama süresi bilgisi, onay kutuları | `unchecked`, `accepted` |
| `DeviceCheck` | Mikrofon, hoparlör ve (varsa) kamera testi | Canlı mikrofon seviye çubuğu, ses testi oynat, cihaz seçici | `testing`, `ready`, `permission_denied` |
| `RubricRadar` | 5 boyutlu yetkinlik radarı | 5 eksenli SVG radar + 1–5 puan değerleri | `interactive` (hover detay) |
| `EvidenceChip` | Kanıt referansı rozeti | Tür ikonu (`Ses`, `Kod`, `Terminal`, `Diyagram`), zaman damgası veya commit/komut ref | `default`, `active` (tıklanınca Replay o ana atlar) |
| `TimelineScrubber` | Çok kanallı oturum zaman çizelgesi | Ses dalgası, test/komut işaretçileri, ipucu ve proctoring bayrak pinleri | `playing`, `paused`, `scrubbing` |
| `RecommendationBadge` | B2B işe alım öneri rozeti | `Strong Hire` .. `No Hire` renk + ikon + metin | 5 karar seviyesi (Faz 3) |
| `ScoreCard` | Boyut bazlı puan ve gerekçe kartı | Boyut adı, `X/5` puan, birebir `quote` alıntısı ve `EvidenceChip` listesi | `expanded`, `collapsed` |
| `ReplayPlayer` | Senkronize çok izli oynatıcı | Ses/video + kod farkı + terminal + diyagram paneli tek oynatma başlığında | `playing`, `paused`, `buffering` (Faz 3) |
| `OverridePanel` | Zorunlu İnsan-in-the-Loop karar alanı | Karar seçici, zorunlu gerekçe alanı, `[Onayla ve Kaydet]` butonu | `pending_review`, `approved`, `overridden` (Faz 3) |

---

## 8. Ekranlar ve Wireframe'ler

### 8.1 Landing / Giriş (`Faz 0`)
**Amaç:** Ürünü sade biçimde tanıtır ve B2C pratik ya da B2B panele giriş sağlar.
```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ ● DevKit                              [Modlar] [Fiyatlandırma]   [Giriş Yap] │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│     Gerçek Kod, Gerçek Altyapı.                                              │
│     Sesli AI Mühendislik Mülakatı.                                           │
│                                                                              │
│     Kod yazarken sözünü kesmeyen, terminalini ve mimarini gören,             │
│     kanıta dayalı koçluk raporu sunan mülakat simülatörü.                    │
│                                                                              │
│     [Ücretsiz Pratik Başlat]       [Kurumsal Demo (B2B)]                     │
│                                                                              │
├──────────────────────────┬───────────────────────────┬───────────────────────┤
│ Live Coding (gVisor)     │ Behavioral (TR / EN)      │ Incident ER (Yakında) │
│ Gerçek unit test sandbox │ STAR derin takip soruları │ Canlı K8s arıza avı   │
└──────────────────────────┴───────────────────────────┴───────────────────────┘
```
**Bölgeler & Etkileşim:** Tek net CTA; oturum açılmamışsa hızlı deneme akışına, oturum açıksa Kurulum Sihirbazı'na yönlendirir.

---

### 8.2 Oturum Kurulum Sihirbazı (`Faz 0` — CV adımı `Faz 1`)
**Amaç:** Adayın rol, seviye, dil ve mülakat modunu seçmesini sağlar.
```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ ● DevKit                                                    [Oturumlarım]    │
├──────────────────────────────────────────────────────────────────────────────┤
│  Yeni Mülakat Başlat                                                         │
│                                                                              │
│  1. Hedef Rol       [Backend] [Frontend] [Full-Stack] [SRE/Platform] [Data]  │
│  2. Seviye          [Junior]  [Mid]      [Senior ●]   [Staff]                │
│  3. Dil             [Türkçe (TR) ●]      [English (EN)]                      │
│  4. Mod             [Live Coding ●] [Behavioral] [System Design] [Incident]  │
│  5. Senaryo         ▾ LRU Cache & Concurrency (45 dk · Python/TS)            │
│  6. CV / İlan (F1)  [+ Opsiyonel CV veya İş İlanı Yapıştır]                  │
│                                                                              │
│                                               [Lobi ve Cihaz Kontrolüne Geç] │
└──────────────────────────────────────────────────────────────────────────────┘
```
**Bölgeler & Etkileşim:** Faz 0'da yalnızca açık modlar seçilebilir; Faz 1–2 modları "Yakında" etiketiyle pasif gösterilir.

---

### 8.3 Lobi & Cihaz Kontrolü (`Faz 0` — Incident `ProvisioningProgress` `Faz 2`)
**Amaç:** Ses donanımını, açık rızayı doğrular ve adaya senaryo brifingi verirken Incident ortamını arka planda hazırlar.
```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ ● DevKit │ Hazırlık Lobisi · Senior · TR                                     │
├────────────────────────────────────────┬─────────────────────────────────────┤
│ Cihaz & İzin Kontrolü                  │ Senaryo Brifingi                    │
│                                        │                                     │
│ Mikrofon: [MacBook Pro Mic        ▾]   │ Görev: Sipariş akışında 504 hatası  │
│ Seviye:   ■■■■■■□□□□  (İyi)            │ Süre:  45 dakika                    │
│ [Ses Testi Çal]                        │ Kurallar:                           │
│                                        │ • Sesli düşün, soru sorabilirsin    │
│ [✓] KVKK / Açık Rıza metnini okudum    │ • İpucu merdiveni (3 seviye) aktif  │
│     (Ses ve olay kaydı tutulur)        │                                     │
│                                        │ ┌─────────────────────────────────┐ │
│                                        │ │ Ortam hazırlanıyor · 34/60 sn   │ │
│                                        │ │ ████████████░░░░░░ Küme hazır   │ │
│                                        │ └─────────────────────────────────┘ │
│                                        │              [Mülakata Başla ▶]     │
└────────────────────────────────────────┴─────────────────────────────────────┘
```
**Bölgeler & Etkileşim:** Rıza işaretlenmeden, mikrofon doğrulanmadan ve sandbox hazır olmadan `[Mülakata Başla]` aktifleşmez.

---

### 8.4 Behavioral / Leadership (`Faz 0` 2D — `Faz 1` 3D)
**Amaç:** Görsel dikkat dağıtıcı olmadan sesli STAR mülakatı yürütmek.
```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ ● DevKit │ Behavioral · Teknik Liderlik · Senior │ ⏱ 18:22 │ [Bitir]        │
├──────────────────────────────────────────────────┬───────────────────────────┤
│                                                  │ STAR Not Alanım           │
│                                                  │                           │
│                  ╭────────────╮                  │ • Situation (Durum):      │
│                 ╱   ▁▃▅▇▅▃▁    ╲                 │   Ödeme servisi geçişi... │
│                │   ◉ Konuşuyor  │                │ • Task (Görev):           │
│                 ╲              ╱                 │   Sıfır kesinti...        │
│                  ╰────────────╯                  │ • Action (Eylem):         │
│                                                  │   ...                     │
│  ┌────────────────────────────────────────────┐  │ • Result (Sonuç):         │
│  │ Mülakatçı: "O mimari kararda ekibin        │  │   %40 latency düşüşü      │
│  │ itirazlarını nasıl yönettin?"              │  │                           │
│  └────────────────────────────────────────────┘  │                           │
│           [Mikrofon Açık]   [Altyazı CC]         │ (Yalnızca senin notların) │
└──────────────────────────────────────────────────┴───────────────────────────┘
```
**Bölgeler & Etkileşim:** Faz 0'da ortada 2D ses dalgası küresi yer alır. Faz 1'de aynı yerleşimin sol/orta alanı `Three.js` 3D toplantı odasına yükseltilir; sağdaki STAR not paneli yalnızca adayın kişisel yardımcısıdır.

---

### 8.5 Live Coding & Debugging (`Faz 0`)
**Amaç:** Tam ekran 2D IDE ve gerçek sandbox test döngüsü üzerinde sesli kodlama mülakatı.
```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ ● DevKit │ Live Coding · LRU Cache · Senior │ ⏱ 23:41 │ İpucu 1/3 │ [Bitir] │
├──────────┬─────────────────────────────────────────────┬─────────────────────┤
│ Dosyalar │ solution.py                                 │ ╭─ Mülakatçı ─────╮ │
│ ▾ src    │  1  class LRUCache:                         │ │ ◉ Dinliyor      │ │
│   sol.py │  2      def __init__(self, capacity):       │ │ ▁▃▅▇▅▃▁         │ │
│ ▸ tests  │  3          ...                             │ │ [Mik] [CC]      │ │
│          │                                             │ ╰─────────────────╯ │
│          │                                             │ Problem ▾           │
│          │                                             │ Canlı Altyazı       │
├──────────┴─────────────────────────────────────────────┤                     │
│ [Terminal] [Testler 14/16] [Çıktı]       Ctrl+Enter ▶  │                     │
│ $ pytest -q                                            │                     │
└────────────────────────────────────────────────────────┴─────────────────────┘
```
**Bölgeler & Etkileşim:** Sol `FileTree`, orta `EditorPane` (Monaco) + `BottomPanel` (`Terminal`/`Testler`/`Çıktı`), sağda üstte sabit `InterviewerPresence` PiP, altında daraltılabilir `ProblemPanel` ve `LiveCaptions`.

---

### 8.6 System Design (`Faz 1`)
**Amaç:** Tipli bileşen tuvali ve kapasite not defteri ile gerçek zamanlı mimari tartışma.
```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ ● DevKit │ System Design · URL Shortener · Staff │ ⏱ 31:05 │ İpucu 0/3 │End │
├──────────────┬─────────────────────────────────────────┬─────────────────────┤
│ Bileşenler   │  [Client] ──▶ [API GW] ──▶ [App Svc]    │ ╭─ Mülakatçı ─────╮ │
│ ◻ Load Bal.  │                               │         │ │ ◉ Konuşuyor     │ │
│ ◻ API GW     │                               ▼         │ │ ▁▃▅▇▅▃▁         │ │
│ ◻ Servis     │                            [Redis]      │ ╰─────────────────╯ │
│ ◻ Kafka      │                               │         │ Kapasite / QPS      │
│ ◻ Redis      │                               ▼         │ Read QPS:  50k/sn   │
│ ◻ Postgres   │                           [Postgres]    │ Write QPS: 5k/sn    │
│ ◻ Object S3  │                                         │ Storage:   12 TB/5y │
│              │  [+ Not Ekle] [Snapshot Al]             │ Canlı Altyazı       │
└──────────────┴─────────────────────────────────────────┴─────────────────────┘
```
**Bölgeler & Etkileşim:** Soldaki `ComponentPalette`'den sürüklenen düğümler `DesignCanvas` üzerinde tip ve replika özelliği taşır; her değişim `diagram_diff` olarak sunucuya gönderilir.

---

### 8.7 Production Incident / ER Modu (`Faz 2`)
**Amaç:** Canlı vCluster + Kata mikroservis ortamında arıza tespiti, müdahale ve SLO doğrulama.
```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ ● DevKit │ ER MODU · Checkout 504 · SLO İHLALİ │ ⏱ 28:10 │ İpucu 1/3 │ Bitir │
├───────────────┬────────────────────────────────────────┬─────────────────────┤
│ Alarmlar      │ p95: 1840ms ▲   5xx: %14.2 ▲           │ ╭─ Mülakatçı ─────╮ │
│ [CRIT] 504    │ [▁▁▂▃▆███]     [▁▁▁▂▄███]              │ │ ◉ Yazmanı bekli.│ │
│  checkout-svc │ CPU: %38        Pod Restart: 0         │ ╰─────────────────╯ │
│ [WARN] Pool   ├────────────────────────────────────────┤ [Loglar] [Runbook]  │
│  pgbouncer    │ $ kubectl get pods -n checkout         │ ERROR pool timeout  │
│               │ NAME          READY   STATUS   AGE     │ ERROR conn wait 5s  │
│               │ checkout-7f   1/1     Running  12m     │ WARN  retry #2      │
│               │ $                                      │ Canlı Altyazı       │
└───────────────┴────────────────────────────────────────┴─────────────────────┘
```
**Bölgeler & Etkileşim:** Üst şerit kırmızı SLO ihlali gösterir; metrikler düzelip `sustain_seconds` sağlanınca yeşil "SLO Sağlandı" durumuna döner.

---

### 8.8 Oturum Sonu / Değerlendiriliyor (`Faz 0`)
**Amaç:** Gizli testlerin ve Grader aşamalarının ilerleyişini şeffaf biçimde göstermek.
```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ ● DevKit                                                                     │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│                   Oturumun Değerlendiriliyor                                 │
│                   Tahmini kalan süre: ~45 saniye                             │
│                                                                              │
│                   [✓] 1. Gizli testler ve son kontroller                     │
│                   [✓] 2. Olay ve transkript kanıtlarının toplanması          │
│                   [●] 3. Rubrik değerlendirmesi ve kanıt doğrulaması         │
│                   [ ] 4. Koçluk raporunun hazırlanması                       │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
```
**Bölgeler & Etkileşim:** Aday sayfayı kapatsa bile arka plan işi sürer ve rapor hazır olduğunda e-posta/oturumlarım sayfasından açılabilir.

---

### 8.9 B2C Koçluk Raporu (`Faz 0`)
**Amaç:** Adaya kanıta bağlı detaylı geri bildirim, kaçırılan edge-case'ler ve sonraki pratik planını sunmak.
```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ ● DevKit │ Koçluk Raporu · LRU Cache (Senior) · 4.1 / 5.0    [Yeni Pratik]   │
├──────────────────────────────────┬───────────────────────────────────────────┤
│ Yetkinlik Radarı (RubricRadar)   │ Güçlü & Zayıf Anlar Zaman Çizelgesi       │
│   Problem Ayrıştırma:  4.5       │ 00:00 ──[●]──────[●]────────[▲]── 42:10   │
│   Kod & Doğrulama:     4.0       │ • 04:12 Netleştirme: "TTL var mı?" [Ses]  │
│   Trade-off:           4.2       │ • 27:40 Edge Case: capacity=0 hatası [Kod]│
├──────────────────────────────────┴───────────────────────────────────────────┤
│ Kaçırılan Edge Case'ler & Referans Karşılaştırması                           │
│ • `capacity <= 0` guard eksikti (Hidden Test #15)  [Test #15]                │
│ • `OrderedDict` vs çift yönlü bağlı liste O(1) bellek karşılaştırması        │
│                                                                              │
│ Sonraki Pratik Önerileri: [Concurrent Rate Limiter]  [Distributed Lock]      │
└──────────────────────────────────────────────────────────────────────────────┘
```
**Bölgeler & Etkileşim:** Her `EvidenceChip` tıklandığında ilgili transkript alıntısı veya kod satırı sağ çekmecede açılır.

---

### 8.10 B2B Aday Değerlendirme Paneli (`Faz 3`)
**Amaç:** Recruiter ve Hiring Manager'ların şirket adaylarını filtrelemesi ve incelemeye açması.
```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ ● DevKit Enterprise │ Acme Corp │ [Adaylar] [Senaryolar] [ATS] [Ayarlar]     │
├──────────────────────────────────────────────────────────────────────────────┤
│ Ara: [________]  Mod: [Tümü ▾]  Öneri: [Tümü ▾]  [+ Aday Davet Et]           │
├──────────────────┬──────────────┬────────┬───────────────┬────────┬──────────┤
│ Aday             │ Mod          │ Durum  │ Öneri         │ Güven  │ Bütünlük │
├──────────────────┼──────────────┼────────┼───────────────┼────────┼──────────┤
│ Ayşe Yılmaz      │ Live Coding  │ Bitti  │ Strong Hire   │ %94    │ Temiz    │
│ Mehmet Kaya      │ Incident ER  │ Bitti  │ Lean Hire (!) │ %68    │ 1 Uyarı  │
│ Deniz Demir      │ System Des.  │ Aktif  │ —             │ —      │ —        │
└──────────────────┴──────────────┴────────┴───────────────┴────────┴──────────┘
```
**Bölgeler & Etkileşim:** `(!)` işareti `needs_human_review = true` (N=3 uyumu düşük) adayları öne çıkarır; satıra tıklandığında Hiring Committee Raporu açılır.

---

### 8.11 B2B Hiring Committee Raporu + Replay (`Faz 3`)
**Amaç:** Karar önerisi, çok izli senkronize Replay oynatıcısı, kanıt doğrulamalı rubrik puanları ve zorunlu insan onayı.
```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ Mehmet Kaya · Incident ER │ [Lean Hire] · Güven %68 · [!] İnsan İncelemesi   │
├────────────────────────────────────────────────────┬─────────────────────────┤
│ Senkronize Replay Oynatıcı (ReplayPlayer)          │ Rubrik & Kanıtlar       │
│ ┌─────────────────┐ ┌────────────────────────────┐ │ • RCA Disiplini: 3/5    │
│ │ Kamera + Ekran  │ │ Terminal / Kod / Diyagram  │ │   "pg_stat bakmadım"    │
│ │                 │ │ $ kubectl logs checkout-7f │ │   [Ses 14:22] [Cmd #19] │
│ └─────────────────┘ └────────────────────────────┘ │ • Bütünlük / Tutarlılık │
│ [▶] 14:22 / 43:10  ──●─────────[▲ Yapıştırma]────  │   0 yüksek risk bayrağı │
├────────────────────────────────────────────────────┴─────────────────────────┤
│ Zorunlu İnsan Onayı (OverridePanel)                                          │
│ Nihai Karar: [Hire ▾]  Gerekçe: [Kök nedeni geç buldu ama temiz çözdü] [Onayla]│
└──────────────────────────────────────────────────────────────────────────────┘
```
**Bölgeler & Etkileşim:** Herhangi bir `EvidenceChip` veya `TimelineScrubber` pinine tıklandığında ses/video, kod/diyagram ve terminal paneli aynı milisaniyeye kilitlenir.

---

## 9. Etkileşim Kuralları

1. **Mülakatçı Durum Geçişleri:** `listening` → `thinking` (konuşma bittiğinde) → `speaking` (ilk TTS sesinde) → `listening`.
2. **Etkinlik-Duyarlı Bekleme:** Aday editörde veya terminalde hızlı yazıyorken (son 4 sn aktivite) mülakatçı söz kesmez; PiP kartında sessizce `waiting_typing` ("Yazmanı bekliyorum") görünür.
3. **İpucu Sunumu:** Hint Rule Engine tetiklendiğinde ipucu hem mülakatçı sesiyle okunur hem de `HintToast` ile görünür; üst çubuktaki ipucu sayacı (`1/3`) güncellenir.
4. **Kopyala / Yapıştır ve Proctoring:** Büyük yapıştırma veya odak kaybı tespit edildiğinde **adaya görsel uyarı/suçlama gösterilmez**. Olay arka planda Voice AI Worker'a bildirilir; mülakatçı doğal bir sözlü takip sorusuyla kodu/mantığı sorgular.
5. **Puan Gizliliği:** Aktif mülakat süresince adaya ara skor, rubrik puanı veya geçme/kalma tahmini gösterilmez (yalnızca kendi çalıştırdığı public test sonucu ve Incident SLO durumu görünür).
6. **Bağlantı Kopması:** WebRTC veya Gateway WSS koparsa `SessionTopBar` altında *"Bağlantı kesildi, yeniden bağlanılıyor · oturumun korunuyor"* bilgi şeridi açılır; çalışma alanı durumu yerel ve sunucu TTL içinde korunur.

---

## 10. Klavye Kısayolları

Monaco Editor ve `xterm.js` yerel kısayollarıyla çakışmayı önlemek için oturum kontrollerinde birincil kısayollar `Ctrl+Shift+...` (macOS'ta `Cmd+Shift+...`) veya standart IDE çalıştırma tuşları olarak seçilmiştir:

| Kısayol | Eylem | Not |
|---|---|---|
| `Ctrl+Enter` / `Cmd+Enter` | Public testleri çalıştır | Yalnızca Live Coding modunda |
| `Ctrl+Shift+M` / `Cmd+Shift+M` | Mikrofonu sessize al / aç | Editör odağındayken de global yakalanır |
| `Ctrl+Shift+C` / `Cmd+Shift+C` | Canlı altyazıyı (CC) aç / kapat | — |
| `` Ctrl+` `` | Editör ↔ Terminal odağı arasında geç | VS Code standardı |
| `Ctrl+Shift+H` / `Cmd+Shift+H` | Son alınan ipucunu tekrar göster | Yeni ipucu üretmez, yalnız son ipucunu açar |

---

## 11. Erişilebilirlik

- **Kontrast:** Tüm bileşenlerde minimum **WCAG 2.2 AA** kontrastı sağlanır.
- **Canlı Altyazı:** İşitme güçlüğü veya gürültülü ortamlar için `LiveCaptions` tek tuşla açılabilir ve kullanıcı tercihinde **varsayılan açık** olarak kaydedilebilir.
- **Klavye Gezinmesi:** Tüm butonlar, sekmeler, `FileTree` ve rapor `EvidenceChip`'leri `Tab` / ok tuşlarıyla ulaşılabilir; görünür `2 px solid var(--accent)` odak halkası taşır.
- **Ekran Okuyucu (`aria-live`):** Mülakatçı durum değişiklikleri (`polite`), `HintToast` ve bağlantı uyarıları (`assertive`) `aria-live` bölgeleriyle duyurulur.
- **Renk Dışı Göstergeler:** Her test sonucu, SLO durumu ve öneri rozeti renk yanında ikon ve metin içerir.

---

## 12. Uluslararasılaştırma (i18n — TR / EN)

- **Metin Uzaması Payı:** Türkçe arayüz metinleri İngilizceye kıyasla ortalama **%25–30 daha uzundur**; butonlarda ve üst çubuk etiketlerinde sabit piksel genişlik yerine esnek `min-width` + `truncate` + tooltip uygulanır.
- **Teknik Terimlerin Korunması:** Yerelleştirme sözlüklerinde `Kubernetes`, `Pod`, `NetworkPolicy`, `mutex`, `Big-O`, `p95 latency`, `idempotency` gibi teknik terimler çevrilmez.
- **Yerelleştirilmiş Biçimler:** Tarih, saat ve ondalık sayılar (`1,6 sn` vs `1.6 s`) aktif oturum diline (`tr-TR` / `en-US`) göre biçimlenir.
- **Türkçe Büyük/Küçük Harf Kuralı:** `i → İ` ve `I → ı` dönüşüm hatalarını önlemek için tüm başlık ve rozet dönüşümlerinde CSS `text-transform` veya JS `toLocaleUpperCase('tr-TR')` kullanılır; asla ham `toUpperCase()` kullanılmaz.

---

## 13. Responsive Davranış

| Ekran Türü | Minimum Genişlik | Davranış |
|---|---|---|
| **Aktif Mülakat Çalışma Alanları** (Coding, Design, Incident, Behavioral) | **`≥ 1280 px`** (Masaüstü) | Tam çok panelli çalışma düzeni; `< 1280 px` pencerelerde oturum başlatılmaz, *"En iyi deneyim için en az 1280 px genişliğinde masaüstü ekran kullanın"* bilgilendirmesi gösterilir. |
| **Lobi, Sihirbaz, Raporlar ve B2B Panelleri** | Mobil / Tablet / Masaüstü (`≥ 360 px`) | Tek sütunlu akışa ve katlanabilir kartlara geçer; `ReplayPlayer` mobilde dikey yığınlanır. |

---

## 14. Yapılacaklar / Yapılmayacaklar (Do's & Don'ts)

- **Yap:** Çalışma alanını ≥%75 tut, mülakatçı durumunu daima görünür kıl, her kanıt iddiasını tıklanabilir `EvidenceChip` ile bağla, Türkçe metinler için esnek genişlik bırak.
- **Yapma:** Aday yazarken dikkat çekici pop-up çıkarıp söz kesme; oturum ortasında puan gösterme; proctoring bayraklarını suçlayıcı mesaj olarak adaya gösterme; renkleri ikon/metin olmadan tek gösterge yapma; B2B raporunu `OverridePanel` olmadan "nihai karar" gibi sunma.

---

## 15. Uygulama Notları (Referans)

*Bu bölüm geliştirme aşaması için tasarım eşleme referansıdır; henüz kod/paket kurulmamıştır.*

- **Bileşen Tabanı:** Erişilebilir dialog, sekme, seçici ve odak yönetimi için `Radix UI` primitifleri üzerinde `shadcn/ui` bileşen yapısı önerilir.
- **İkon Seti:** `Lucide Icons` (`1.5 px` stroke kalınlığı, `16 px` ve `20 px` standart boyutlar).
- **Tailwind CSS Token Eşlemesi:**

| CSS Değişkeni | Önerilen Tailwind Utility / Token Adı | Kullanım |
|---|---|---|
| `--bg` | `bg-canvas` | Sayfa zemini |
| `--surface` | `bg-surface` | Panel ve kart zemini |
| `--surface-2` | `bg-surface-elevated` | Hover, aktif sekme, PiP |
| `--border` | `border-subtle` | `1px` ayırıcılar |
| `--text` | `text-primary` | Ana metin |
| `--text-muted` | `text-muted` | İkincil metin |
| `--accent` | `text-accent` / `bg-accent` | Birincil eylem ve `speaking` |
| `--success` / `--warning` / `--danger` / `--info` | `status-success` / `status-warning` / `status-danger` / `status-info` | Test, SLO, mülakatçı durumları |
