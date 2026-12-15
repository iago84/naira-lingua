# NAIRA-LINGUA — Plan de revisión lingüística del corpus

Fecha de corte: 15 de diciembre de 2026. Snapshot de los 13 paquetes activos compilados.

## Estado del corpus de términos

Hay 24.660 términos en los paquetes activos. Solo 7.289 están marcados como verified. Los otros 17.371 siguen sin validación lingüística completa: 15.434 auto_imported y 1.937 needs_review.

| Idioma | Términos | Verified | Auto-imported | Needs review |
|---|---:|---:|---:|---:|
| Alemán (de) | 2.035 | 0 | 1.961 | 74 |
| Inglés (en) | 2.035 | 0 | 1.965 | 70 |
| Español (es) | 2.035 | 2.035 | 0 | 0 |
| Francés (fr) | 2.035 | 9 | 1.956 | 70 |
| Gallego (gl) | 2.035 | 1 | 1.960 | 74 |
| Hindi (hi) | 2.035 | 2.035 | 0 | 0 |
| Italiano (it) | 2.035 | 9 | 1.959 | 67 |
| Japonés (ja) | 2.035 | 35 | 1.857 | 143 |
| Portugués (pt) | 2.035 | 1 | 1.962 | 72 |
| Ruso (ru) | 240 | 0 | 0 | 240 |
| Suajili (sw) | 2.035 | 1.095 | 0 | 940 |
| Urdu (ur) | 2.035 | 2.034 | 0 | 1 |
| Chino (zh) | 2.035 | 35 | 1.814 | 186 |
| **Total** | **24.660** | **7.289** | **15.434** | **1.937** |

El estado auto_imported significa que el término fue importado/generado automáticamente y no debe presentarse como lingüísticamente verificado. needs_review requiere revisión explícita. Los contadores son estados de revisión, no tasas de error demostradas.

### Procedencia de los 17.371 términos pendientes

| Fuente | Registros |
|---|---:|
| LibreTranslate (auto_imported) | 15.434 |
| Modelo de IA (needs_review) | 1.082 |
| Borradores estáticos de ChatGPT (needs_review) | 600 |
| Edición asistida por IA (needs_review) | 240 |
| LibreTranslate (needs_review) | 15 |
| **Total** | **17.371** |

### Estado de la auditoría de lecturas/transliteraciones

La exportación de CI contiene 4.241 avisos, todos clasificados como unverified-reading-needs-human-review:

| Idioma | Avisos |
|---|---:|
| Japonés (ja) | 2.000 |
| Chino (zh) | 2.000 |
| Ruso (ru) | 240 |
| Urdu (ur) | 1 |
| **Total** | **4.241** |

No se detectaron incidencias estructurales de lectura ausente, lectura idéntica a la escritura ni incompatibilidad de script. Los 4.241 registros requieren confirmación humana por su estado editorial, no porque el auditor haya demostrado que sus lecturas sean incorrectas.

## Prioridad de revisión

1. **Prioridad alta — de, en, fr, gl, it, pt y ru.** Tienen entre cero y nueve términos verificados, o un corpus ruso reducido de 240 entradas sin ninguna verificada. No deben considerarse paquetes lingüísticamente certificados.
2. **Prioridad alta — ja y zh.** Solo 35 términos verificados en cada paquete y una cola considerable de transliteraciones/lecturas pendientes. Revisar por separado la forma escrita, lectura y naturalidad.
3. **Prioridad media — sw.** 1.095 términos verificados y 940 pendientes; completar revisión por lotes temáticos.
4. **Prioridad baja — ur.** 2.034/2.035 verificados; resolver la única entrada pendiente.
5. **Paquetes de referencia — es y hi.** 2.035/2.035 verificados en este snapshot. Mantener control de regresiones.

## Artefactos y lotes de revisión

La CI genera el artefacto unverified-term-review con Markdown, JSON y CSV. El exportador permite filtrar idiomas y paginar lotes pequeños sin alterar el corpus. Ejemplos:

```bash
# Primer lote de 100 términos japoneses y chinos
python -m tools.term_review . --languages ja,zh --limit 100 --offset 0 --format csv --output reports/term-review-ja-zh-001.csv

# Siguiente lote
python -m tools.term_review . --languages ja,zh --limit 100 --offset 100 --format csv --output reports/term-review-ja-zh-002.csv

# Cola completa de un idioma
python -m tools.term_review . --languages de --format csv --output reports/term-review-de.csv
```

Cada fila incluye:
- idioma, concepto y término de destino;
- término español de referencia del mismo concepto;
- estado de revisión, fuente, referencia, escritura y transliteración;
- notas y revisor, cuando existen.

La referencia española ayuda a localizar el concepto, pero no demuestra que la traducción destino sea correcta.

## Reglas de aceptación

- No convertir auto_imported o needs_review en verified por igualdad de cadena, por pasar tests o por una traducción automática.
- No reemplazar variantes naturales sin consultar el contexto y registrar evidencia.
- Revisar cada concepto con contexto de lección, parte de la oración, registro y variantes regionales.
- Para japonés/chino, revisar lectura y transliteración por separado del significado.
- Mantener un historial de revisión por lote, idioma, concepto y persona revisora.
- Si no hay revisor competente, conservar el estado pendiente.

## Relación con los otros hallazgos

- 3.120 combinaciones reales de lección/origen probadas; última ejecución completa: 52.584/52.584 ejercicios conservados.
- 354 ejercicios de escritura: 129 respuestas canónicas, 218 fugas de glosa inglesa detectadas y corregidas en runtime, 7 respuestas inglesas alineadas con el diálogo y preservadas como aceptadas para destino inglés; 0 candidatos semánticos pendientes.
- 4.241 lecturas/transliteraciones requieren revisión humana; la auditoría estricta no detectó errores estructurales bloqueantes en la ejecución consultada.
- Seis paquetes (bm, ha, ny, wo, yo, zu) permanecen en draft y fuera del inventario activo.

La corrección del adaptador de parejas resuelve la dirección de los ejercicios; no sustituye la revisión lingüística del corpus de 24.660 términos.
