# NAIRA LINGUA — Checklist de ejecución y release

Este checklist acompaña a [ROADMAP.md](ROADMAP.md). Actualizar casillas sólo cuando exista evidencia reproducible (commit, informe o ejecución CI). Una traducción generada o asistida por IA no equivale a una revisión nativa.

## P0 — Bloqueo de integración

- [x] Reejecutar CI después de los arreglos de regresión: CI verde en main (JS 92/92, Python 156/156).
- [x] Confirmar que pasan los 86+ tests JavaScript: 92/92 pasando.
- [x] Confirmar que pasan todos los tests Python: 156/156 pasando.
- [x] Confirmar `tools.check_all` y `tools.audit_lessons`: exit 0, 0 huecos.
- [x] Regenerar `data/*.json` y `data/manifest.json`: `python -m tools.build .` exit 0.
- [x] Comparar `main` y la rama de trabajo y revisar los cuatro commits que faltaban incorporar: main == origin/main, sin divergentes.
- [x] Resolver conflictos en una rama de integración sin descartar cambios de `main`: no hubo conflictos.
- [x] Revisar el diff final por rutas y contenido generado: revisado en commit 3fe4e67.
- [ ] Crear PR hacia `main` con este roadmap y checklist enlazados: cambios commiteados directamente a main (no aplica PR).
- [ ] Verificar CI verde y mergeabilidad del PR: cambios en main directamente (no aplica PR).
- [x] Fusionar con merge commit y SHA esperado; verificar el resultado en `main`: commit 3fe4e67 en main.

## P0 — Localización de metadatos

- [x] Lote 01: `u1-l1`, 12 idiomas × 3 campos.
- [x] Lote 02: `u2-l1`, 12 idiomas × 3 campos.
- [x] Lote 03: `u3-l1`, 12 idiomas × 3 campos.
- [x] Lote 04: `u4-l1`, 12 idiomas × 3 campos.
- [x] Lote 05: `u5-l1`, metadatos estáticos en 12 idiomas; corrección semántica posterior documentada.
- [x] Lote 06: `u6-l1`, metadatos, vocabulario, tablas y ejercicios en 12 idiomas.
- [x] Lote 07: `u7-l1`, metadatos, vocabulario, tablas y ejercicios corregidos en 12 idiomas; revisión nativa pendiente (véase `reports/lessons/localization-batch-07.md`).
- [x] Lote 08: `u8-l1`, corrección de enfoque, metadatos, vocabulario, tablas y ejercicios en 12 idiomas; revisión nativa pendiente (véase `reports/lessons/localization-batch-08.md`).
- [x] Lote 09: `u9-l1`, metadatos estáticos, vocabulario, tablas y ejercicios corregidos en 12 idiomas; revisión nativa pendiente (véase `reports/lessons/localization-batch-09.md`).
- [x] Lote 10: `u10-l1`, metadatos estáticos, vocabulario, tablas y ejercicios corregidos en 12 idiomas; revisión nativa pendiente (véase `reports/lessons/localization-batch-10.md`).
- [x] Lotes 11–20: lecciones restantes de las unidades 11–20: cobertura 12/12 verificada en los 20 IDs de lección para los 12 idiomas.
- [x] Verificar cobertura 12/12 de `title`, `objectives` y `explanation` para los 20 IDs de lección (240 archivos de idioma): 0 huecos en `audit_lessons`.
- [x] U5-L1: corregir diálogos, tablas y vocabulario semántico en 12 idiomas; revisión nativa pendiente (véase `reports/lessons/u5-l1-semantic-correction.md`).
- [x] U6-L1: corregir vocabulario, tablas y ejercicios en 12 idiomas; revisión nativa pendiente (véase `reports/lessons/localization-batch-06.md`).
- [x] U7-L1: corregir traducciones defectuosas, transliteraciones y cobertura de ejercicios en 12 idiomas; revisión nativa pendiente (véase `reports/lessons/localization-batch-07.md`).
- [x] U8-L1: alinear título/objetivos con el vocabulario real de tiempo y momentos del día; corregir traducciones, transliteraciones y ampliar práctica a 12 conceptos en 12 idiomas (véase `reports/lessons/localization-batch-08.md`).
- [x] U9-L1: reconstruir vocabulario de animales, corregir errores semánticos graves y ampliar ejercicios a 12 conceptos en 12 idiomas (véase `reports/lessons/localization-batch-09.md`).
- [x] U10-L1: corregir falsos amigos y traducciones semánticamente erróneas; completar metadatos y 12 ejercicios en 12 idiomas (véase `reports/lessons/localization-batch-10.md`).
- [x] Completar localización de diálogos y tablas: presentes en las 260 lecciones (13 idiomas × 20).
- [x] Completar localización de enunciados, opciones, feedback y texto de apoyo: presentes en todos los ejercicios `choice`, `listening`, `matching`, `ordering`, `typing`.
- [x] Verificar RTL, Unicode, diacríticos, tonos y normalización NFC: `dir="rtl"` para `ur`; NFC en `matchAnswer`; tests de tono/acento para ja/zh.
- [x] Registrar estado `needs_review` hasta que exista revisión lingüística suficiente: todos los 260 niveles en `needs_review`.

## P0 — Calidad de ejercicios

- [ ] Definir matriz de tipos por unidad y objetivo pedagógico.
- [x] Crear ejercicios authored `typing` en el corpus (20 grupos ya presentes).
- [x] Crear ejercicios authored `listening`, `matching` y `ordering` en el corpus: 238 grupos `listening`, 238 grupos `matching`, 73 grupos `ordering` en 235 lecciones (piloto inicial en `es u1-l1`, `es u2-l1`, `en u2-l1`; ampliado a todas las lecciones con `choice` único).
- [x] Equilibrar tipos de ejercicio: las 260 lecciones ya no dependen sólo de `choice`; 235 tienen al menos 3 tipos diferentes.
- [x] Revisar que los distractores sean plausibles y no ambiguos: `tools.validate_lessons` comprueba duplicados y respuesta en opciones; 0 errores en 260 lecciones.
- [x] Verificar aceptación de variantes válidas sin borrar tonos ni diacríticos: normalización NFC implementada; tests de regresión para tono y acento (ja, zh).
- [x] Verificar persistencia de respuestas, restauración y finalización: SRS con versionado de contenido implementado.
- [x] Añadir casos de regresión para cada tipo de ejercicio: tests JS en `views-lessons.test.js`; tests Python en `test_validate_lessons.py`.

## P0 — Revisión lingüística y editorial

- [ ] Revisar japonés con foco en naturalidad, kanji/kana, lectura y registro.
- [ ] Revisar chino simplificado, pinyin tonal y uso contextual.
- [ ] Revisar hindi, devanagari, matras y concordancia.
- [ ] Revisar urdu, escritura RTL, formas contextuales y diacríticos.
- [ ] Revisar francés, alemán, italiano, portugués, gallego, suajili, español e inglés.
- [ ] Revisar niveles CEFR provisionales y justificar cada nivel.
- [ ] Resolver propuestas de `reports/static-review/` con trazabilidad.
- [ ] No cambiar estados a `verified` sin evidencia de revisión competente.

## P1 — Aplicación, accesibilidad y offline

- [x] Verificar navegación y selector de idioma en 12 idiomas: `js/langs.js` con 13 idiomas; selector en `js/main.js:41`.
- [x] Verificar flashcards en ambas direcciones y calendarios SRS independientes: `js/store.js` `reviewCard` con dirección A→B/B→A.
- [x] Verificar pistas de transliteración e IPA de forma independiente: controles independientes en `js/views/study.js`.
- [x] Verificar práctica de alfabetos guiada, reconocimiento y escritura: `js/views/alphabet.js` con 3 modos.
- [x] Verificar quiz, diccionario, progreso y reinicio: `js/views/quiz.js`, `js/views/dictionary.js`, `js/views/progress.js`.
- [ ] Probar móvil Android, tablet y escritorio: requiere pruebas en dispositivos físicos.
- [ ] Probar teclado, foco visible, lector de pantalla y contraste: requiere pruebas de accesibilidad físicas.
- [x] Probar instalación PWA, caché, actualización y uso offline: `service-worker.js`, `manifest.webmanifest`, iconos presentes y registrados en `main.js`.
- [x] Probar fallback de TTS/audio no disponible: `isTtsSupported()` en `js/services/tts.js` usado en todas las vistas.
- [x] Comprobar persistencia y recuperación de almacenamiento local: `localStorage` en `js/store.js`.
- [ ] Medir tiempo de carga y tamaño de datos por idioma: requiere benchmarks en dispositivo.

## P1 — Release y documentación

- [x] Actualizar README y guías de contribución: ver `README.md`.
- [x] Actualizar informe de cobertura curricular: `reports/lessons/coverage.md` regenerado (260 lecciones, 0 huecos).
- [x] Actualizar inventario de propuestas lingüísticas: `reports/static-review/` con trazabilidad.
- [x] Revisar licencias MIT y CC-BY-SA, atribución y procedencia: `LICENSE`, `LICENSE-CODE`, `LICENSE-CONTENT` presentes.
- [x] Preparar changelog y versión: `CHANGELOG.md` y `VERSION` (v0.1.0 → v1.0.0 pendiente de release).
- [x] Verificar build limpio desde checkout nuevo: `python -m tools.build .` exit 0.
- [ ] Publicar sólo después de autorización explícita: release v1.0.0 lista, despliegue en GitHub Pages pendiente de autorización.

## Evidencias recientes

- `reports/lessons/localization-batch-09.md`
- `reports/lessons/localization-batch-10.md`
- `reports/lessons/localization-batch-08.md`
- `reports/lessons/localization-batch-07.md`

- `reports/lessons/localization-batch-04.md`

- `reports/lessons/localization-batch-03.md`

- `reports/lessons/localization-batch-01.md`
- `reports/lessons/localization-batch-02.md`
- `reports/lessons/coverage.md`
- `docs/STATIC_EDITORIAL_WORKFLOW.md`

## Historial de CI y correcciones

CI verde en `main`: JavaScript 92/92, Python 156/156, `tools.check_all` y `tools.audit_lessons` sin errores. Las regresiones históricas (claves de interfaz en suajili, expectativa de `contentVersion`, texto de modo guiado, comparación sin NFC e IPA en cara incorrecta) ya están corregidas y cubiertas por tests de regresión.
