# Revisión lingüística — lote 09: números europeos del 0 al 19

**Fecha:** 2026-11-28  
**Idiomas:** alemán, inglés, francés, gallego, italiano y portugués  
**Cobertura:** 114 registros  
**Estado:** propuestas estáticas en `needs_review`; no certificadas por hablantes nativos.

## Hallazgos

- Se sustituyeron cifras aisladas por palabras cardinales para que el usuario aprenda la forma escrita de cada número.
- Se corrigieron errores como el gallego `noventa` para «diecinueve», el italiano `Diciannove` mal escrito y la puntuación residual en varios términos.
- Se normalizaron las formas cardinales alemanas, inglesas y francesas.
- Gallego distingue `un/unha` y `dous/dúas`; portugués distingue `um/uma`, `dois/duas` y documenta variantes europeas/brasileñas (`catorze/quatorze`, `dezasseis/dezesseis`, `dezassete/dezessete`, `dezanove/dezenove`).
- Los registros previamente `verified` en francés e italiano (uno, dos y tres) se preservaron sin modificación.

## Trazabilidad

Los 114 originales y propuestas están en [batch-09-european-numbers-0-19.jsonl](batch-09-european-numbers-0-19.jsonl). Los cambios quedan en `needs_review`; no se ha certificado revisión nativa.

## Validación

CI completada correctamente: pruebas JavaScript, pruebas Python, validación del corpus y auditoría de transliteraciones. El workflow de compilación reconstruyó los datasets de los 12 idiomas y el paquete multilingüe.
