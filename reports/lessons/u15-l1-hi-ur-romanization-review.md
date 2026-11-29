# U15-L1 — revisión de transliteraciones hindi y urdu

## Alcance
Revisión focalizada de la lección «Viajes, compras y servicios», centrada en la correspondencia entre escritura y romanización en hindi y urdu. Se inspeccionaron diálogo, tabla y flashcards.

## Problemas detectados y correcciones

- **Hindi — centro comercial:** `शॉपिंग मॉल` solo tenía `môl`; se completó a `śôpiṅg môl`.
- **Hindi — vendedor / tendero:** `विक्रेता / दुकानदार` solo tenía `dukāndār`; se completó a `vikretā / dukāndār`.
- **Hindi — cliente / comprador:** `ग्राहक / खरीदार` solo tenía `grāhak`; se completó a `grāhak / kharīdār`.
- **Hindi — rupia india:** se completó la transliteración de `भारतीय रुपया` a `bhāratīya rupayā`.
- **Urdu — centro comercial:** `شاپنگ سینٹر` estaba romanizado como `môl`, que no corresponde al texto; se corrigió a `shāpiṅg senṭar`.
- **Urdu — vendedor / tendero:** se completó la romanización de ambos términos.
- **Urdu — cliente / comprador:** se sustituyó `grāhak`, forma hindi, por `gāhak / kharīdār`, correspondiente a la escritura urdu.
- **Urdu — dinero:** se normalizó `پیسہ` a `paisā` y `نقد رقم` a `naqd raqam`.
- **Urdu — rupia india:** se completó la transliteración de `بھارتی روپیہ` a `bhāratī rupayā`.

Se sincronizaron las transliteraciones de diálogo, respuestas y opciones en las flashcards. Además, se detectó que las flashcards japonesas y chinas carecían de los campos de romanización de respuesta y opciones; se completaron a partir de las transliteraciones ya existentes en el diálogo. Las formas escritas y las traducciones del vocabulario se mantienen.

## Validación

- JSON parseable en los doce idiomas.
- 12 conceptos, 12 entradas de diálogo, 12 filas y 12 ejercicios por idioma.
- Cobertura completa de conceptos.
- Cuatro opciones distintas y respuesta correcta en cada ejercicio.
- Metadata presente en los doce archivos.
- Transliteración completa en diálogo, respuesta y todas las opciones para hindi, japonés, urdu y chino.

## Limitaciones

La revisión corrige correspondencia entre escritura y romanización, pero no equivale a certificación por hablantes nativos. Se mantiene `level_review: needs_review`; la convención de romanización urdu debe validarse con un revisor nativo.

## Resultado

Se corrigen las inconsistencias de transliteración detectadas en hindi y urdu sin alterar el contenido pedagógico. No se hace merge ni despliegue.
