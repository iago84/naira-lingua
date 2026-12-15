# NAIRA LINGUA — Plan maestro de cierre de coherencia entre idiomas

**Fecha:** 2026-12-15  
**PR de trabajo:** #83 — `audit/lesson-pair-coherence`  
**Política:** no alterar traducciones dudosas ni activar paquetes incompletos.

## Alcance auditado

- 13 idiomas activos: `de, en, es, fr, gl, hi, it, ja, pt, ru, sw, ur, zh`.
- 156 pares dirigidos de origen → destino.
- 260 lecciones compiladas.
- 3.120 combinaciones de lección y lengua de origen.
- 354 ejercicios de escritura estáticos.
- 516 ejercicios de escucha.
- 226 ejercicios de ordenación.
- 6 paquetes adicionales en estado `draft`: `bm, ha, ny, wo, yo, zu`.

## Estado de trabajo

| Área | Estado | Resultado / condición de cierre |
|---|---|---|
| Adaptación runtime por par | Implementado; CI final pendiente | Prompts, respuestas, opciones, escucha y asociaciones se reconstruyen con los términos del par seleccionado. |
| Matriz sintética de 156 pares | Implementada | Contrato de dirección fuente → destino cubierto por tests. |
| Integración con corpus real | Implementada y cubierta | Recorre 3.120 combinaciones (260 lecciones × 12 idiomas de origen alternativos); última ejecución válida: 52.584/52.584 ítems conservados, cero pérdidas por tipo. El test ahora falla si se descarta cualquier ejercicio. |
| Variantes de escritura verificadas | Implementado | Se aceptan variantes del mismo concepto solo si su estado es `verified`. |
| Cola de revisión semántica | Implementada y clasificada | 354 ítems: 129 coinciden con el término canónico; 218 son respuestas estáticas que coinciden con la glosa inglesa en un destino no inglés; 7 respuestas inglesas coinciden exactamente con el texto inglés del diálogo de su lección (alineación editorial, no certificación léxica); 0 discrepancias de respuesta semántica permanecen en la cola. El término alemán para cero está presente como `null` y sigue en `needs_review`. No modifica datos. |
| Localización de controles de lección | Implementada | Labels, títulos, metadatos léxicos y etiquetas TTS adaptados al idioma de interfaz. |
| Paridad de idiomas de interfaz | Implementada | 13 locales y 100 claves compartidas. Los metadatos de lección en ruso se completan en runtime desde el paquete común ru, alineando por unidad/lección; el auditor ya reconoce ese fallback. |
| Auditoría de cobertura editorial | Sin huecos de metadatos | `tools.audit_lessons` revisa los 13 locales y el fallback ruso compartido. Último resultado: 260 lecciones, 13 idiomas, cero huecos en títulos, objetivos y explicaciones. |
| Browser QA de escrituras | Aprobado en última ejecución | 16 pruebas Playwright/axe; incluye chino desde español, Urdu/Japonés/Hindi/Ruso, RTL, CJK, devanagari, cirílico y título ruso en un destino japonés. |
| Seis idiomas draft | Bloqueados y ocultos del producto | El runtime usa el registro de 13 idiomas activos en selectores, portada, TTS y gestión de datos. No activar hasta disponer de términos, lecciones, metadatos y fixtures completos. |
| Revisión lingüística nativa | Pendiente de trabajo humano | No quedan discrepancias semánticas en los 354 ejercicios de escritura: las 7 respuestas inglesas no canónicas coinciden con el diálogo de su lección. Quedan 17.371 términos sin verificación lingüística completa y 4.241 lecturas/transliteraciones para revisión humana. Los tests estructurales no certifican naturalidad ni adecuación cultural. |
| Publicación GitHub Pages | Pendiente | Solo después de superar la aceptación, fusionar y comprobar el despliegue real. |

## Criterios de aceptación antes de fusionar

1. El último SHA de la PR debe tener CI verde en ambos eventos (push y pull request), incluyendo Playwright/axe, Lighthouse, registro generado, JS, Python, validación de corpus y auditoría de transliteración.
2. Inspeccionar el diagnóstico de integración real: `lessons=3120`, número de ítems originales/adaptados y pérdidas por tipo. Toda omisión debe corresponder a una falta real de término o a un ejercicio no construible; no se acepta pérdida silenciosa sin explicación.
3. Confirmar que elección y escucha tienen opciones únicas y una sola respuesta correcta; que matching conserva los conceptos originales salvo colisiones de etiquetas, que se sustituyen por conceptos únicos de la misma lección; y que escritura acepta términos canónicos y variantes verificadas (más alineación contextual explícita para destino inglés).
4. Revisar en navegador al menos un flujo por cada familia de escritura: latino, cirílico, japonés/chino, devanagari y RTL urdu.
5. Revisar el resumen de `tools.typing_semantic_review`. Los candidatos restantes se deben resolver con evidencia lingüística, no por igualdad aproximada ni por una traducción automática sin verificar.
6. Ejecutar `tools.audit_lessons` con los 13 locales. Resolver los huecos de títulos, objetivos y explicaciones que se consideren bloqueantes para la interfaz publicada.
7. No promover registros `auto_imported` o `needs_review` a `verified` sin una revisión documentada.
8. Tras el merge, verificar GitHub Pages, carga de recursos, selección de pares, persistencia del progreso y actualización del Service Worker.

## Revisión semántica: protocolo obligatorio

La comparación literal solo sirve para localizar candidatos. Para cada respuesta pendiente:

- Contrastar el concepto, el prompt, el diálogo y la explicación de la lección.
- Revisar la respuesta canónica y las variantes del mismo concepto.
- Distinguir sinónimos válidos, diferencias de registro, variantes regionales, errores ortográficos y traducciones incorrectas.
- Registrar decisión y evidencia antes de editar el corpus.
- Mantener la respuesta original cuando sea válida y añadirla como variante aceptada únicamente tras verificarla.
- Si no hay una persona competente para el idioma, mantener el caso pendiente; no inventar una certificación.

## Comandos de revisión

```bash
python -m tools.typing_semantic_review . --format markdown --output reports/typing-semantic-review.md
python -m tools.typing_semantic_review . --format csv --output reports/typing-semantic-review.csv
python -m tools.typing_semantic_review . --format json --output reports/typing-semantic-review.json
python -m tools.audit_lessons . --format markdown
python -m tools.check_all .
node --test js/tests/*.test.js
python -m pytest tests -q
npx playwright test
```

## Decisión de cierre

La reparación de runtime, la cobertura de pruebas, la localización y la generación de la cola de revisión pueden automatizarse. La certificación semántica de cada traducción no. El cierre técnico no debe presentarse como certificación lingüística completa hasta que la revisión humana de los candidatos y de los contenidos de alto impacto haya concluido.

La PR #83 permanece abierta hasta que todos los criterios automatizables estén verdes y los hallazgos lingüísticos bloqueantes estén resueltos o explícitamente documentados como pendientes no bloqueantes.

## Actualización de cierre técnico — 15 de diciembre de 2026

### Correcciones ya realizadas

- La integración real ejecuta 3.120 combinaciones de lección/origen sobre los 13 paquetes activos.
- La última ejecución completa tras endurecer la integridad y unicidad conservó los 52.584 ítems originales: 0 pérdidas de choice, listening, matching, typing y ordering. Las pruebas también comprueban opciones únicas, exactamente una respuesta correcta y etiquetas de matching no ambiguas.
- Matching reconstruye conceptos con las anclas bilingües de español/inglés, reconoce variantes separadas por barra y normaliza calificadores parentéticos solo cuando la correspondencia resultante es única. Si aparecen homónimos con etiquetas idénticas tras quitar puntuación decorativa, sustituye las filas ambiguas por conceptos no usados de la misma lección; conserva calificadores parentéticos explícitos.
- El runtime carga los metadatos rusos compartidos solo cuando la interfaz está en ruso, los alinea por unidad y lección y no bloquea la carga normal si el paquete ruso no está disponible offline.
- La auditoría editorial ahora usa ese mismo fallback compartido. El resultado más reciente fue 260/260 lecciones sin huecos en título, objetivos o explicación para los 13 locales.
- La CI genera y publica artefactos separados para las colas de escritura, términos no verificados y transliteraciones. La auditoría estricta de transliteraciones bloquea errores estructurales, pero no confunde advertencias de revisión humana con fallos automáticos. Se eliminaron los tres snapshots de transliteración obsoletos que contenían diagnósticos ya corregidos.
- El Service Worker pasa a caché v7 para que la actualización del adaptador y de la localización se propague a instalaciones PWA existentes.

### Diagnóstico semántico de los 354 ejercicios de escritura

| Clasificación | Casos | Tratamiento |
|---|---:|---|
| Respuesta igual al término canónico | 129 | Correcta estructuralmente |
| Respuesta estática que coincide con la glosa inglesa en destino no inglés | 218 | Fuga de glosa detectada; el adaptador runtime la sustituye por el término del destino |
| Respuestas inglesas alineadas con el diálogo de la lección | 7 | Coincidencia exacta con la forma inglesa del diálogo; no implica verificación del término del corpus |
| Variantes adicionales verificadas | 0 | No se inventan variantes |
| Conceptos sin término destino | 0 | No se detectaron términos ausentes; el término alemán para cero existe, pero sigue en needs_review |

La cola conserva el diagnóstico de los 225 registros no canónicos y no modifica los JSON editoriales. La fuga inglesa se desglosa en 141 coincidencias con el índice de términos inglés y 77 coincidencias con la glosa inglesa del diálogo. En el paquete inglés, las siete respuestas restantes coinciden con el diálogo inglés correspondiente y se clasifican como alineadas, no como errores semánticos. La fuga inglesa es un defecto direccional demostrado, no una certificación de la calidad del término canónico. El término alemán para cero está presente como null, pero permanece en needs_review y no se promueve a verified.

### Revisión del corpus léxico\n\nLa auditoría de estados de revisión encontró 24.660 términos en los 13 paquetes activos: 7.289 verified, 15.434 auto_imported y 1.937 needs_review. Los 17.371 pendientes proceden de LibreTranslate (15.449), modelo de IA (1.082), borradores estáticos de ChatGPT (600) y edición asistida por IA (240). Se ha creado la cola de revisión con ancla española por concepto y se publica como artefacto unverified-term-review. La prioridad por idioma y los criterios están en docs/LINGUISTIC_REVIEW_PLAN.md. Esta revisión humana es el principal trabajo lingüístico pendiente.\n\n### Diagnóstico de transliteraciones

- Última auditoría: 4.241 advertencias de lectura/transliteración que requieren revisión humana: ja 2.000, zh 2.000, ru 240 y ur 1. Todas son advertencias de estado no verificado.
- Errores estructurales bloqueantes: 0 (sin missing-reading, same-as-source ni script-mismatch) en la ejecución estricta consultada.
- La cola CSV/JSON se publica como artefacto transliteration-review de GitHub Actions.
- Las advertencias requieren revisión por personas competentes en japonés, chino, ruso y urdu; no se promoverán a verified por pasar CI.

### Pendiente real para cierre total

1. Confirmar CI verde en el último SHA de PR #83, incluidos el nuevo test de cero pérdidas y la clasificación de fugas inglesas.
2. Revisar el término alemán para cero, que está presente pero sigue en `needs_review`; las siete respuestas inglesas ya se han contrastado con el diálogo y no presentan discrepancia de ejercicio.
3. Organizar y completar por lotes la revisión humana de los 17.371 términos no verificados y las 4.241 lecturas/transliteraciones; hasta entonces, conservar sus estados y no presentarlos como certificados.
4. Mantener bm, ha, ny, wo, yo y zu en draft hasta disponer de corpus completo y fixtures.
5. Tras merge autorizado, comprobar GitHub Pages, carga de recursos, selección de pares, progreso persistente y Service Worker actualizado.

No se considera cerrado el trabajo lingüístico por el mero hecho de que CI esté verde. La aceptación técnica y la certificación lingüística son hitos distintos.
