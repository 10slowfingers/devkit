export type Locale = "tr" | "en";

/** Locale-aware uppercase preventing Turkish i/İ and I/ı bugs. */
export function formatUpper(text: string, locale: Locale): string {
  return text.toLocaleUpperCase(locale === "tr" ? "tr-TR" : "en-US");
}

const DICT = {
  tr: {
    brand: "DevKit",
    listening: "Dinliyor",
    thinking: "Düşünüyor",
    speaking: "Konuşuyor",
    waiting_typing: "Yazmanı bekliyor",
    muted: "Sessizde",
    micToggle: "Mikrofonu Aç/Kapat",
    captionsToggle: "Altyazıyı Aç/Kapat",
    endSession: "Bitir",
    hintLabel: "İpucu",
    files: "Dosyalar",
    problem: "Problem",
    captions: "Canlı Altyazı",
    terminal: "Terminal",
    tests: "Testler",
    output: "Çıktı",
    runTests: "Çalıştır",
    desktopRequired:
      "Aktif mülakat çalışma alanı için en az 1280 px genişliğinde masaüstü ekran gereklidir.",
    verifyMic: "Mikrofonu Doğrula",
    micVerified: "Mikrofon Hazır",
    kvkkConsent: "KVKK / Açık Rıza metnini okudum (ses ve olay kaydını onaylıyorum).",
    startInterview: "Mülakata Başla",
    reconnecting: "Bağlantı kesildi, yeniden bağlanılıyor · oturumun korunuyor",
    radarTitle: "Yetkinlik Radarı",
    missedEdgeCases: "Kaçırılan Edge Case'ler",
    referenceComparison: "Referans Çözüm Karşılaştırması",
    nextPractice: "Sonraki Pratik Önerileri",
    evidenceDetail: "Kanıt Alıntısı",
    selectEvidencePrompt: "İlgili birebir alıntıyı görmek için bir kanıt etiketine tıklayın.",
  },
  en: {
    brand: "DevKit",
    listening: "Listening",
    thinking: "Thinking",
    speaking: "Speaking",
    waiting_typing: "Waiting while you type",
    muted: "Muted",
    micToggle: "Toggle Microphone",
    captionsToggle: "Toggle Captions",
    endSession: "End",
    hintLabel: "Hint",
    files: "Files",
    problem: "Problem",
    captions: "Live Captions",
    terminal: "Terminal",
    tests: "Tests",
    output: "Output",
    runTests: "Run",
    desktopRequired:
      "An active interview workspace requires a desktop viewport of at least 1280 px wide.",
    verifyMic: "Verify Microphone",
    micVerified: "Microphone Ready",
    kvkkConsent: "I have read the consent notice (audio & session events are recorded).",
    startInterview: "Start Interview",
    reconnecting: "Connection interrupted, reconnecting · your session is preserved",
    radarTitle: "Competency Radar",
    missedEdgeCases: "Missed Edge Cases",
    referenceComparison: "Reference Solution Comparison",
    nextPractice: "Recommended Next Practice",
    evidenceDetail: "Evidence Quote",
    selectEvidencePrompt: "Click an evidence chip to inspect its verbatim quote.",
  },
} as const;

export type DictKey = keyof (typeof DICT)["tr"];

export function t(locale: Locale, key: DictKey): string {
  return DICT[locale][key];
}
