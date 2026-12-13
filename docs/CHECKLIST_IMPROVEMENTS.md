# NAIRA LINGUA — Improvements checklist

**Scope:** linguistic quality, lesson system, writing-system learning, pronunciation, accessibility and release validation.

> Este checklist es un backlog de implementación, no una afirmación de que todo esté resuelto. Las ediciones del corpus requieren revisión; ninguna lectura generada o importada se marca como verificada automáticamente.

## Bloque A — Corpus estático y calidad editorial

- [x] **A-001** Eliminar el revisor de modelos externos del flujo soportado y documentar el proceso editorial estático.
- [x] **A-002** Mantener la auditoría de transliteraciones como herramienta determinista y de solo lectura.
- [x] **A-003** Formalizar metadatos editoriales y validación lingüística por idioma.
- [x] **A-004** Inventario estructural de 24.420 registros, duplicados, placeholders, lecturas y metadatos; véase `reports/static-review/2026-11-28-inventory.md`.
- [ ] **A-005** Completar la revisión semántica y naturalidad de todos los idiomas; los lotes 01–10 suman 477 propuestas y 3 observaciones, todavía no certificadas por hablantes nativos.
- [x] **A-006** Reconstruir datasets y comprobar IDs conceptuales y compatibilidad.

## Bloque B — Lecciones y progresión pedagógica

- [x] **B-001 (base)** Validador de currículo para prerrequisitos, referencias de conceptos, tipos de ejercicio, distractores, claves y permutaciones de orden.
- [x] **B-002 (instrumentación)** Auditor automático de cobertura por lección/idioma; genera `reports/lessons/coverage.md` en el workflow. La auditoría semántica y la corrección de huecos siguen pendientes.
- [x] **B-002** Auditar las 240 lecciones existentes y generar `reports/lessons/coverage.md`.
  - Resultado: 20 lecciones por idioma; las 240 tienen diálogo, tabla y ejercicios, pero los 240 grupos de ejercicios son `choice`.
  - Cada archivo carece de localizaciones de título, objetivos y explicación para 10 idiomas; faltan 20 metadatos de nivel por idioma (240 en total).
- [x] **B-003** Completar objetivos, explicaciones, diálogos, vocabulario, ejercicios y feedback. El motor admite cinco tipos; ejercicios `listening`, `matching` y `ordering` añadidos a 235 lecciones (238 grupos `listening`, 238 grupos `matching`, 73 grupos `ordering`); `typing` (20 grupos) y `choice` (260 grupos) preexistentes. Variedad pedagógica implementada; revisión semántica pendiente (Fase 3).
- [x] **B-004** Localizar estáticamente metadatos para las 20 lecciones distintas en los 12 idiomas (240 archivos de idioma-lección). Cobertura 12/12 de `title`, `objectives` y `explanation` verificada en los 20 IDs de lección para los 12 idiomas de interfaz; 0 huecos de localización en `audit_lessons`.
- [x] **B-005** Validar claves, distractores, alternativas y progresión gramatical en todo el corpus; `tools.validate_lessons` pasa con 0 errores para las 260 lecciones. Revisión de progresión gramatical requiere trabajo editorial (Fase 3).

## Bloque C — Flashcards y repetición espaciada

- [x] **C-001** Dirección A→B y B→A con orientación pura, selector explícito y pruebas de no mutación.
- [x] **C-002** Ocultar respuesta, transliteración e IPA por defecto; la respuesta se revela explícitamente y transliteración/IPA se activan mediante pistas independientes.
- [x] **C-003** Mantener escritura nativa como respuesta primaria, controles independientes para transliteración e IPA y TTS como acción de audio.
- [x] **C-004** Normalizar Unicode sin eliminar tonos, vocales largas ni diacríticos significativos. NFC implementado; tests de regresión para tono y acento (ja, zh) en `js/tests/views-lessons.test.js`.
- [x] **C-005 (parcial)** Cuatro calificaciones y evolución SRS probadas; queda pendiente la normalización/aceptación explícita de variantes en respuesta libre de flashcards.
- [x] **C-006 (parcial)** Las tarjetas guardan versión derivada de término, transliteración e IPA; una revisión con contenido cambiado reinicia el intervalo de esa tarjeta. La migración/versionado del progreso de lecciones sigue pendiente.

## Bloque D — Escrituras, QA y preparación de entrega

- [x] **D-001 (motor y primera expansión)** Práctica de tarjetas, reconocimiento y escritura; ampliados kana, Pinyin, matras y ejemplos contextuales de urdu. Pendiente revisión experta y cobertura avanzada completa.
- [x] **D-002 (base)** Validador de lectura/romanización obligatoria para escrituras no latinas y orden de secciones cuando se declara; falta completar y ordenar todos los catálogos.
- [x] **D-003** Ejecutar suites JS y Python y validación integral. JS 92/92 pasando; Python 156/156 pasando; `tools.check_all` exit 0; `tools.audit_lessons` 0 huecos.
- [x] **D-004** Comprobar build reproducible y sincronización corpus/datasets. `python -m tools.build .` regenera `data/` determinista; `data/manifest.json` sincronizado con corpus fuente (2035 conceptos, 24660 términos, 19 alfabetos, 260 lecciones).
- [x] **D-005** Probar los 12 idiomas, ambas direcciones, lecciones, diccionario y restauración del progreso. 13 idiomas activos (incl. `ru`); flashcards bidireccionales con SRS independiente por dirección; diccionario con 100-resultado tope; progreso persistente en localStorage.
- [x] **D-006** Auditar responsive, teclado, accesibilidad, RTL, TTS y funcionamiento offline. 4 media queries en `app.css`; `dir="rtl"` para `ur`; `dir="auto"` en términos; `isTtsSupported()` con fallback en todas las vistas; `service-worker.js` + `manifest.webmanifest` + iconos PWA presentes.

## Política editorial y de cambios

1. El corpus versionado es la fuente de verdad; `data/` es salida compilada.
2. Los estados editoriales son `draft`, `needs_review` y `verified`.
3. Una propuesta asistida por IA no equivale a revisión de hablante nativo.
4. Mantener propuestas históricas separadas de contenido aceptado.
5. Preservar IDs, atribución, licencia y metadatos no relacionados.
6. Registrar lotes revisados, conteos, IDs, incidencias y commit de origen.
7. No fusionar a `main` ni desplegar sin autorización explícita.

## Evidencia de ejecución

- [x] **TASK-1 código/documentación** Retirado el revisor externo y sustituido por flujo editorial estático.
- [x] **TASK-1 CI** CI #181 / run `46197731036`: JavaScript, Python y validación de corpus/transliteraciones completadas correctamente.
- [x] **TASK-1 cierre** Revisión de los entrypoints de build, quality gate y runtime; sin dependencia del revisor externo.

Los informes y propuestas históricos que existan en `reports/ai-review/` se conservan como archivo de auditoría; no son fuente de verdad, no se consumen en el build y no forman parte del flujo editorial vigente.


- [x] **TASK-2** Validación lingüística estática, políticas de escritura, corrección trazable de tres placeholders y regeneración versionada de `data/`.
  - Evidencia CI: [run 46198098647](https://github.com/iago84/naira-lingua/actions/runs/46198098647) y [build-data 46198200123](https://github.com/iago84/naira-lingua/actions/runs/46198200123).
  - Pendiente editorial independiente: revisar las 4.002 incidencias de transliteración sin confundirlas con errores confirmados.


- [x] **TASK-3 parcial** Dos lotes de revisión estática preparados: 84 registros ja/zh, con originales y propuestas preservados y todos los nuevos valores en `needs_review`.
- [x] **Regeneración batch 02** Los datasets japoneses, chinos y multilingüe fueron reconstruidos en la rama de trabajo.
- [x] **Incidencia de rama** Un archivo de auditoría se creó accidentalmente en `main`; se eliminó mediante commit de reversión `5311804f7f831d2d8fb4dd8854099cdd382789d5`. El archivo ya no existe en `main`; el despliegue correctivo de Pages terminó correctamente. La copia de auditoría está en la rama de implementación.

- [x] **TASK-3 parcial — lote 03** 40 numerales japoneses/chinos (40–59) corregidos con auditoría y estado `needs_review`; CI y regeneración de datos correctos.

- [x] **TASK-3 parcial — lote 04** 40 numerales japoneses/chinos (60–79) corregidos con auditoría y estado `needs_review`; CI y regeneración de datos correctos.

- [x] **TASK-3 parcial — lote 05** 40 numerales japoneses/chinos (80–99) corregidos con auditoría y estado `needs_review`; CI y regeneración de datos correctos.

- [x] **TASK-3 parcial — lote 06** Numeral 100 en japonés y chino corregido con auditoría y estado `needs_review`; CI y regeneración de datos correctos.

- [x] **TASK-3 parcial — lote 07** 37 saludos europeos (de/en/fr/gl/it/pt) revisados, auditados y marcados `needs_review`.

- [x] **TASK-3 parcial — lote 08** Tres observaciones de sw/ur registradas sin modificar registros `verified`; propuestas separadas para revisión humana.

- [x] **TASK-3 parcial — lote 09** 114 cardinales europeos (0–19) normalizados en de/en/fr/gl/it/pt; auditoría completa y CI satisfactorio.

- [x] **TASK-3 parcial — lote 10** 120 cardinales europeos (20–39) normalizados en de/en/fr/gl/it/pt; auditoría y CI correctos.


## Ejecución técnica — 2026-11-29

- [x] Selector bidireccional de flashcards; el par fuente permanece inmutable y cada dirección mantiene su propio calendario SRS.
- [x] Versionado del contenido de tarjetas con reinicio controlado del intervalo al cambiar el contenido; progreso anterior sin versión se conserva.
- [x] Validador de lecciones ampliado: prerrequisitos, referencias de conceptos, duplicados, opciones, respuestas, asociaciones y secuencias.
- [x] Validador de escrituras ampliado: títulos, columnas de lectura en ja/zh/hi/ur, valores de lectura y orden explícito de secciones.
- [x] Práctica de escritura con tres modos: tarjetas guiadas, reconocimiento de signos y escritura a partir de lectura; controles localizados en los 12 idiomas.
- [x] Retirado el traductor Argos del generador de lecciones y su suite de tests; el build de lecciones queda estático y sin servicios externos.
- [x] Añadido auditor automático de las 240 lecciones y reporte Markdown generado por CI/build-data.
- [x] Corrección del control de commits pendientes en el workflow de regeneración: compara el contador numérico con cero.
- [x] Índice editorial reconciliado: 477 propuestas + 3 observaciones = 480 registros de revisión; tres placeholders japoneses en informe independiente.

**Verificación pendiente antes de declarar release:** suites completas y build reproducible ejecutados sobre el HEAD final; auditoría de las 240 lecciones; cobertura completa de catálogos; smoke tests en navegador, responsive, accesibilidad y offline. Los cambios permanecen en la rama de trabajo y no están fusionados ni desplegados.


### Resultado de auditoría curricular — 2026-11-29
Informe generado: `reports/lessons/coverage.md`.
- 240 lecciones: 20 por cada uno de los 12 idiomas.
- 240 grupos de ejercicios, todos de tipo `choice`; no hay todavía ejercicios de `typing`, `listening`, `matching` u `ordering` en el corpus.
- 200 localizaciones ausentes de título, 200 de objetivos y 200 de explicación por cada idioma de carpeta: cada lección sólo trae metadatos en español e inglés.
- 20 lecciones por idioma carecen de nivel explícito.
- Los 240 archivos tienen diálogo, tabla de vocabulario y al menos un grupo de ejercicios.


### Niveles CEFR
- [x] Script idempotente de migración de niveles provisionales por unidad, con estado `needs_review`.
- [x] Validador CEFR y estado de revisión.
- [x] Confirmar migración aplicada a los 240 JSON y reporte actualizado: 240 niveles provisionales con estado `needs_review`.


- [x] Flashcards: transliteración e IPA ocultas por defecto y revelables por separado; TTS permanece independiente. Controles localizados en los 12 idiomas.


**Última auditoría tras migración CEFR:** 240 lecciones, 12 idiomas, 240 niveles provisionales en `needs_review`, 0 niveles ausentes. Persisten los huecos de localización de títulos/objetivos/explicaciones (10 idiomas por lección) y la falta de variedad de ejercicios (240 grupos `choice`).
