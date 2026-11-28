# Revisión lingüística — lote 10: números europeos del 20 al 39

**Fecha:** 2026-11-28  
**Idiomas:** alemán, inglés, francés, gallego, italiano y portugués  
**Cobertura:** 120 registros  
**Estado:** propuestas estáticas en `needs_review`; no certificadas por hablantes nativos.

## Hallazgos

El lote contenía numerosas cifras en lugar de palabras, términos equivocados (por ejemplo, «20» para veintinueve), residuos de puntuación y formas incorrectas. Se normalizaron los cardinales del 20 al 39:

- Alemán: compuestos con `-und-` y `dreißig`.
- Inglés: compuestos con guion (`twenty-one`, `thirty-nine`).
- Francés: `vingt et un`, compuestos con guion y `trente`.
- Gallego: `vinte`, `trinta` y conectores propios.
- Italiano: contracciones correctas (`ventuno`, `ventitré`, `trentuno`).
- Portugués: `vinte`, `trinta` y conectores propios, sin copiar el patrón italiano.

## Trazabilidad

Los 120 originales y propuestas están en [batch-10-european-numbers-20-39.jsonl](batch-10-european-numbers-20-39.jsonl). Todos los cambios quedan en `needs_review`.

## Validación

CI satisfactoria en los seis idiomas. El workflow regeneró los datasets de los 12 idiomas y el paquete multilingüe tras sincronizar la rama y reintentar los commits de datos.
