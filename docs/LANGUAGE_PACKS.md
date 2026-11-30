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


## 14. African language expansion — draft packs

The repository now includes six additional African language packs, all kept in
`draft` and excluded from the application selector:

| Code | Endonym | English name | Locale | Initial orthography |
|---|---|---|---|---|
| `bm` | Bamanankan | Bambara | `bm-Latn-ML` | Latin |
| `ny` | Chichewa | Chewa | `ny-MW` | Latin |
| `wo` | Wolof | Wolof | `wo-SN` | Latin |
| `yo` | Yorùbá | Yoruba | `yo-NG` | Latin |
| `ha` | Hausa | Hausa | `ha-Latn-NG` | Boko Latin |
| `zu` | isiZulu | Zulu | `zu-ZA` | Latin |

Each pack has a descriptor, a basic A–Z alphabet starter, an empty terms corpus
and a lesson-authoring README. The A–Z starter is not an authoritative
orthography. Before activation, expand it with language-specific characters,
diacritics, digraphs and tone marks as applicable. In particular, preserve
Bambara `ɛ/ɔ/ŋ`, Yoruba tone marks and underdots, Wolof special letters, and
Hausa hooked consonants. Chewa and isiZulu also require language-specific
spelling and morphology review.

These six additions increase the registry from 13 to 19 packs, while the
number of active UI languages remains 12. No vocabulary or lessons have been
fabricated. Hausa is initially represented with Boko Latin; Ajami should be
considered a separate writing-system extension rather than mixed into this
starter pack. Bambara's N'Ko usage should likewise be assessed as a separate
script extension if product scope requires it.

### Activation checklist

A draft can be activated only after all of the following are true:

1. Its alphabet inventory is complete and reviewed by a competent speaker or
   authoritative linguistic source. Replace the generic A–Z starter where
   necessary; the alphabet validator rejects an empty inventory for active packs.
2. Terms are populated with correct orthography, definitions, examples,
   pronunciation/readings where required, provenance and compatible licenses.
3. Lessons contain the intended course coverage, not just translated strings.
   Flashcards, distractors, answer keys and feedback must agree with the lesson.
4. Native-speaker review has resolved orthographic, grammatical and regional
   variants. Mark review status honestly; machine-generated text is not
   automatically verified.
5. Run `python -m tools.check_all .`, `python -m pytest tests -q`,
   `python -m tools.language_registry --check-generated .`, then
   `python -m tools.build .` and commit all generated outputs.
6. Change only that descriptor's `status` to `active`, rebuild, and confirm
   the code appears in generated `js/langs.js` and the selector. Open a PR and
   verify CI and Pages after merge.

Do not activate a pack merely because its descriptor and empty scaffold pass
registry validation.
