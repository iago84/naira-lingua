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
