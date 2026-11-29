# Revisión lingüística — lote 03: números del 40 al 59

**Fecha:** 2026-11-28  
**Idiomas:** japonés (`ja`) y chino simplificado (`zh`)  
**Cobertura:** 40 registros (20 por idioma)  
**Estado:** propuestas estáticas en `needs_review`; no certificadas por hablantes nativos.

## Hallazgos

Las importaciones automáticas contenían traducciones ajenas a numerales: transliteraciones fonéticas de números ingleses en katakana, palabras japonesas no relacionadas, números acompañados de clasificadores, edades y fragmentos de frases chinas.

Se reemplazaron por:

- Japonés: kanji cardinales del 40 al 59 y lecturas compuestas con `yonjuu` y `gojuu`.
- Chino simplificado: numerales cardinales en hanzi y Pinyin tonal, sin sufijos de edad ni clasificadores añadidos.

## Trazabilidad y validación

Los originales completos y las propuestas están en [batch-03-numbers-40-59.jsonl](batch-03-numbers-40-59.jsonl). Los 40 registros quedaron en `needs_review`; no se sobrescribió contenido `verified`.

CI y el workflow de compilación finalizaron correctamente para ambos idiomas. Los datasets de cada idioma y el paquete multilingüe se regeneraron desde el corpus en la rama de trabajo.
