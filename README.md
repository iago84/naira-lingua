# naira·lingua

**naira·lingua** es una plataforma web abierta para aprender cualquier idioma
desde y hacia cualquier otro: flashcards, quiz, lecciones, diccionario y
progreso. Es una **web estática** (vanilla JS, ES Modules), **PWA instalable y
offline**. El código es **MIT** y el contenido **CC-BY-SA**.

## Estructura

- `index.html` + `app.css`: shell de la aplicación.
- `js/`: lógica (router, store, i18n, datos) y vistas (`js/views/`).
- `data/`: dataset compilado del corpus, **versionado** (lo consume la web).
- `corpus/`: fuente del contenido (conceptos, idiomas y lecciones).
- `tools/`: validación y build del corpus (Python).
- `tests/`: tests Python de las herramientas.
- `js/tests/`: tests JS (Node).

## Instalación como aplicación

NAIRA LINGUA puede instalarse como PWA desde el botón **Instalar aplicación** de la barra superior. En Android y navegadores compatibles abre el diálogo nativo; en iPhone/iPad muestra el flujo Safari → Compartir → Añadir a pantalla de inicio. Requiere HTTPS (GitHub Pages) o localhost. Consulta [la guía de instalación y uso sin conexión](docs/PWA_INSTALLATION.md).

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
python -m tools.audit_lessons . --format markdown --output reports/lessons/coverage.md
```

## Publicar en GitHub Pages

El sitio se sirve desde la rama `main` en la **raíz** del repositorio. `data/`
debe estar **versionado** (Pages no ejecuta Python).

El workflow [`.github/workflows/build-data.yml`](.github/workflows/build-data.yml)
regenera `data/` automáticamente: cuando un push a `main` o a la rama de implementación
`docs/naira-lingua-2-implementation-plan` toca `corpus/` o `tools/`, valida el corpus y
recompila el dataset, commiteando `data/` si cambió.
La fecha del manifiesto es **determinista** (proviene del último commit que tocó
`corpus/`), así que no se generan commits vacíos. También puede lanzarse a mano
desde la pestaña *Actions* (`workflow_dispatch`).

Para reproducir el resultado en local basta `python -m tools.check_all .`.

## Revisión lingüística y editorial estática

El corpus es la fuente de verdad. Las traducciones, explicaciones y ejercicios se
preparan como contenido estático durante el trabajo editorial; la aplicación,
el build y los validadores no llaman a modelos ni a servicios de traducción.

El ciclo editorial distingue `draft`, `needs_review` y `verified`. Una
propuesta generada con asistencia de IA no equivale a una revisión nativa y
nunca se marca como verificada automáticamente. No se sobrescriben registros
verificados sin revisión explícita.

Consulta [docs/STATIC_EDITORIAL_WORKFLOW.md](docs/STATIC_EDITORIAL_WORKFLOW.md)
para el procedimiento completo y [docs/LINGUISTIC_REVIEW.md](docs/LINGUISTIC_REVIEW.md)
para interpretar la cola de auditoría de transliteraciones.

La auditoría es de solo lectura y puede exportar una cola CSV o JSON:

```bash
python -m tools.translit_audit corpus --format csv --output reports/transliteration-review.csv
python -m tools.translit_audit corpus --format json --output reports/transliteration-review.json
python -m tools.translit_audit corpus --langs ja,zh --format csv --output reports/transliteration-review-ja-zh.csv
```

Los registros pendientes no se consideran incorrectos automáticamente y las
lecturas verificadas no se sobrescriben.

## Paquete JSON multilingüe

El build genera también `data/multilingual-content.json`, un único paquete con:
- conceptos canónicos;
- términos agrupados por concepto e idioma;
- lecciones agrupadas por idioma;
- alfabetos y sistemas de escritura;
- códigos de todos los idiomas incluidos.

La aplicación puede cargarlo con `createDataSource().loadMultilingualContent()`.
Se conservan los JSON por idioma para compatibilidad. Esquema:
[schemas/multilingual-content.schema.json](schemas/multilingual-content.schema.json).


## Niveles curriculares provisionales

La migración de niveles CEFR es explícita e idempotente. Ejecuta:

```bash
python -m tools.apply_lesson_levels .
python -m tools.check_all .
python -m tools.audit_lessons . --format markdown --output reports/lessons/coverage.md
```

Los niveles se marcan `needs_review` porque son estimaciones editoriales por temática, no certificaciones CEFR. El script preserva niveles ya existentes.


## Añadir idiomas

El procedimiento operativo completo está en [docs/ADDING_LANGUAGES_RUNBOOK.md](docs/ADDING_LANGUAGES_RUNBOOK.md): preparar corpus y metadatos, actualizar el registro, generar datos, validar, ejecutar CI y publicar mediante PR. La especificación del formato y del scaffold sigue en [docs/LANGUAGE_PACKS.md](docs/LANGUAGE_PACKS.md).

El alta de idiomas se gestiona mediante Language Packs declarativos. La guía
incluye el scaffold seguro, metadatos, transliteración, revisión editorial y
validación previa a PR: [docs/LANGUAGE_PACKS.md](docs/LANGUAGE_PACKS.md#12-contributor-workflow--add-a-language).

Vista previa (no escribe archivos):

```bash
python -m tools.new_language . --code ru --name "Русский" \
  --name-en "Russian" --locale ru-RU --script cyrillic \
  --direction ltr --transliteration-mode manual
```

Tras revisar el plan, añade `--apply`. Antes de abrir PR, ejecuta
`python -m tools.language_registry --check-generated .` y la suite de CI.


## Estado de cobertura multilingüe y expansión

La matriz estructural de pares dirigidos y el plan de ampliación se documentan en [reports/2026-12-15-directed-pair-audit.md](reports/2026-12-15-directed-pair-audit.md) y [docs/LANGUAGE_EXPANSION_ROADMAP.md](docs/LANGUAGE_EXPANSION_ROADMAP.md). Los paquetes nuevos permanecen en `draft` hasta disponer de contenido, revisión y pruebas suficientes.

## QA de navegador y accesibilidad

La batería E2E usa Playwright y axe-core. Para ejecutarla localmente:

```bash
npm install --no-save --no-package-lock @playwright/test@1.56.1 @axe-core/playwright@4.10.2
npx playwright install chromium
npx playwright test
```

El workflow de GitHub Actions ejecuta estas pruebas en Chromium y publica el informe HTML, capturas y trazas como artefacto cuando corresponde. Consulta [la auditoría responsive y de accesibilidad](docs/ACCESSIBILITY_RESPONSIVE_AUDIT.md) para conocer cobertura, limitaciones y matriz de dispositivos.


## Paquetes editoriales por pareja de idiomas

El exportador `tools.editorial_export` genera libros XLSX con hojas por modalidad
(lecciones, vocabulario, flashcards, quiz, diálogos, listening, matching,
ordering, escritura, incidencias y revisión), además de CSV independientes.
Los paquetes son de solo lectura respecto al corpus y distinguen cada dirección
(ES→ZH no es lo mismo que ZH→ES). Consulta [la guía de paquetes editoriales](docs/EDITORIAL_PAIR_WORKBOOKS.md).

Exportar una pareja:

```bash
python -m pip install openpyxl
python -m tools.editorial_export . --source es --target zh --format both --output reports/editorial
```

Exportar todos los pares dirigidos activos:

```bash
python -m tools.editorial_export . --all --format both --output reports/editorial
```

También existe el workflow manual **Editorial pair exports** en GitHub Actions,
que publica un ZIP de los paquetes como artefacto descargable.

Las correcciones editoriales aprobadas pueden reconciliarse desde la hoja REVIEW
con `python -m tools.editorial_import . --input reviewed-ES-ZH.csv` (vista previa).
La escritura requiere `--apply`, crea copias de seguridad y rechaza el lote si
alguna fila aprobada no cumple las reglas. Consulta la guía antes de aplicar.
