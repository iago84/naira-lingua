# Revisión lingüística — lote 02: números del 12 al 39

**Fecha:** 2026-11-28  
**Idiomas:** japonés (`ja`) y chino simplificado (`zh`)  
**Cobertura:** 56 registros (28 por idioma)  
**Estado:** propuestas estáticas en `needs_review`; no certificadas por hablantes nativos.

## Hallazgos

El lote detectó contaminación semántica grave en las entradas importadas: números convertidos en «día», «año», «agencia», «país», «edad», menciones a coreano o frases ajenas al concepto numérico.

Se sustituyeron por numerales cardinales:

- Japonés: kanji numéricos (`十二`, `二十`, `三十九`) con lecturas romanizadas coherentes.
- Chino simplificado: numerales hanzi (`十二`, `二十`, `三十九`) con Pinyin tonal.
- En japonés se eligieron lecturas habituales de compuestos como `juuyon`, `juunana` y `juukyuu` para reducir ambigüedades didácticas.
- En chino se conservaron tonos y se segmentó Pinyin por sílabas.

## Trazabilidad

Los 56 registros originales completos, propuestas, lecturas y justificaciones están en [batch-02-numbers-12-39.jsonl](batch-02-numbers-12-39.jsonl). Cada propuesta se marcó `needs_review`, con `source=chatgpt_static_draft`; no se modificaron entradas que estuvieran `verified`.

## Validación

- CI de japonés y chino: suites Python/JavaScript y validación del corpus correctas.
- Build: 2.035 conceptos, 12 idiomas, 12 catálogos de escritura y 240 lecciones.
- Los datasets compilados `data/terms.ja.json`, `data/terms.zh.json` y `data/multilingual-content.json` se regeneraron desde el corpus en la rama de trabajo.
