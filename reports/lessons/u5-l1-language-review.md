# U5-L1 — revisión lingüística y de consistencia

## Alcance
Revisión editorial de `corpus/languages/{de,en,es,fr,gl,hi,it,ja,pt,sw,ur,zh}/lessons/u5-l1.json` para la lección «El cuerpo humano». Se inspeccionaron conceptos, diálogo, tabla de vocabulario, ejercicios, metadata y transliteraciones disponibles. Se dio prioridad a hindi, japonés, suajili, urdu y chino.

## Cambios realizados

1. **Chino — pinyin de 额头**
   - Se corrigió `étóu` a `é'tóu` en los seis usos encontrados: diálogo, transliteración de respuesta y transliteraciones de opciones.
   - La separación con apóstrofo evita que las sílabas se lean como una sola unidad pinyin.

2. **Inglés — tabla de vocabulario**
   - Se eliminó la tercera columna duplicada `en`.
   - La tabla conserva las dos columnas útiles: español e inglés.

3. **Español — tabla de vocabulario**
   - Se eliminó la tercera columna duplicada `es`.
   - La tabla conserva las dos columnas útiles: español e inglés.

## Revisión lingüística realizada

- **Hindi:** se comprobaron las formas de los doce términos y la coherencia de las transliteraciones con las respuestas y opciones. Se mantiene la distinción entre `पलक` (párpado) y `बरौनियाँ` (pestañas) dentro del concepto combinado.
- **Japonés:** se revisaron las formas de uso común y las lecturas romanizadas, incluidas `額 / hitai`, `両目 / ryōme` y `まぶた / まつげ`.
- **Suajili:** se revisó la correspondencia de los doce términos y su consistencia entre diálogo, tabla y ejercicios. No se introdujeron cambios léxicos sin evidencia suficiente.
- **Urdu:** se revisaron las formas en escritura urdu y sus romanizaciones; se mantienen las distinciones de párpado y pestañas.
- **Chino:** se revisaron los doce términos y las transliteraciones pinyin; además de la corrección señalada, se comprobó la consistencia entre diálogo, tabla y ejercicios.
- **Alemán, inglés, español, francés, gallego, italiano y portugués:** se revisaron las equivalencias de los doce términos. No se detectó una corrección léxica inequívoca que justificase modificar esas traducciones en este lote.

## Validación estructural

Comprobación de los doce JSON recuperados desde esta rama:

- 12/12 JSON parsean correctamente.
- 12/12 contienen 12 conceptos, 12 entradas de diálogo, 12 filas de vocabulario y 12 ejercicios.
- 12/12 ejercicios cubren los doce conceptos.
- 12/12 ejercicios tienen cuatro opciones distintas e incluyen la respuesta correcta.
- 12/12 contienen título, explicación y objetivos para el idioma correspondiente.
- Hindi, japonés, urdu y chino conservan transliteración en diálogo y en respuestas/opciones de ejercicios.
- Las tablas inglesa y española quedan con dos columnas no duplicadas; las otras diez conservan sus tres columnas.

## Limitaciones y asuntos pendientes

- Esta revisión es editorial y estructural; no equivale a certificación por hablantes nativos ni a una revisión lingüística profesional.
- Debe realizarse una validación nativa, especialmente de naturalidad y registro en hindi, japonés, suajili, urdu y chino.
- El concepto pedagógico combinado «párpado / pestaña» agrupa dos partes anatómicas distintas. Se conserva para no alterar el identificador de concepto ni romper la correspondencia con el currículo; convendría separarlo en dos conceptos en una futura revisión curricular global.
- No se cambia `level_review: needs_review`.

## Resultado

U5-L1 queda corregida en los tres archivos afectados y validada estructuralmente en los doce idiomas. No se ha hecho merge ni despliegue. La revisión de naturalidad por hablantes nativos sigue pendiente.
