# naira·lingua — Changelog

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

### Pendiente (Fases 3-5)
- Revisión lingüística nativa de ja/zh/hi/ur y niveles CEFR (260 lecciones en `needs_review`).
- QA: responsive, accesibilidad, RTL, TTS fallback, offline PWA, rendimiento.
- Equilibrar tipos de ejercicio en las 240 lecciones (solo piloto en 3 lecciones).
- Release autorizado y despliegue en GitHub Pages.
