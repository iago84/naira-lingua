# NAIRA LINGUA — Checklist de ejecución y release

Este checklist acompaña a [ROADMAP.md](ROADMAP.md). Actualizar casillas sólo cuando exista evidencia reproducible (commit, informe o ejecución CI). Una traducción generada o asistida por IA no equivale a una revisión nativa.

## P0 — Bloqueo de integración

- [ ] Reejecutar CI después de los arreglos de regresión.
- [ ] Confirmar que pasan los 86+ tests JavaScript.
- [ ] Confirmar que pasan todos los tests Python.
- [ ] Confirmar `tools.check_all` y `tools.audit_lessons`.
- [ ] Regenerar `data/*.json` y `data/manifest.json`.
- [ ] Comparar `main` y la rama de trabajo y revisar los cuatro commits que faltaban incorporar.
- [ ] Resolver conflictos en una rama de integración sin descartar cambios de `main`.
- [ ] Revisar el diff final por rutas y contenido generado.
- [ ] Crear PR hacia `main` con este roadmap y checklist enlazados.
- [ ] Verificar CI verde y mergeabilidad del PR.
- [ ] Fusionar con merge commit y SHA esperado; verificar el resultado en `main`.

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
- [ ] Lotes 11–20: lecciones restantes de las unidades 11–20.
- [ ] Verificar cobertura 12/12 de `title`, `objectives` y `explanation` para los 20 IDs de lección (240 archivos de idioma).
- [x] U5-L1: corregir diálogos, tablas y vocabulario semántico en 12 idiomas; revisión nativa pendiente (véase `reports/lessons/u5-l1-semantic-correction.md`).
- [x] U6-L1: corregir vocabulario, tablas y ejercicios en 12 idiomas; revisión nativa pendiente (véase `reports/lessons/localization-batch-06.md`).
- [x] U7-L1: corregir traducciones defectuosas, transliteraciones y cobertura de ejercicios en 12 idiomas; revisión nativa pendiente (véase `reports/lessons/localization-batch-07.md`).
- [x] U8-L1: alinear título/objetivos con el vocabulario real de tiempo y momentos del día; corregir traducciones, transliteraciones y ampliar práctica a 12 conceptos en 12 idiomas (véase `reports/lessons/localization-batch-08.md`).
- [x] U9-L1: reconstruir vocabulario de animales, corregir errores semánticos graves y ampliar ejercicios a 12 conceptos en 12 idiomas; revisión nativa pendiente (véase `reports/lessons/localization-batch-09.md`).
- [x] U10-L1: corregir falsos amigos y traducciones semánticamente erróneas; completar metadatos y 12 ejercicios en 12 idiomas (véase `reports/lessons/localization-batch-10.md`).
- [ ] Completar localización de diálogos y tablas.
- [ ] Completar localización de enunciados, opciones, feedback y texto de apoyo.
- [ ] Verificar RTL, Unicode, diacríticos, tonos y normalización NFC.
- [ ] Registrar estado `needs_review` hasta que exista revisión lingüística suficiente.

## P0 — Calidad de ejercicios

- [ ] Definir matriz de tipos por unidad y objetivo pedagógico.
- [ ] Crear ejercicios authored `typing` en el corpus.
- [ ] Crear ejercicios authored `listening` en el corpus.
- [ ] Crear ejercicios authored `matching` en el corpus.
- [ ] Crear ejercicios authored `ordering` en el corpus.
- [ ] Equilibrar tipos de ejercicio; evitar que las 240 lecciones dependan sólo de `choice`.
- [ ] Revisar que los distractores sean plausibles y no ambiguos.
- [ ] Verificar aceptación de variantes válidas sin borrar tonos ni diacríticos.
- [ ] Verificar persistencia de respuestas, restauración y finalización.
- [ ] Añadir casos de regresión para cada tipo de ejercicio.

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

- [ ] Verificar navegación y selector de idioma en 12 idiomas.
- [ ] Verificar flashcards en ambas direcciones y calendarios SRS independientes.
- [ ] Verificar pistas de transliteración e IPA de forma independiente.
- [ ] Verificar práctica de alfabetos guiada, reconocimiento y escritura.
- [ ] Verificar quiz, diccionario, progreso y reinicio.
- [ ] Probar móvil Android, tablet y escritorio.
- [ ] Probar teclado, foco visible, lector de pantalla y contraste.
- [ ] Probar instalación PWA, caché, actualización y uso offline.
- [ ] Probar fallback de TTS/audio no disponible.
- [ ] Comprobar persistencia y recuperación de almacenamiento local.
- [ ] Medir tiempo de carga y tamaño de datos por idioma.

## P1 — Release y documentación

- [ ] Actualizar README y guías de contribución.
- [ ] Actualizar informe de cobertura curricular.
- [ ] Actualizar inventario de propuestas lingüísticas.
- [ ] Revisar licencias MIT y CC-BY-SA, atribución y procedencia.
- [ ] Preparar changelog y versión.
- [ ] Verificar build limpio desde checkout nuevo.
- [ ] Publicar sólo después de autorización explícita.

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

El último CI observado antes de este checklist falló en cinco pruebas JavaScript: claves de interfaz incompletas en suajili, expectativa obsoleta de `contentVersion`, texto de modo guiado desactualizado, comparación de respuestas sin NFC en opción múltiple y expectativa de IPA en la cara incorrecta de la flashcard. Las correcciones están en la rama; no marcar este bloqueo como resuelto hasta que una nueva ejecución CI quede verde.
