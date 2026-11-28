# naira·lingua

**naira·lingua** es una plataforma web abierta para aprender cualquier idioma
desde y hacia cualquier otro: flashcards, quiz, lecciones, diccionario y
progreso. Es una **web estática** (vanilla JS, ES Modules, sin build), **PWA
instalable y offline**. El código es **MIT** y el contenido **CC-BY-SA**.

## Estructura

- `index.html` + `app.css`: shell de la aplicación.
- `js/`: lógica (router, store, i18n, datos) y vistas (`js/views/`).
- `data/`: dataset compilado del corpus, **versionado** (lo consume la web).
- `corpus/`: fuente del contenido (conceptos, idiomas y lecciones).
- `tools/`: validación y build del corpus (Python).
- `tests/`: tests Python de las herramientas.
- `js/tests/`: tests JS (Node).

## Servir en local

```powershell
python -m tools.build .
python -m http.server 8080
```

Abre `http://localhost:8080/`.

> El build debe ejecutarse **como módulo** (`python -m tools.build .`): los
> scripts de `tools/` usan imports relativos y no funcionan como script directo.

## Tests

```powershell
node --test js/tests/*.test.js
python -m pytest tests -q
python -m tools.check_all .
```

## Publicar en GitHub Pages

El sitio se sirve desde la rama `main` en la **raíz** del repositorio. `data/`
debe estar **versionado** (Pages no ejecuta Python).

El workflow [`.github/workflows/build-data.yml`](.github/workflows/build-data.yml)
regenera `data/` automáticamente: cuando un push a `main` toca `corpus/` o
`tools/`, valida el corpus y recompila el dataset, commiteando `data/` si cambió.
La fecha del manifiesto es **determinista** (proviene del último commit que tocó
`corpus/`), así que no se generan commits vacíos. También puede lanzarse a mano
desde la pestaña *Actions* (`workflow_dispatch`).

Para reproducir el resultado en local basta `python -m tools.check_all .`.

## Revisión de transliteraciones

La auditoría lingüística es de solo lectura y puede exportar una cola de revisión en CSV o JSON:

```bash
python -m tools.translit_audit corpus --format csv --output reports/transliteration-review.csv
python -m tools.translit_audit corpus --format json --output reports/transliteration-review.json
python -m tools.translit_audit corpus --langs ja,zh --format csv --output reports/transliteration-review-ja-zh.csv
```

Consulta [docs/LINGUISTIC_REVIEW.md](docs/LINGUISTIC_REVIEW.md) para el significado de cada incidencia y el protocolo de revisión. Los registros pendientes no se consideran incorrectos automáticamente y las lecturas verificadas no se sobrescriben.


## Paquete JSON multilingüe

El build genera también `data/multilingual-content.json`, un único paquete con:
- conceptos canónicos;
- términos agrupados por concepto e idioma;
- lecciones agrupadas por idioma;
- alfabetos y sistemas de escritura;
- códigos de todos los idiomas incluidos.

La aplicación puede cargarlo con `createDataSource().loadMultilingualContent()`. Se conservan los JSON por idioma para compatibilidad. Esquema: [schemas/multilingual-content.schema.json](schemas/multilingual-content.schema.json).

## Revisión asistida por IA

El revisor procesa términos, lecciones y alfabetos de los 12 idiomas. Compara los textos con los conceptos en español e inglés, comprueba el contexto entre idiomas y genera propuestas JSONL sin modificar el corpus.

Para ejecutarlo con LM Studio (servidor local OpenAI-compatible):

```bash
export NAIRA_LLM_BASE_URL="http://127.0.0.1:1234/v1"
export NAIRA_LLM_MODEL="nombre-del-modelo-cargado"
export NAIRA_LLM_API_KEY="lm-studio"
python -m tools.ai_content_review . --types concepts,terms,lessons,alphabets
```

Por defecto, el resultado se guarda en `reports/ai-review/proposals.jsonl`. El proceso es reanudable y registra la versión original, el modelo, la confianza y la explicación. No aplica cambios automáticamente. Guía: [docs/AI_LINGUISTIC_REVIEW.md](docs/AI_LINGUISTIC_REVIEW.md).
