# U7-L1 — revisión lingüística y de consistencia

## Alcance
Revisión de los doce archivos de «La casa y sus habitaciones». Se inspeccionaron los conceptos, equivalencias en inglés y en cada idioma, tablas, ejercicios, metadata y transliteraciones disponibles.

## Hallazgo principal: «habitación» frente a «dormitorio»

El concepto `c:casa-y-hogar.habitacion-cuarto` estaba traducido en varios idiomas con una expresión que incluía también «dormitorio» (por ejemplo, `room / bedroom`, `Zimmer / Schlafzimmer`, `pièce / chambre`, `部屋 / 寝室`). El concepto siguiente ya enseña específicamente «dormitorio». Esto provocaba solapamiento semántico entre la respuesta correcta de una flashcard y otra opción.

Se ha normalizado el concepto genérico «habitación» en:
- Alemán: `Zimmer`
- Inglés: `room`
- Francés: `pièce`
- Gallego: `cuarto`
- Italiano: `stanza`
- Japonés: `部屋` (`heya`)
- Portugués: `divisão / cômodo` (variantes europea y brasileña)
- Chino: `房间` (`fángjiān`)

Hindi `कमरा`, suajili `chumba` y urdu `کمرہ` ya expresaban el concepto genérico y se conservaron. Se mantuvo la expresión española `habitación / cuarto` como texto de origen. Se sincronizaron diálogo, tabla, respuesta, opciones y transliteraciones cuando correspondía. También se normalizó el campo inglés común a `room` en los doce archivos.

## Otras observaciones

- Japonés: se revisaron las lecturas romanizadas del vocabulario doméstico y se mantuvo la distinción entre `部屋` (habitación) y `寝室` (dormitorio).
- Chino: se mantiene `房间` para habitación y `卧室` para dormitorio.
- Portugués: se conservan variantes regionales explícitas para «habitación» y «baño».
- Hindi y urdu: se detectaron romanizaciones de algunos préstamos como `apartment / flat`, `sink` y `balcony` que están escritas como palabras inglesas, no como transliteración sistemática de la forma en escritura local. Se documenta para una pasada específica de normalización; no se alteran sin fijar antes un estándar uniforme de romanización.
- No se cambia `level_review: needs_review`.

## Validación estructural

En los doce JSON:
- JSON parseable.
- 12 conceptos, 12 entradas de diálogo, 12 filas de vocabulario y 12 ejercicios.
- Cobertura de los doce conceptos.
- Cuatro opciones distintas por ejercicio, con la respuesta correcta incluida.
- Título, explicación y objetivos presentes.
- Transliteraciones de diálogo y ejercicios conservadas para hindi, japonés, urdu y chino.
- Para el concepto de habitación, el inglés común es `room`; las traducciones específicas ya no incluyen «bedroom» junto con el término genérico.

## Limitaciones

La revisión es editorial y estructural, no certificación por hablantes nativos. Se requiere validación nativa de naturalidad, especialmente de las variantes regionales y de las transliteraciones de hindi y urdu.

## Resultado

U7-L1 queda corregida en los idiomas afectados y validada estructuralmente en los doce archivos. No se ha hecho merge ni despliegue.
