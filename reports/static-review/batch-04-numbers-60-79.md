# Revisión lingüística — lote 04: números del 60 al 79

**Fecha:** 2026-11-28  
**Idiomas:** japonés (`ja`) y chino simplificado (`zh`)  
**Cobertura:** 40 registros (20 por idioma)  
**Estado:** propuestas estáticas en `needs_review`; no certificadas por hablantes nativos.

## Hallazgos

Las entradas automáticas mezclaban números con clasificadores, ordinales, edades, nombres propios y frases ajenas al concepto. En japonés aparecían transliteraciones de números ingleses en katakana o términos como «Nikkei»; en chino se añadían clasificadores y sufijos como 岁.

Se reemplazaron por numerales cardinales puros:

- Japonés: `六十`–`七十九`, con lecturas `rokujuu` y `nanajuu` en los compuestos.
- Chino simplificado: `六十`–`七十九`, con Pinyin tonal y segmentación por sílabas.

## Trazabilidad

Los 40 originales completos y sus propuestas se conservan en [batch-04-numbers-60-79.jsonl](batch-04-numbers-60-79.jsonl). Todas las propuestas quedan en `needs_review`; no se sobrescribió contenido `verified`.

## Validación

CI y compilación del corpus correctos en ambos idiomas. Los datasets por idioma y el paquete multilingüe se regeneraron desde el corpus.
