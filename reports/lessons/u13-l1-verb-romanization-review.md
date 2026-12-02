# U13-L1 — revisión de verbos y transliteraciones

## Alcance
Revisión de los doce archivos de «Los verbos comunes», con especial atención a los pares verbales y a la correspondencia entre escritura y romanización en hindi, urdu, japonés y chino.

## Correcciones realizadas

- **Hindi:** `गिनना / समझाना` tenía la romanización `batānā`, que no correspondía a las dos formas escritas. Se corrigió a `ginnā / samjhānā`.
- **Urdu:** `گننا / سمجھانا` tenía `batānā`, y `بولنا / کہنا` solo romanizaba el segundo verbo. Se corrigieron a `ginnā / samjhānā` y `bolnā / kehnā`.
- **Japonés:** `観る` estaba romanizado como `kanshō suru`, lectura que corresponde a otra expresión; se corrigió a `miru`. También se corrigió `述べる` de `nobiru` a `noberu`.
- **Flashcards:** se regeneraron los campos de transliteración de respuestas y opciones en hindi, japonés, urdu y chino a partir del diálogo corregido.

## Validación

- JSON parseable en los doce idiomas.
- 12 conceptos, 12 entradas de diálogo, 12 filas y 12 ejercicios por idioma.
- Cobertura completa de conceptos.
- Cuatro opciones distintas y respuesta correcta en cada ejercicio.
- Metadata presente en los doce archivos.
- Transliteración presente en diálogo, respuesta y todas las opciones para hi, ja, ur y zh.

## Limitaciones

La revisión corrige correspondencia entre escritura y romanización; no certifica naturalidad ni pronunciación nativa. Se mantiene `level_review: needs_review`. Revisión por hablantes nativos pendiente.

## Resultado

Se corrigen errores demostrables de romanización en hindi, urdu y japonés y se comprueba la cobertura de transliteraciones de los cuatro idiomas con apoyo de romanización. No se hace merge ni despliegue.
