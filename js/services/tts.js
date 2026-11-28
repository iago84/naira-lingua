import {languageLocale} from "../core/reading.js";
const KEY="naira-lingua:tts:voices:v1";
const LOCALES={es:"es-ES",en:"en",fr:"fr-FR",it:"it-IT",pt:"pt-PT",de:"de-DE",gl:"gl-ES",ja:"ja-JP",zh:"zh-CN",hi:"hi-IN",ur:"ur-PK",ar:"ar-SA",sw:"sw-KE"};
const synth=()=>typeof window!=="undefined"?window.speechSynthesis:null;
export function isTtsSupported(){return typeof window!=="undefined"&&"speechSynthesis"in window&&typeof window.SpeechSynthesisUtterance!=="undefined";}
export function availableVoices(lang){const s=synth();if(!s)return[];const prefix=String(LOCALES[lang]||languageLocale(lang)||lang).toLowerCase().split("-")[0];return s.getVoices().filter(v=>v.lang.toLowerCase().startsWith(prefix));}
export function setPreferredVoice(lang,voiceURI){try{const saved=JSON.parse(localStorage.getItem(KEY)||"{}");saved[lang]=voiceURI;localStorage.setItem(KEY,JSON.stringify(saved));return true;}catch(_){return false;}}
function chooseVoice(lang,voices){try{const uri=JSON.parse(localStorage.getItem(KEY)||"{}")[lang];const found=voices.find(v=>v.voiceURI===uri);if(found)return found;}catch(_){}const locale=String(LOCALES[lang]||languageLocale(lang)||lang).toLowerCase();return voices.find(v=>v.lang.toLowerCase()===locale)||voices.find(v=>v.lang.toLowerCase().startsWith(locale.split("-")[0]))||null;}
export function stopSpeaking(){synth()?.cancel();}
export function speakText(text,lang,options={}){const value=String(text||"").trim();if(!value||!isTtsSupported())return false;const s=synth();s.cancel();const u=new SpeechSynthesisUtterance(value);u.lang=LOCALES[lang]||languageLocale(lang)||lang||"en";u.rate=Math.min(1.2,Math.max(.65,Number(options.rate)||.9));const voices=availableVoices(lang),voice=chooseVoice(lang,voices);if(voice)u.voice=voice;s.speak(u);return true;}
export function waitForVoices(timeoutMs=1200){const s=synth();if(!s)return Promise.resolve([]);const current=s.getVoices();if(current.length)return Promise.resolve(current);return new Promise(resolve=>{let done=false;const finish=()=>{if(done)return;done=true;resolve(s.getVoices());};s.addEventListener?.("voiceschanged",finish,{once:true});setTimeout(finish,timeoutMs);});}
