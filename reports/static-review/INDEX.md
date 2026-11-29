# NAIRA LINGUA — Índice de revisión estática

**Rama de trabajo:** `docs/naira-lingua-2-implementation-plan`  
**Última actualización:** 2026-11-29

## Inventario del corpus

| Idioma | auto_imported | needs_review | verified | Total |
|---|---:|---:|---:|---:|
| Alemán (de) | 1.981 | 54 | 0 | 2.035 |
| Inglés (en) | 1.985 | 50 | 0 | 2.035 |
| Español (es) | 0 | 0 | 2.035 | 2.035 |
| Francés (fr) | 1.976 | 50 | 9 | 2.035 |
| Gallego (gl) | 1.980 | 54 | 1 | 2.035 |
| Hindi (hi) | 0 | 0 | 2.035 | 2.035 |
| Italiano (it) | 1.979 | 47 | 9 | 2.035 |
| Japonés (ja) | 1.857 | 143 | 35 | 2.035 |
| Portugués (pt) | 1.982 | 52 | 1 | 2.035 |
| Suajili (sw) | 0 | 940 | 1.095 | 2.035 |
| Urdu (ur) | 0 | 1 | 2.034 | 2.035 |
| Chino simplificado (zh) | 1.814 | 186 | 35 | 2.035 |
| **Total** | **15.554** | **1.577** | **7.289** | **24.420** |

Los estados describen la procedencia/revisión registrada en el corpus; `verified` no equivale por sí solo a certificación por hablante nativo. Español es el ancla editorial. Hindi y urdu tienen origen `legacy_v1` en prácticamente todos sus registros; se requiere revisión lingüística y cultural por muestreo antes de afirmar calidad nativa.

**Inventario estructural:** 12 idiomas × 2.035 conceptos = 24.420 registros; 0 duplicados de concepto/idioma; 0 términos vacíos; 3 placeholders japoneses corregidos con trazabilidad; 0 lecturas ausentes en ja/zh/hi/ur en el snapshot inventariado. Este control no certifica semántica, naturalidad, registro ni pronunciación.

## Lotes

| Lote | Cobertura | Estado | Evidencia |
|---|---|---|---|
| Placeholder japonés | 3 términos | Corregido; `needs_review` | [Informe de correcciones](2026-11-28-ja-placeholder-corrections.jsonl) |
| 01 — Saludos y expresiones | 13 ja + 15 zh | Propuestas; `needs_review` | [JSONL](batch-01-core-greetings.jsonl) · [Resumen](batch-01-core-greetings.md) |
| 02 — Números 12–39 | 28 ja + 28 zh | Propuestas; `needs_review` | [JSONL](batch-02-numbers-12-39.jsonl) · [Resumen](batch-02-numbers-12-39.md) |
| 03 — Números 40–59 | 20 ja + 20 zh | Propuestas; `needs_review` | [JSONL](batch-03-numbers-40-59.jsonl) · [Resumen](batch-03-numbers-40-59.md) |
| 04 — Números 60–79 | 20 ja + 20 zh | Propuestas; `needs_review` | [JSONL](batch-04-numbers-60-79.jsonl) · [Resumen](batch-04-numbers-60-79.md) |
| 05 — Números 80–99 | 20 ja + 20 zh | Propuestas; `needs_review` | [JSONL](batch-05-numbers-80-99.jsonl) · [Resumen](batch-05-numbers-80-99.md) |
| 06 — Número 100 | 1 ja + 1 zh | Propuestas; `needs_review` | [JSONL](batch-06-number-100.jsonl) · [Resumen](batch-06-number-100.md) |
| 07 — Saludos europeos | 37 de/en/fr/gl/it/pt | Propuestas; `needs_review` | [JSONL](batch-07-european-greetings.jsonl) · [Resumen](batch-07-european-greetings.md) |
| 08 — Saludos heredados | 3 sw/ur | Auditoría de solo lectura; corpus preservado | [JSONL](batch-08-legacy-greetings-review.jsonl) · [Resumen](batch-08-legacy-greetings-review.md) |
| 09 — Números europeos 0–19 | 114 de/en/fr/gl/it/pt | Propuestas; `needs_review` | [JSONL](batch-09-european-numbers-0-19.jsonl) · [Resumen](batch-09-european-numbers-0-19.md) |
| 10 — Números europeos 20–39 | 120 de/en/fr/gl/it/pt | Propuestas; `needs_review` | [JSONL](batch-10-european-numbers-20-39.jsonl) · [Resumen](batch-10-european-numbers-20-39.md) |
| 12 — Sustantivos abstractos ja/zh | 9 ja + 6 zh | Correcciones propuestas; `needs_review` | [Auditoría JSONL](batch-12-ja-zh-abstract-nouns.jsonl) |

### Recuento consolidado

- **492 propuestas estáticas**: lotes 01–07, 09, 10 y 12.
- **3 observaciones de solo lectura**: lote 08; no modifican el corpus ni degradan registros `verified`.
- **495 filas de auditoría/recomendación** en los once lotes.
- **3 placeholders japoneses** corregidos en un registro separado, todos en `needs_review`.
- Las propuestas de ChatGPT no están certificadas por hablantes nativos y no deben promocionarse automáticamente a `verified`.

La suma de los lotes 01–07, 09, 10 y 12 es 492 (28 + 56 + 40 + 40 + 40 + 2 + 37 + 114 + 120 + 15). El lote 08 aporta tres observaciones adicionales, por lo que el total de filas de revisión/recomendación es 495.

## Prioridades editoriales pendientes

1. Revisar la naturalidad y adecuación semántica de los 477 borradores por hablantes competentes/nativos antes de elevar su estado.
2. Japonés y chino: revisar semántica, romanización, tonos, partículas, registro y contextos; las comprobaciones estructurales no bastan.
3. Alemán, inglés, francés, gallego, italiano y portugués: comprobar variantes regionales, tratamiento formal/informal y concordancia.
4. Suajili: revisar los 940 registros marcados `needs_review` y los avisos diagnósticos; no son errores confirmados.
5. Hindi y urdu: comprobar por muestreo escritura, romanización, registro, Nastaliq/RTL y procedencia heredada.
6. Mantener el español como ancla editorial, revisando ambigüedades conceptuales antes de propagar cambios.

## Política

- No sobrescribir registros `verified` con propuestas no revisadas.
- Toda propuesta asistida por IA queda en `needs_review`.
- Guardar original, propuesta, justificación, concept ID y estado en el JSONL del lote.
- Las traducciones alternativas deben justificarse por contexto y modo de respuesta.
- Ejecutar validación, pruebas y regeneración de `data/` después de cada lote.
- No fusionar a `main` ni desplegar sin autorización explícita.


### Actualización de inventario — 2026-11-29
La tanda 12 cambió 9 registros japoneses y 6 chinos de `auto_imported` a `needs_review`, conservando los valores originales y la procedencia en el archivo JSONL de auditoría. El total estructural sigue siendo 24.420. Se actualizaron también las lecciones estáticas de unidad 20 y sus claves de respuesta/transliteraciones; no se regeneraron las 240 lecciones completas para evitar sobrescribir ejercicios manuales.
