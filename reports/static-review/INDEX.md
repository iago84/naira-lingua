# NAIRA LINGUA — Índice de revisión estática

**Rama de trabajo:** `docs/naira-lingua-2-implementation-plan`  
**Última actualización:** 2026-11-28

## Inventario del corpus

| Idioma | auto_imported | needs_review | verified | Total |
|---|---:|---:|---:|---:|
| Alemán (de) | 2.001 | 34 | 0 | 2.035 |
| Inglés (en) | 2.005 | 30 | 0 | 2.035 |
| Español (es) | 0 | 0 | 2.035 | 2.035 |
| Francés (fr) | 1.996 | 30 | 9 | 2.035 |
| Gallego (gl) | 2.000 | 34 | 1 | 2.035 |
| Hindi (hi) | 0 | 0 | 2.035 | 2.035 |
| Italiano (it) | 1.999 | 27 | 9 | 2.035 |
| Japonés (ja) | 1.866 | 134 | 35 | 2.035 |
| Portugués (pt) | 2.002 | 32 | 1 | 2.035 |
| Suajili (sw) | 0 | 940 | 1.095 | 2.035 |
| Urdu (ur) | 0 | 1 | 2.034 | 2.035 |
| Chino simplificado (zh) | 1.820 | 180 | 35 | 2.035 |
| **Total** | **15.689** | **1.442** | **7.289** | **24.420** |

Los estados describen la procedencia/revisión registrada en el corpus; `verified` no equivale por sí solo a certificación por hablante nativo. Español es el ancla editorial. Hindi y urdu tienen origen `legacy_v1` en prácticamente todos sus registros; se revisarán por muestreo antes de afirmar calidad nativa.

**Después de los seis primeros lotes:** 0 placeholders léxicos y 0 lecturas ausentes en ja/zh/hi/ur; 24.420 registros siguen presentes y los IDs de concepto se conservan.

## Lotes

| Lote | Cobertura | Estado | Evidencia |
|---|---|---|---|
| Placeholder japonés | 3 términos | Corregido; `needs_review` | [Informe de correcciones](2026-11-28-ja-placeholder-corrections.jsonl) |
| 01 — Saludos y expresiones | 13 ja + 15 zh | Propuestas incorporadas; `needs_review` | [Auditoría JSONL](batch-01-core-greetings.jsonl) · [Resumen](batch-01-core-greetings.md) |
| 02 — Números 12–39 | 28 ja + 28 zh | Propuestas incorporadas; `needs_review` | [Auditoría JSONL](batch-02-numbers-12-39.jsonl) · [Resumen](batch-02-numbers-12-39.md) |
| 03 — Números 40–59 | 20 ja + 20 zh | Propuestas incorporadas; `needs_review` | [Auditoría JSONL](batch-03-numbers-40-59.jsonl) · [Resumen](batch-03-numbers-40-59.md) |
| 04 — Números 60–79 | 20 ja + 20 zh | Propuestas incorporadas; `needs_review` | [Auditoría JSONL](batch-04-numbers-60-79.jsonl) · [Resumen](batch-04-numbers-60-79.md) |
| 05 — Números 80–99 | 20 ja + 20 zh | Propuestas incorporadas; `needs_review` | [Auditoría JSONL](batch-05-numbers-80-99.jsonl) · [Resumen](batch-05-numbers-80-99.md) |
| 06 — Número 100 | 1 ja + 1 zh | Propuestas incorporadas; `needs_review` | [Auditoría JSONL](batch-06-number-100.jsonl) · [Resumen](batch-06-number-100.md) |
| 07 — Saludos europeos | 37 de/en/fr/gl/it/pt | Propuestas incorporadas; `needs_review` | [Auditoría JSONL](batch-07-european-greetings.jsonl) · [Resumen](batch-07-european-greetings.md) |
| 08 — Saludos heredados | 3 sw/ur | Auditoría de solo lectura; corpus preservado | [Observaciones JSONL](batch-08-legacy-greetings-review.jsonl) · [Resumen](batch-08-legacy-greetings-review.md) |
| 09 — Números europeos 0–19 | 114 de/en/fr/gl/it/pt | Propuestas incorporadas; `needs_review` | [Auditoría JSONL](batch-09-european-numbers-0-19.jsonl) · [Resumen](batch-09-european-numbers-0-19.md) |
| 10 — Números europeos 20–39 | 120 de/en/fr/gl/it/pt | Propuestas incorporadas; `needs_review` | [Auditoría JSONL](batch-10-european-numbers-20-39.jsonl) · [Resumen](batch-10-european-numbers-20-39.md) |

**Cobertura acumulada de lotes 01–03:** 124 propuestas ja/zh; 0 placeholders léxicos y 0 lecturas ausentes en ja/zh/hi/ur.

## Prioridades

1. Japonés y chino: revisar lotes de alta frecuencia; tienen el mayor volumen de entradas importadas automáticamente.
2. Alemán, inglés, francés, gallego, italiano y portugués: auditar calidad semántica y naturalidad, no solo el estado de importación.
3. Suajili: revisar los 940 registros marcados `needs_review` y los avisos de coincidencia con el ancla.
4. Hindi y urdu: comprobar por muestreo la escritura, romanización, registro y procedencia heredada.
5. Mantener el español como ancla, revisando ambigüedades conceptuales antes de propagar cambios.

## Política

- No sobrescribir registros `verified` con propuestas no revisadas.
- Toda propuesta generada por ChatGPT queda en `needs_review`.
- Guardar valor original, propuesta, justificación, concept ID y estado en el JSONL del lote.
- Las traducciones alternativas deben estar justificadas por contexto y modo de respuesta.
- Ejecutar validación, pruebas y regeneración de `data/` después de cada lote.
- No fusionar a `main` ni desplegar sin autorización explícita.
