# NAIRA-LINGUA — Language Packs v1

**Status:** architecture proposal approved for implementation planning  
**Branch:** `feat/language-packs-registry-v1`  
**Scope:** make adding a language a data operation, not a source-code editing exercise.  
**Compatibility:** preserve the existing 12 language codes, corpus files, generated datasets and public static/offline runtime.

## 1. Audit findings (main at 68b0fc9)

The repository already has a useful foundation:

- `corpus/languages/<code>/terms.jsonl` and `lessons/*.json` are the editorial source of truth.
- `corpus/alphabets/<code>.json` declares script and writing direction; transliteration already discovers scripts from these files.
- `tools/new_language.py` provides a dry-run/apply scaffold.
- `tools/build.py` compiles language datasets and the unified multilingual package.
- The application currently imports a manually maintained `LANGS` object from `js/langs.js`.

The remaining friction is duplicated metadata and hard-coded language policies:

1. A new language requires a manual entry in `js/langs.js`.
2. Script and direction policies are partly hard-coded in validators and the transliteration fallback map.
3. Non-Latin alphabet scaffolding is only a printed generic template.
4. The JSON Schema contains language-specific branches for ja/zh/hi/ur.
5. The current scaffold does not create a durable, validated language descriptor.
6. There is no single registry check that proves UI metadata, corpus folders, alphabet metadata and generated output agree.

## 2. Target layout

Each language becomes a self-contained pack:

```text
corpus/
  languages/
    <code>/
      language.json       # required pack descriptor (new)
      terms.jsonl         # required editorial vocabulary source
      lessons/
        *.json            # static lesson content
  alphabets/
    <code>.json           # required script/orthography catalogue
  concepts.jsonl          # shared language-neutral concepts
data/
  languages.json          # deterministic generated registry
  terms.<code>.json
  lessons.<code>.json
  alphabets.json
  multilingual-content.json
```

The existing corpus paths remain unchanged. The descriptor is additive and is the authoritative source for display metadata and language-level technical policy.

## 3. Descriptor contract — v1

Example (illustrative values; a real pack must be reviewed before activation):

```json
{
  "schema_version": 1,
  "code": "ru",
  "name": "Русский",
  "name_en": "Russian",
  "flag": "🇷🇺",
  "locale": "ru-RU",
  "script": "cyrillic",
  "direction": "ltr",
  "transliteration": {
    "mode": "provider",
    "provider": "cyrillic-table",
    "label": { "es": "Transliteración", "en": "Transliteration" }
  },
  "status": "draft"
}
```

Required fields:

| Field | Contract |
|---|---|
| `schema_version` | Integer, currently 1 |
| `code` | Lowercase ISO-style 2–3 letter code; must match directory |
| `name` | Endonym, non-empty |
| `name_en` | English display name, non-empty |
| `flag` | Display glyph/emoji; never used as identity |
| `locale` | BCP-47 locale |
| `script` | Script identifier matching alphabet descriptor |
| `direction` | `ltr` or `rtl`, matching alphabet descriptor |
| `transliteration.mode` | `none`, `manual`, or `provider` |
| `status` | `draft`, `active`, or `deprecated` |

Optional fields may include `font_family`, `writing_system`, `region`, `notes`, `transliteration.provider` and localized reading labels. Do not store secrets, network endpoints or model prompts in a language pack.

## 4. Single-source-of-truth rules

- `language.json` owns code, endonym, English name, locale, flag, script, direction, status and transliteration policy.
- `alphabets/<code>.json` owns actual glyph catalogue, orthographic sections and per-character readings.
- `terms.jsonl` owns vocabulary and editorial provenance.
- `lessons/*.json` own localized pedagogical content.
- `concepts.jsonl` remains language-neutral.
- No language-specific translation or model call is allowed at runtime.
- No existing verified content is overwritten by scaffolding or build steps.

The alphabet descriptor and language descriptor must agree on `lang`, `script` and `direction`. The validator must report disagreement rather than silently choosing one.

## 5. Registry and compatibility strategy

The build reads all valid `language.json` descriptors in deterministic code order and writes `data/languages.json` (all statuses, including draft and deprecated). It also generates the legacy `js/langs.js` compatibility module from the same registry, but exports only `active` packs so draft/deprecated languages cannot be selected in the UI. Current imports continue to work without a runtime migration.

Consequences:

- Adding a language no longer requires hand-editing JavaScript.
- `js/langs.js` becomes generated output; direct edits are rejected by a drift check.
- Existing UI consumers continue to use `LANGS`, `langInfo`, `langLabel` and `isRtl`.
- `data/languages.json` is the canonical metadata inventory; the compiled manifest continues to describe corpus datasets, while `js/langs.js` exposes active packs only.
- Deprecated packs remain in the corpus for historical reproducibility but are excluded from new pair selection unless explicitly requested.

Do not switch the app to asynchronous registry loading in v1. That would unnecessarily widen the change and risk startup/offline regressions.

## 6. Tooling changes

### `tools/new_language.py`

Keep dry-run as the default. Add:

- `--locale`, `--name-en`, `--status` and transliteration policy options.
- Creation of `language.json` with validated metadata.
- Script-aware alphabet starter templates; only generate actual glyph inventories when they are deterministic and safe (Latin A–Z). Never fabricate non-Latin orthography.
- Refuse to overwrite any existing descriptor, terms or lesson file.
- Idempotent behavior when an existing pack exactly matches requested metadata; report conflicts otherwise.
- Print the next editorial, alphabet, transliteration and QA steps.

### Registry validation

Add a dedicated validator that checks:

1. Descriptor JSON shape, supported schema version and valid code.
2. Directory code equals descriptor code.
3. Unique codes and required metadata.
4. Script/direction agreement with alphabet descriptor.
5. Required corpus paths and valid JSONL.
6. Transliteration mode/provider compatibility.
7. Active registry codes equal the UI registry and build manifest.
8. No orphan alphabet, language folder or generated registry entry.

Replace language-specific direction/script assumptions with descriptor-driven policy where possible. Keep provider implementations keyed by script/provider capability, not by language code.

### Build and CI

- Build registry deterministically before compiling language datasets.
- Generate `js/langs.js` and `data/languages.json` from descriptors.
- Add a check mode that fails on generated-file drift without writing.
- Validate the registry in `tools.check_all` before dataset compilation.
- Preserve reproducible timestamps and offline behavior.
- Add tests for a Latin pack, RTL Arabic-script pack, CJK pack, unknown provider, duplicate code, descriptor/alphabet mismatch, dry-run, idempotency and no-overwrite guarantees.

## 7. Build commands and generated-file policy

- `python -m tools.build .` validates descriptors and regenerates `data/languages.json` plus the backwards-compatible `js/langs.js` adapter before compiling datasets.
- `python -m tools.language_registry --check-generated .` performs a read-only drift check and exits non-zero if either generated file is missing or stale.
- CI tests compare both committed generated files byte-for-byte with the deterministic renderer. Hand-editing either generated file is not supported; change the language descriptor and rebuild instead.
- The build-data workflow commits generated `data/**` and `js/langs.js` together so the browser registry cannot drift from the corpus.

## 8. Transliteration policy

Transliteration is a capability, not an assumption that every non-Latin script can be converted by one generic algorithm.

- `none`: no romanization is expected or displayed.
- `manual`: readings are authored in corpus/alphabet data and must be validated for completeness where required.
- `provider`: a named deterministic local provider is available; provider coverage and failures are reported.
- Provider absence must never silently produce a blank string that passes validation.
- Existing Hindi and Urdu curated readings remain untouched.
- Japanese Hepburn and Chinese tone-marked pinyin retain their existing specialized providers.

## 9. Implementation sequence

| Step | Deliverable | Acceptance |
|---|---|---|
| LP-01 | Descriptor JSON Schema + 12 existing descriptors | All current languages represented without metadata loss |
| LP-02 | Registry loader and validator | Errors are actionable; no hard-coded language list |
| LP-03 | Deterministic registry build + generated JS compatibility module | Repeat build creates no diff |
| LP-04 | Upgrade `new_language` scaffold | Dry-run, apply, idempotency and no-overwrite tests pass |
| LP-05 | Script/provider policy migration | Existing transliteration outputs unchanged |
| LP-06 | CI and documentation | Full Python + JS suites pass; generated artifacts clean |
| LP-07 | Trial language pack | Add one new language on a feature branch without hand-editing application source |

## 10. Non-goals and safeguards

- No changes to the 240 existing lesson files in this phase.
- No automatic translation or runtime LLM dependency.
- No automatic claim of linguistic verification.
- No deployment or production configuration changes.
- No force-push and no direct writes to `main`.
- Existing 12 languages and their content remain backward-compatible.

## 11. Definition of done

A contributor can add a language using one documented command and a language descriptor, fill the pack's editorial data, then run one validation/build command. The new language appears in the UI and compiled dataset without manually editing application source. Existing language data, flashcards, lesson IDs, offline behavior and generated outputs remain stable.


### LP-04 — Alta segura mediante CLI

La herramienta `tools.new_language` crea un Language Pack declarativo sin editar
`js/langs.js` (archivo generado). El comportamiento predeterminado es dry-run:

```bash
python -m tools.new_language . --code ru --name "Русский" \
  --name-en "Russian" --locale ru-RU --script cyrillic \
  --direction ltr --flag "🇷🇺" --transliteration-mode manual
```

Para materializarlo, añade `--apply`. El estado inicial predeterminado es
`draft`; también se puede indicar `--status active|deprecated`. La transliteración
admite `--transliteration-mode none|manual|provider` y `--provider` únicamente
para proveedores locales ya registrados y compatibles con el script.

- El comando valida el descriptor antes de escribir.
- Comprueba todos los destinos antes de la primera escritura: un archivo distinto
  provoca aborto atómico, sin sobrescribir datos.
- Un scaffold idéntico es idempotente.
- Para `latin/ltr` genera sólo A–Z como punto de partida explícitamente incompleto.
- Para otros scripts crea metadatos de alfabeto con `sections: []`; no inventa
  glifos, inventarios, lecturas ni transliteraciones.
- Incluye `lessons/README.md` para que Git pueda versionar la carpeta vacía.

Después de completar el contenido editorial, ejecutar
`python -m tools.build .`, `python -m tools.check_all .` y las suites de tests.
Los packs en estado `draft` se incluyen en el registro de datos, pero no en la
selección de idiomas de la interfaz.

La validación de alfabetos admite explícitamente `sections: []` sólo para packs
`draft`: es un estado de inventario pendiente, no una afirmación de que el
alfabeto esté completo. Al pasar a `active`, vuelve a exigirse al menos una
sección con signos y columnas válidos. La dirección y el script se contrastan
con el descriptor cuando está disponible.


### LP-05 — Políticas declarativas de escritura y transliteración

Los descriptores son ahora la fuente de política para los procesos de corpus:

- `tools.translit` obtiene `script`, `transliteration.mode` y `provider`
  desde `language.json`; el alfabeto sirve como respaldo del script.
- `none` y `manual` no recalculan ni sustituyen lecturas existentes.
  `provider` ejecuta únicamente el proveedor local declarado.
- Los proveedores registrados son `pykakasi-hepburn` (japanese),
  `pypinyin-tone` (han), `cyrillic-table` (cyrillic) y `greek-table` (greek).
  El registro rechaza cualquier proveedor/script incompatible.
- `tools.translit_audit` determina si debe existir una lectura, el script
  esperado y la necesidad de revisión humana a partir de los metadatos, no de
  listas de códigos de idioma.
- `tools.validate_alphabets` contrasta script y dirección con el descriptor;
  ya no necesita mapas de idioma para esas dos propiedades.

Las tablas cirílica y griega siguen siendo romanizadores deterministas locales.
No se activan automáticamente por detectar el script: sólo se ejecutan cuando
el descriptor declara `mode: provider` y el proveedor correspondiente. Los
idiomas existentes en modo manual conservan sus lecturas curadas.

La validación de términos (`tools.validate`) y el schema unificado ya no
contienen ramas condicionales por código ISO. El schema conserva los campos
estructurales comunes; la validación Python aplica script y exigencia de lectura
usando el descriptor del idioma. Un pack con `transliteration.mode: none` no
necesita columna ni valor romanizado, incluso si su escritura no es latina.


## 12. Contributor workflow — add a language

### A. Preview the pack

Run the scaffold from the repository root. Dry-run is the default:

```bash
python -m tools.new_language . \
  --code ru --name "Русский" --name-en "Russian" --locale ru-RU \
  --script cyrillic --direction ltr --flag "🇷🇺" \
  --transliteration-mode manual
```

For a provider-backed script, select a provider already listed in
`tools/language_registry.py`, for example
`--transliteration-mode provider --provider cyrillic-table`. The provider must
match the declared script. Do not select a provider merely because it exists;
confirm that its orthographic coverage is appropriate for the language.

### B. Materialize and curate

Add `--apply` only after reviewing the plan. The scaffold creates
`language.json`, alphabet metadata, an empty `terms.jsonl`, and a tracked
`lessons/README.md`. It never edits `js/langs.js` or overwrites conflicting
content. A non-Latin alphabet starts with an empty inventory and remains
`draft` until its glyphs and readings are authored from reliable sources.

Complete terms with provenance and license, then author lesson files. Do not
change a pack to `active` until its alphabet, readings, vocabulary, lessons,
flashcards and exercise answers have been reviewed.

### C. Validate before opening a PR

Run:

```bash
python -m tools.language_registry --check-generated .
node --test js/tests/*.test.js
python -m pytest tests -q
python -m tools.check_all .
python -m tools.audit_lessons . --format markdown
```

The registry drift command is read-only and must pass against committed
`data/languages.json` and `js/langs.js`. If metadata changed, run
`python -m tools.build .` and commit the generated files with the descriptor.
CI repeats the drift check before running the test suites, so a stale generated
registry cannot be silently repaired by the CI build.

### D. Pull request expectations

- Keep the new pack in `draft` unless editorial verification is complete.
- Include descriptor, alphabet, terms, lessons and any required generated output.
- Include tests for provider/script policy when adding a provider.
- Do not modify unrelated language lessons or transliteration outputs.
- Require green CI; merge through a PR and verify the post-merge data and Pages workflows.


## 13. LP-07 trial — Russian draft pack

The repository includes a real trial pack for Russian (`ru`) created from the
LP-04 scaffold contract:

- `language.json`: `ru-RU`, Cyrillic, LTR, provider `cyrillic-table`, status
  `draft`.
- `corpus/alphabets/ru.json`: metadata only, with an empty inventory awaiting
  linguistic authoring.
- `terms.jsonl` and `lessons/`: intentionally empty; no translations or
  lessons have been fabricated.
- `data/languages.json`: includes the draft descriptor.
- `js/langs.js`: remains unchanged because only active packs are selectable.

The trial demonstrates that a new code and script can pass registry validation
and be represented in generated metadata without editing application source.
It does not claim that Russian content is ready for learners. Activation remains
blocked on a reviewed Cyrillic inventory, sourced vocabulary, lessons,
flashcards and exercise QA.


## 14. African language pilot packs — Bambara and Chewa

Two additional draft packs are included as an initial African-language pilot:

| Code | Endonym | English name | Locale | Script | Status |
|---|---|---|---|---|---|
| `bm` | Bamanankan | Bambara | `bm-ML` | Latin | draft |
| `ny` | Chichewa | Chewa | `ny-MW` | Latin | draft |

### Orthographic notes

- **Bamanankan:** the draft inventory uses a published 40-grapheme proposal containing
  `ɛ`, `ɔ`, `ŋ`, `ɲ` and multi-character graphemes. Academic literature documents
  several historical and current conventions, so this is a sourced working proposal,
  not a claim that one inventory is universally accepted. Local speaker/editor review
  is required before activation.
- **Chichewa:** the draft includes the Latin letters plus `ŵ`, and records common
  consonant spellings separately from independent letters. The language has
  contrastive vowel length; tone is generally not marked in ordinary text. The
  teaching rules must preserve these distinctions where pedagogically relevant.

Both packs have empty term corpora and lesson directories. They are present in
`data/languages.json` but excluded from the generated language selector while
their status remains `draft`.

### Editorial sources

- Bamanankan grapheme discussion: *Language Policy in Africa*, vol. 2, no. 1
  (2026), section on the Bamanan alphabet, DOI
  `10.36950/lpia-02-01-2026-7`.
- Chichewa spelling rules: African Academy of Languages (ACALAN), *Cinyanja /
  Chichewa VCBLC Technical Report* (2012).
- Malawi orthography and `ŵ`: UK Permanent Committee on Geographical Names,
  *Malawi Toponymic Factfile* (2025).
- Language identifiers: Unicode CLDR locale data for Bambara (`bm`) and Nyanja
  (`ny`).

Neither pack is ready for learners. Activation requires a reviewed full
orthographic guide, vocabulary with provenance, lessons, exercises and
flashcards, plus a native-speaker QA pass.


## 15. Further African language expansion — draft packs

Four additional packs extend the initial Bambara/Chewa pilot:

| Code | Endonym | English name | Locale | Initial writing |
|---|---|---|---|---|
| `wo` | Wolof | Wolof | `wo-SN` | Latin |
| `yo` | Yorùbá | Yoruba | `yo-NG` | Latin |
| `ha` | Hausa | Hausa | `ha-Latn-NG` | Boko Latin |
| `zu` | isiZulu | Zulu | `zu-ZA` | Latin |

All four are deliberately `draft`, with empty terms and lessons. Their A–Z
inventories are technical starters only, not complete orthographies. Before
content authoring or activation, extend and review the writing rules:

- **Wolof:** include the orthographic characters and distinctions used in
  standard Wolof, including `ñ`, `ŋ` and `ë`, and document digraphs correctly.
- **Yoruba:** tone marks and underdots are essential, including distinctions
  such as `ẹ`, `ọ`, `ṣ`; preserve combining marks and Unicode normalization.
- **Hausa:** this pack uses Boko Latin. Add `ɓ`, `ɗ`, `ƙ` and long-vowel
  conventions. Ajami is a separate Arabic-script extension, not a transliteration
  of the Latin inventory.
- **isiZulu:** document digraphs and click consonants in a way that distinguishes
  orthographic sequences from single letters and preserves correct pronunciation.

The four packs increase the total registry to 19 (12 active and 7 draft,
including Russian, Bambara and Chewa). No terms or lessons have been fabricated.
The packs are registered in `data/languages.json` and excluded from the UI
selector until their descriptors are intentionally promoted to `active`
after editorial QA.


## 16. Russian (ru) — orthography and pronunciation baseline

The existing Russian draft pack now has a curated starter catalogue for the
modern 33-letter Cyrillic alphabet. It is grouped into 10 vowel letters,
21 consonant letters and the two signs ъ and ь. Letter names are supplied
in Cyrillic; the translit field is a practical romanization aid and must not
be mistaken for IPA or a pronunciation guarantee.

Editorial rules for this pack:

- Keep ё distinct in teaching material. Although ordinary Russian print
  often substitutes е for ё, learner-facing examples should write ё
  consistently where the intended spelling requires it, because it identifies
  stress and/or pronunciation distinctions.
- Never teach ъ or ь as vowels or as independently pronounced sounds.
  Their functions are orthographic; ь commonly marks consonant softness,
  while ъ separates a prefix-final consonant from a following iotated vowel
  in defined contexts.
- Teach the four iotated vowel letters е, ё, ю, я with their context-sensitive
  behaviour: they can indicate a preceding palatalized consonant and/or a
  /j/ glide plus vowel, depending on position.
- Russian word stress is mobile and normally unmarked in ordinary text.
  Learner vocabulary must mark stress where ambiguity or pronunciation
  instruction requires it. Do not infer stress from the romanization.
- Explain vowel reduction separately from spelling. Unstressed vowels are
  pronounced differently from their stressed counterparts; a simple letter-to-
  Latin mapping cannot encode this.
- Distinguish hard and palatalized consonants. Do not represent palatalization
  as a universal fixed rule based only on the next letter; include exceptions
  and lexical examples in later phonetics material.
- Preserve Cyrillic Unicode characters exactly. Do not normalize ё to е
  in corpus terms, search keys or flashcard answers.

### Sources and editorial basis

- Institute of the Russian Language, Russian spelling reference and alphabet
  materials: https://orfo.ruslang.ru/docs/biblio/russkoe_pravopisanie_s_kommentariiami_1.pdf
- Cambridge, Journal of the International Phonetic Association, “Russian”:
  https://www.cambridge.org/core/journals/journal-of-the-international-phonetic-association/article/russian/55589EC639ADEF1764B5ECD0B76970FA
- A Reference Grammar of Russian, chapter on sounds and vowel reduction:
  https://d15ormzb35khq6.cloudfront.net/Reference%20Grammar%20Russian.pdf
- Duke University, Leaping Into Russian, introductory phonetics and stress:
  https://slaviccenters.duke.edu/sites/slaviccenters.duke.edu/files/site-images/LeapingIntoRussian-i.pdf

The alphabet catalogue is a first editorial baseline, not a complete phonetics
course. Vocabulary, stress-marked readings, dialogues, flashcards and lessons
remain un-authored. Keep the pack in draft until those datasets receive
linguistic review, including review by a competent Russian speaker.


## 17. Russian — complete static 20-unit course draft

The Russian draft pack now contains all 20 lesson files (provisional A1–B1), adapted from the
repository's existing Spanish/English lesson JSON bases. The shared concept
IDs and all 12 interface-localized title/objective/explanation fields are
preserved. The Russian course adds 216 vocabulary records to the first 24
terms, for **240 linked terms across 20 lessons**.

Each lesson contains:
- A three-column Spanish / English / Russian vocabulary table.
- Russian forms with deterministic practical romanization.
- Multiple-choice exercises with four unique options and the correct answer
  included, plus typing practice with the Russian answer and reading aid.
- Language notes for important distinctions such as adjective agreement,
  verb aspect, semantic differences and cultural loanwords.
- The base lesson's level metadata, explicitly marked `needs_review`.

The vocabulary terms are linked to the language-neutral concept IDs and feed
the static term dataset used by vocabulary/flashcard features. No runtime LLM
or translation service is used.

### Editorial and pronunciation safeguards

- All 240 terms and all 20 lessons remain `needs_review`; the Russian pack
  remains `draft` and is not selectable in the UI.
- The original 24 terms retain their IPA entries. New IPA entries are left
  unset until a competent speaker can verify stress, vowel reduction and
  palatalization. Do not treat romanization as phonetic transcription.
- Adjectives are generally presented in masculine nominative singular;
  learners must be taught agreement in gender, number and case.
- Verbs are presented in infinitive forms; aspect and conjugation need further
  structured lessons. The unit on common verbs notes that present-tense
  быть is commonly omitted in Russian nominal sentences.
- Lexical alternatives and culturally specific terms are accompanied by
  notes where context matters. Preserve ё as a distinct character.

### Source register and review

The UN curriculum, MSU open textbook, University of Arizona beginner syllabus
and Cambridge JIPA remain the references for the initial greetings/numbers
and phonetic framework. The expanded vocabulary records cite Gramota.ru's
dictionary/reference library and the Open Russian dictionary as lexical
reference targets. The AI-assisted entries are original editorial mappings,
not copied dictionary definitions or exercises. All records remain
`needs_review` until checked by a competent Russian speaker and a pedagogical
reviewer.

## 18. Russian course localization QA

A follow-up quality pass localized the learner-facing lesson metadata for all
20 Russian lessons:
- Russian titles, learning objectives and explanations.
- Russian labels for multiple-choice and typing exercises.
- Russian-language grammar and usage notes.
- Separate Spanish and English note arrays, correcting the earlier duplication
  of Spanish text inside the English field for units 3–19.

The content remains static, concept-linked and draft-only. This metadata pass
does not certify lexical accuracy, pronunciation, stress, declension or
conjugation. All Russian terms and lessons remain `needs_review`; the pack
must not be activated until those checks and competent-speaker review are
complete.
