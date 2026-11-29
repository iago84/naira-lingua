# U11-L1 — revisión de transliteración hindi y urdu

## Alcance
Revisión focalizada de la lección «La ropa y los accesorios», con especial atención a la correspondencia entre escritura nativa y romanización en hindi (`hi`) y urdu (`ur`). Se inspeccionaron diálogo, tabla y flashcards.

## Problemas detectados

En hindi había romanizaciones que no correspondían a la palabra escrita:
- `पतलून` figuraba como `paiṇṭ`, que corresponde a «pants», no a la forma escrita.
- `पोशाक` figuraba como `ḍres`, que no romaniza «पोशाक».

En urdu, varias transliteraciones estaban copiadas de las formas hindi o de la traducción inglesa, no de la palabra urdu:
- `لباس` aparecía como `kapṛe`, forma asociada al hindi «कपड़े».
- `قمیص` aparecía como `śarṭ`, aunque la escritura urdu corresponde a `qamīṣ`.
- `پتلون` aparecía como `paiṇṭ`, en lugar de `patlūn`.
- `لباس / فراک` aparecía como `ḍres`, sin corresponder a las dos formas escritas.

## Correcciones realizadas

Se normalizaron las transliteraciones de los doce términos en ambos idiomas y se propagaron a:
- campo `translit` del diálogo;
- `answerTranslit` de cada ejercicio;
- mapa `optionTranslit` de las cuatro opciones de cada ejercicio.

Se mantuvieron las formas escritas nativas y las traducciones de vocabulario. No se modificó el contenido de los conceptos ni sus identificadores.

Además, se detectó que las flashcards japonesas y chinas no tenían mapas `answerTranslit` y `optionTranslit`. Se generaron a partir de las transliteraciones ya presentes en el diálogo, completando la pronunciación de la respuesta correcta y de las cuatro opciones en ambos idiomas.

## Validación

- Los dos JSON parsean correctamente.
- 12 conceptos, 12 entradas de diálogo, 12 filas y 12 ejercicios por idioma.
- Cobertura completa de conceptos.
- Cuatro opciones distintas y respuesta correcta en cada ejercicio.
- Las transliteraciones de diálogo, respuesta y todas las opciones están presentes y corresponden a la forma escrita asociada en los mapas de datos.

## Limitaciones

La romanización se ha normalizado editorialmente para que corresponda a la escritura, pero debe validarse con hablantes nativos, especialmente la preferencia entre convenciones académicas y romanización cotidiana en urdu. No se certifica pronunciación nativa ni se cambia `level_review: needs_review`.

## Resultado

Se corrigen las inconsistencias de transliteración hindi/urdu en U11-L1 sin alterar las formas escritas ni el diseño pedagógico. No se hace merge ni despliegue.
