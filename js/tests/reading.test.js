import{test}from"node:test";import assert from"node:assert/strict";import{readingInfo,getReading,languageLocale}from"../core/reading.js";
test("Mandarin uses tone-marked Hanyu Pinyin",()=>{assert.equal(readingInfo("zh").label,"Hanyu Pinyin · tonos");assert.equal(getReading({term:"你好",translit:"nǐ hǎo"},"zh").text,"nǐ hǎo");assert.equal(languageLocale("zh"),"zh-CN");});
test("Japanese and Urdu conventions are distinct",()=>{assert.match(readingInfo("ja").label,/Hepburn/);assert.match(readingInfo("ur").label,/Roman Urdu/);assert.equal(languageLocale("ur"),"ur-PK");});
test("empty or duplicated reading is suppressed",()=>{assert.equal(getReading({term:"hello",translit:"hello"},"en"),null);assert.equal(getReading({term:"你好",translit:""},"zh"),null);});
