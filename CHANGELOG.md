# naira·lingua — Changelog

## v1.0.0 — 2026-12-13

### Añadido
- `ru` (ruso) activado: 13 idiomas activos en la app (de, en, es, fr, gl, hi, it, ja, pt, ru, sw, ur, zh); `bm`, `ha`, `ny`, `wo`, `yo`, `zu` siguen `draft` sin lecciones.
- Ejercicios `listening`, `matching` y `ordering` añadidos a 235 lecciones (238 grupos `listening`, 238 grupos `matching`, 73 grupos `ordering`); `typing` (20 grupos) y `choice` (260 grupos) preexistentes. Las 260 lecciones ya no dependen sólo de `choice`.
- Cadena `dictionary.more` localizada en los 12 idiomas de interfaz.
- Botones de calificación del SRS (`study`) operables por teclado (Enter/Space).
- Herramienta `tools/add_exercise_types.py` para añadir tipos de ejercicio a lecciones con `choice` único.
- Test de regresión para ejercicios `listening` en `tests/test_validate_lessons.py`.
- Test de renderizado de todos los tipos de ejercicio en `js/tests/views-lessons.test.js`.

### Corregido
- `tools.check_all`: salida forzada a UTF-8 en Windows (cp1252) para no fallar al imprimir avisos CJK.
- `js/views/dictionary.js`: aviso cuando los resultados se topan en 100; variables `filtered`/`matched` corregidas.
- `js/views/quiz.js`: la opción elegida incorrecta se resalta (`wrong`) además de la correcta.
- `js/views/study.js`: duplicado eliminado en el manejador de calificación.
- `app.css`: variable `--surface-2` definida en modos claro y oscuro.
- `js/main.js`: vista previa TTS sin `ar` (no es idioma soportado).
- `docs/ROADMAP.md` y `docs/CHECKLIST_RELEASE.md`: retiradas citas desfasadas de "5 fallos JS en CI" y "4 commits divergentes de main" (CI verde, `main == origin/main`).
- `tests/test_language_registry.py`: expectativa de idiomas activos actualizada de 12 a 13 tras activar `ru`.
- `js/tests/langs.test.js`: expectativa de idiomas actualizada de 12 a 13.

### Tests
- JavaScript: 92/92 pasando.
- Python: 156/156 pasando.
- `tools.check_all`: exit 0; registry, validación de corpus, lecciones y alfabetos OK.
- `tools.audit_lessons`: 260 lecciones auditadas, 0 huecos de localización.
- Ejercicios: choice 260, listening 238, matching 238, ordering 73, typing 20.

### Pendiente (requiere intervención humana)
- Revisión lingüística nativa de ja/zh/hi/ur y niveles CEFR (260 lecciones en `needs_review`).
- Pruebas en dispositivos físicos (móvil Android, tablet, lectores de pantalla, PWA instalación).
- Distribución mínima de tipos de ejercicio por unidad (decisión editorial).
- Despliegue en GitHub Pages (autorización explícita requerida).

## v0.1.0 — 2026-12-13

### Añadido
- `ru` (ruso) activado: 13 idiomas activos en la app (de, en, es, fr, gl, hi, it, ja, pt, ru, sw, ur, zh); `bm`, `ha`, `ny`, `wo`, `yo`, `zu` siguen `draft` sin lecciones.
- Ejercicios `listening`, `matching` y `ordering` en el corpus: piloto en `es u1-l1`, `es u2-l1` y `en u2-l1` (junto a `choice` y `typing` ya existentes).
- Cadena `dictionary.more` localizada en los 12 idiomas de interfaz.
- Botones de calificación del SRS (`study`) operables por teclado (Enter/Space).

### Corregido
- `tools.check_all`: salida forzada a UTF-8 en Windows (cp1252) para no fallar al imprimir avisos CJK.
- `js/views/dictionary.js`: aviso cuando los resultados se topan en 100; variables `filtered`/`matched` corregidas.
- `js/views/quiz.js`: la opción elegida incorrecta se resalta (`wrong`) además de la correcta.
- `js/views/study.js`: duplicado eliminado en el manejador de calificación.
- `app.css`: variable `--surface-2` definida en modos claro y oscuro.
- `js/main.js`: vista previa TTS sin `ar` (no es idioma soportado).
- `docs/ROADMAP.md` y `docs/CHECKLIST_RELEASE.md`: retiradas citas desfasadas de "5 fallos JS en CI" y "4 commits divergentes de main" (CI verde, `main == origin/main`).

### Tests
- JavaScript: 92/92 pasando.
- Python: 155/155 pasando.
- `tools.check_all`: registry, validación de corpus, lecciones y alfabetos OK (avisos de calidad preexistentes en ja/sw/zh).
- `tools.audit_lessons`: 260 lecciones auditadas, 0 huecos de localización.
