# Reading, transliteration and pronunciation

These are separate concepts:
- Native script: the language's original writing.
- Romanization/transliteration: conventional representation in Latin characters.
- IPA: phonetic notation, not interchangeable with romanization.
- Audio: a spoken rendering from a human recording or TTS engine.

## Corpus conventions
| Language | Convention | Qualification |
|---|---|---|
| Japanese | Hepburn rōmaji | Preserve long vowels and particle readings (は is wa when used as a particle). |
| Mandarin | Hanyu Pinyin with tone marks | Tone marks are phonemic; tone sandhi is a spoken phenomenon. |
| Hindi | IAST-style transliteration | Diacritics distinguish retroflex, aspirated and long-vowel sounds. |
| Urdu | Curated Roman Urdu | No universal spelling standard; human review is required. |
| Arabic (future corpus) | DIN 31635 | Preserve ḥ, ʿ, ṯ, ḏ, ṣ, ḍ, ṭ, ẓ, ġ and ḫ; never approximate these with Spanish consonants. |
| Latin-script languages | Native spelling | Do not duplicate source as fake transliteration. |

The corpus includes Urdu in an Arabic-derived script. It does not yet include Arabic (ar). Do not label Urdu readings as Arabic transliteration.

## TTS
The first adapter uses browser Web Speech API. It is free and needs no key, but voice quality and availability depend on browser/OS. Offline speech works only when a local voice is installed. The pronunciation panel lets learners select the language and an installed voice, save a preferred voice per language, adjust speech rate (0.65×–1.2×), and preview the selected language. Preferences are stored locally in the browser. If no matching voice exists, the browser default is used; this fallback is surfaced in the panel. Voice lists refresh when the browser reports newly loaded voices.

Future options include recorded native-speaker audio or a self-hosted Piper service. Remote providers must be opt-in, disclose where text is sent and never expose provider secrets in frontend code.

## Quality workflow
Run: python -m tools.translit_audit corpus
Strict checks: python -m tools.translit_audit corpus --strict

The audit detects missing readings, identical source/readings, script mismatches and machine-imported or pending-review entries needing human review. It cannot certify phonetic correctness; human/native-speaker review remains necessary.
