# Revisión lingüística — lote 01: saludos y expresiones básicas

**Fecha:** 2026-11-28  
**Idiomas:** japonés (`ja`) y chino simplificado (`zh`)  
**Cobertura:** 28 registros (13 ja, 15 zh)  
**Estado de salida:** todas las propuestas quedan en `needs_review`; ninguna se declara validada por hablante nativo.

## Criterio

Se priorizaron errores semánticos evidentes, traducciones literales no idiomáticas, confusión de registro y romanizaciones inconsistentes. No se modificaron registros que ya estaban en `verified`. Cada valor anterior completo y cada propuesta se conserva en [batch-01-core-greetings.jsonl](batch-01-core-greetings.jsonl).

## Hallazgos principales

### Japonés

- Se corrigió una traducción de «bienvenido/a» que significaba «recomendación».
- Se corrigieron ambas preguntas «¿cómo está usted?» y «¿cómo estás?», que estaban traducidas como «¿qué es usted?».
- Se corrigieron los falsos equivalentes de «por supuesto», «correcto» e «incorrecto».
- Se diferenciaron la disculpa «lo siento» y el agradecimiento enfático.
- «Muy buenos días» no tiene un intensificador rutinario equivalente: la propuesta reutiliza el saludo natural de la mañana y permanece pendiente.
- Las formas corteses de sí/no son dependientes del contexto; se proponen fórmulas conversacionales, no equivalentes universales.

### Chino simplificado

- Se corrigieron «¿cómo está usted?» (您好吗) y «¿cómo estás?» (你好吗), distinguiendo el pronombre honorífico.
- Se corrigieron «lo siento», «estoy bien», «bienvenido/a», «¿qué?», «¿cómo?» y «¿dónde?».
- Se eliminaron la duplicación en «¿dónde?» y la forma incorrecta de «seguro» como «seguro/seguro de vida».
- Se normalizó el Pinyin por palabras, conservando tonos: `shénme`, `zěnme`, `nǎlǐ`, `wǒ hěn hǎo`, etc.

## Salvaguardas

- Ningún registro `verified` fue sobrescrito.
- Todos los registros modificados se etiquetaron `needs_review`.
- `source` quedó como `chatgpt_static_draft` y `source_ref` apunta al lote de auditoría.
- Los originales se pueden recuperar desde el JSONL de auditoría.
- Los cambios no certifican pronunciación nativa ni adecuación dialectal.

## Siguiente lote

Continuar con números, fechas y vocabulario cotidiano de alta frecuencia. Después, revisar por separado el resto del corpus japonés y chino, y realizar muestreo lingüístico de los otros diez idiomas.
