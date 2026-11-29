# U6-L1 — revisión lingüística y de consistencia

## Alcance
Revisión editorial de los doce archivos `corpus/languages/{de,en,es,fr,gl,hi,it,ja,pt,sw,ur,zh}/lessons/u6-l1.json`, correspondientes a «Comida y bebida». Se inspeccionaron conceptos, diálogo, vocabulario, ejercicios, metadata y transliteraciones disponibles, con atención especial a hindi, japonés, suajili, urdu y chino.

## Cambios realizados

1. **Chino — término para bebidas alcohólicas**
   - Se cambió `酒精` por `酒` en el concepto «alcohol / vino».
   - `酒精` designa principalmente alcohol como sustancia química; en una unidad de comida y bebida, `酒` es la forma adecuada para bebida alcohólica.
   - Se sincronizó la romanización pinyin de `jiǔjīng` a `jiǔ` en diálogo y ejercicios.

2. **Inglés — tabla de vocabulario**
   - Se eliminó la tercera columna duplicada `en`; se mantienen español e inglés.

3. **Español — tabla de vocabulario**
   - Se eliminó la tercera columna duplicada `es`; se mantienen español e inglés.

## Observaciones de la revisión

- **Hindi:** las traducciones de comidas y bebidas son coherentes en diálogo, tabla y ejercicios; se revisaron las romanizaciones existentes.
- **Japonés:** las formas `朝食`, `昼食` y `夕食` son correctas, aunque tienen un registro más formal/escrito que las expresiones conversacionales `朝ご飯`, `昼ご飯` y `晩ご飯`. Se deja como recomendación editorial, no como error objetivo.
- **Suajili:** se revisaron las doce equivalencias y su consistencia entre diálogo, tabla y ejercicios; no se introdujeron cambios léxicos especulativos.
- **Urdu:** se revisaron escritura y romanización. `الکحل` puede interpretarse como alcohol en sentido químico, mientras que `شراب` es la bebida alcohólica/vino. Se deja documentada la necesidad de confirmar con un hablante nativo la mejor formulación para el concepto pedagógico combinado.
- **Chino:** además del cambio de `酒精` a `酒`, se revisaron las demás equivalencias y el pinyin.
- **Alemán, inglés, español, francés, gallego, italiano y portugués:** las equivalencias de alimentos, bebidas y comidas se mantienen. Variantes como `pequeno-almoço` (portugués europeo) y `almorzo/xantar` (gallego) son apropiadas para sus variedades.

## Validación estructural

Se validaron los doce archivos recuperados desde esta rama:
- JSON parseable en los doce idiomas.
- 12 conceptos, 12 entradas de diálogo, 12 filas de vocabulario y 12 ejercicios por idioma.
- Cobertura de los doce conceptos en los ejercicios.
- Cuatro opciones distintas por ejercicio, con la respuesta correcta incluida.
- Metadata de título, explicación y objetivos presente para cada idioma.
- Transliteraciones de diálogo y ejercicios conservadas para hindi, japonés, urdu y chino.
- Tablas inglesa y española sin columnas duplicadas.

## Limitaciones y asuntos pendientes

- Revisión editorial y estructural; no equivale a certificación por hablantes nativos.
- Revisión nativa pendiente, especialmente de registro conversacional japonés y formulación urdu del concepto «alcohol / vino».
- No se cambia `level_review: needs_review`.

## Resultado

U6-L1 queda corregida en chino, inglés y español, con los doce archivos revisados estructuralmente. No se ha hecho merge ni despliegue.
