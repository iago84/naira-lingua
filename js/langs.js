// GENERATED FILE — do not edit by hand.
// Source: corpus/languages/*/language.json
// Regenerate with: python -m tools.build .
export const LANGS = {
  de: { name: "Deutsch", flag: "🇩🇪", rtl: false },
  en: { name: "English", flag: "🇬🇧", rtl: false },
  es: { name: "Español", flag: "🇪🇸", rtl: false },
  fr: { name: "Français", flag: "🇫🇷", rtl: false },
  gl: { name: "Galego", flag: "🌐", rtl: false },
  hi: { name: "हिन्दी", flag: "🇮🇳", rtl: false },
  it: { name: "Italiano", flag: "🇮🇹", rtl: false },
  ja: { name: "日本語", flag: "🇯🇵", rtl: false },
  pt: { name: "Português", flag: "🇵🇹", rtl: false },
  ru: { name: "Русский", flag: "🇷🇺", rtl: false },
  sw: { name: "Kiswahili", flag: "🇰🇪", rtl: false },
  ur: { name: "اردو", flag: "🇵🇰", rtl: true },
  zh: { name: "中文", flag: "🇨🇳", rtl: false },
};

const FALLBACK = { name: "", flag: "🌐", rtl: false };

export function langInfo(code) {
  const raw = String(code || "").trim().toLowerCase();
  const short = raw.split(/[-_]/, 1)[0];
  const info = LANGS[short];
  return info ? { ...info } : { ...FALLBACK, name: String(code || "").toUpperCase() };
}

export function langLabel(code) {
  const info = langInfo(code);
  return `${info.flag} ${info.name}`.trim();
}

export function isRtl(code) {
  return Boolean(langInfo(code).rtl);
}
