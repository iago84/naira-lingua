# Revisión lingüística — lote 05: números del 80 al 99

**Fecha:** 2026-11-28  
**Idiomas:** japonés (`ja`) y chino simplificado (`zh`)  
**Cobertura:** 40 registros (20 por idioma)  
**Estado:** propuestas estáticas en `needs_review`; no certificadas por hablantes nativos.

## Hallazgos

Las entradas automáticas mezclaban numerales con fragmentos de «día», nombres propios, clasificadores, ordinales, guiones y transliteraciones de números ingleses en katakana. Se sustituyeron por los cardinales puros del 80 al 99.

- Japonés: `八十`–`八十九` y `九十`–`九十九`, con lecturas compuestas `hachijuu` y `kyuujuu`.
- Chino simplificado: `八十`–`八十九` y `九十`–`九十九`, con Pinyin tonal.

## Trazabilidad

Los 40 originales completos y sus propuestas están en [batch-05-numbers-80-99.jsonl](batch-05-numbers-80-99.jsonl). Todos permanecen en `needs_review`; no se sobrescribió contenido `verified`.

## Validación

CI y compilación del corpus correctos en ambos idiomas. Los datasets por idioma y el paquete multilingüe se regeneraron desde el corpus.
