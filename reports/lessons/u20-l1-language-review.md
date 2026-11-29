# U20-L1 — revisión lingüística de vocabulario adicional

## Alcance
Revisión editorial de los doce archivos de «Vocabulario adicional y frases útiles». Se inspeccionaron las equivalencias de amor, odio, honestidad, mentira, verdad, justicia, injusticia, valor/coraje, miedo, esperanza, decepción e ira/enfado.

## Resultado lingüístico
- Se revisaron las doce versiones, con atención a los matices de los conceptos abstractos y a las formas de hindi, japonés, suajili, urdu y chino.
- Se conservaron equivalencias válidas que pueden tener matices contextuales, como `uaminifu` para honestidad/confiabilidad en suajili y `真理` para verdad en chino.
- Se sincronizaron los doce conceptos abstractos japoneses y chinos con sus entradas canónicas de `terms.jsonl`, tanto en diálogo como en respuestas de flashcards y transliteraciones.
- Correcciones destacadas: japonés `不正` → `不公正` (`fukousei`), `価値/勇気` (`kachi / yuuki`) y romanizaciones canónicas `kyoufu`, `kibou`, `shitsubou`; chino `真理` → `真相` (`zhēnxiàng`), `不公` → `不公正` (`bù gōng zhèng`) y pinyin sin espacios inconsistentes donde así lo fija el glosario.
- Se actualizaron también las opciones distractoras antiguas y los mapas de transliteración para que no queden formas obsoletas en las flashcards.
- No se detectó una traducción inequívocamente incorrecta que justificase modificar el vocabulario en esta pasada.
- No se introdujeron cambios léxicos especulativos.

## Validación estructural

En los doce archivos:
- JSON parseable.
- 12 conceptos, 12 diálogos, 12 filas y 12 ejercicios.
- Cobertura completa de los conceptos.
- Cuatro opciones distintas y respuesta correcta incluida en cada ejercicio.
- Metadata presente.
- Transliteraciones de diálogo, respuesta y opciones presentes para hindi, japonés, urdu y chino.

## Limitaciones

Revisión editorial y estructural; no equivale a certificación por hablantes nativos. Se mantiene `level_review: needs_review`. Los conceptos abstractos —en particular honestidad, verdad, decepción e injusticia— requieren validación nativa de matices y registro.

## Resultado

U20-L1 supera la revisión focalizada sin cambios léxicos necesarios en esta pasada. El informe registra el alcance, la validación y las limitaciones. No se hace merge ni despliegue.
