# Inventario estructural del corpus — 2026-11-28

**Rama:** `docs/naira-lingua-2-implementation-plan`  
**Fuente:** `corpus/languages/<lang>/terms.jsonl` y `corpus/concepts.jsonl`  
**Método:** lectura de los 12 ficheros de términos y comprobaciones deterministas sobre cada registro. No se modificó ningún dato durante este inventario.

## Resumen

| Control | Resultado |
|---|---:|
| Idiomas | 12 |
| Registros por idioma | 2.035 |
| Registros totales | 24.420 |
| Conceptos únicos por idioma | 2.035 |
| Duplicados de concepto/idioma | 0 |
| Términos vacíos | 0 |
| Valores placeholder | 3 |
| Metadatos de escritura incorrectos | 0 |
| Lecturas ausentes en escrituras no latinas | 0 |
| Códigos de idioma incoherentes con su carpeta | 0 |
| Valores de término no textuales | 0 |

## Incidencias confirmadas

Los tres placeholders están en japonés y pertenecen a conceptos interrogativos:

| Concept ID | Valor actual | Estado actual |
|---|---|---|
| `c:saludos-y-expresiones.que` | `??` | `auto_imported` |
| `c:saludos-y-expresiones.como` | `??` | `auto_imported` |
| `c:saludos-y-expresiones.cual` | `?` | `auto_imported` |

Son valores sin contenido léxico, no traducciones japonesas válidas. Se mantienen intactos en este inventario. La corrección se realizará como un lote editorial separado, con valores originales preservados, nuevas lecturas y estado `needs_review`; no se marcarán como `verified` sin comprobación adicional.

## Decisión

- No hay duplicados estructurales ni errores de script/lectura en la matriz actual.
- Los tres placeholders deben corregirse antes de activar el nuevo control bloqueante en la validación integral.
- El inventario estructural no certifica la calidad semántica, naturalidad, registro ni adecuación contextual de las 24.420 traducciones. Esa revisión pertenece al siguiente bloque editorial.

## Seguimiento editorial — 2026-11-28

- Los tres valores placeholder japoneses fueron sustituidos por borradores estáticos: `何 / nani`, `どう / dou` y `どれ / dore`.
- Los tres registros quedaron en `needs_review`; no se marcaron como verificados.
- Los valores originales y las propuestas, con su justificación, se preservan en [`2026-11-28-ja-placeholder-corrections.jsonl`](2026-11-28-ja-placeholder-corrections.jsonl).
- Los validadores ahora exigen metadatos de escritura coherentes para los 12 idiomas y lectura no vacía para ja/zh/hi/ur.
- Urdu valida escritura árabe y dirección RTL; japonés, chino e hindi tienen políticas de escritura explícitas.
- CI posterior a las correcciones: 65 tests Python, 78 tests JavaScript, validación y build correctos. Build: 2.035 conceptos, 12 idiomas, 12 catálogos de escritura y 240 lecciones.
- La auditoría de transliteración mantiene 4.002 incidencias diagnósticas (4.001 pendientes de revisión humana y una coincidencia de origen); no son 4.002 errores confirmados. La calidad léxica mantiene 16 avisos en swahili para revisión posterior.
