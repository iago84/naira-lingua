export const READING_SYSTEMS = Object.freeze({
  ja:{label:"Hepburn rōmaji",kind:"romanization",locale:"ja-JP"},
  zh:{label:"Hanyu Pinyin · tonos",kind:"romanization",locale:"zh-CN"},
  hi:{label:"IAST",kind:"romanization",locale:"hi-IN"},
  ur:{label:"Roman Urdu",kind:"transliteration",locale:"ur-PK"},ar:{label:"DIN 31635 · árabe",kind:"romanization",locale:"ar-SA"},
  es:{label:"Alfabeto latino",kind:"native",locale:"es-ES"},en:{label:"Alfabeto latino",kind:"native",locale:"en"},
  fr:{label:"Alfabeto latino",kind:"native",locale:"fr"},it:{label:"Alfabeto latino",kind:"native",locale:"it"},
  pt:{label:"Alfabeto latino",kind:"native",locale:"pt"},de:{label:"Alfabeto latino",kind:"native",locale:"de"},
  gl:{label:"Alfabeto latino",kind:"native",locale:"gl"},sw:{label:"Alfabeto latino",kind:"native",locale:"sw"}
});
export function readingInfo(lang){return READING_SYSTEMS[String(lang||"").toLowerCase()]||{label:"Romanización pendiente",kind:"unknown",locale:String(lang||"")};}
export function getReading(term,lang){const value=String(term?.translit||"").trim();if(!value||value.normalize("NFC").toLowerCase()===String(term?.term||"").trim().normalize("NFC").toLowerCase())return null;const info=readingInfo(lang);return{text:value,label:info.label,kind:info.kind};}
export function languageLocale(lang){return readingInfo(lang).locale||String(lang||"");}
