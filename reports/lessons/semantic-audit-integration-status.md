# NAIRA LINGUA — estado de auditoría semántica e integración

Fecha de corte: 2026-11-30

## 1. Cobertura de auditoría

Se ha completado una primera pasada editorial y estructural sobre las 20 unidades y sus 12 idiomas:

- 20 unidades × 12 idiomas = 240 archivos de lección.
- U1–U4: PR #21–#24.
- U5–U15: PR #25–#35, con PR #20 como corrección focalizada adicional de U15.
- U16–U20: PR #15–#19.

Cada unidad auditada dispone de un informe en `reports/lessons/`. La revisión incluyó equivalencias, diálogo, tabla, ejercicios, opciones, respuesta correcta, metadata y transliteraciones aplicables.

**Importante:** 100% de cobertura de primera pasada no significa certificación lingüística. Se mantiene `level_review: needs_review`; no se ha realizado validación profesional por hablantes nativos de los doce idiomas.

## 2. Hallazgos principales

| Unidad | Resultado |
|---|---|
| U1 | Correcciones de cortesía, alemán/francés, saludos hindi, romanización japonesa y respuestas chinas sí/no |
| U2 | Tablas inglesas normalizadas a palabras y objetivos ampliados de cero a once |
| U3 | «Dorado» corregido como adjetivo en alemán, francés, gallego, italiano y portugués |
| U4 | Glosas inglesas corregidas; japonés y chino distinguen formas de hermano/a mayor y menor |
| U5 | Pinyin chino corregido y columnas duplicadas eliminadas |
| U6 | Término chino de bebida alcohólica corregido |
| U7 | «Habitación» separada de «dormitorio» |
| U8 | Vocabulario chino de reloj, hora y día corregido |
| U9 | Orden buey/toro y romanizaciones corregidos |
| U10 | Auditoría registrada; sin corrección léxica inequívoca |
| U11 | Romanizaciones hindi/urdu corregidas y mapas japoneses/chinos completados |
| U12 | Romanizaciones hindi/urdu/japonesa/china corregidas |
| U13 | Romanizaciones de verbos hindi/urdu/japoneses corregidas |
| U14 | Gallego «joven», japonés «bonito» y transliteraciones corregidos |
| U15 | Romanizaciones hindi/urdu y mapas de flashcards japoneses/chinos completados |
| U16 | «Trayecto» diferenciado de viaje/itinerario; «barco / barco» corregido a «barco / buque» |
| U17 | Auditoría registrada; sin corrección léxica inequívoca |
| U18 | Auditoría registrada; se conservan variantes regionales correctas |
| U19 | Título corregido de «Naturaleza y clima» a «Naturaleza y paisajes» |
| U20 | Japonés «injusticia» corregido a 不公正, alineado con el glosario canónico |

## 3. Estado de pull requests

Todos los PR #15–#35 siguen abiertos y sin merge a la fecha de corte.

### CI conocido en los últimos commits comprobados

- **Éxito:** #15, #16, #17, #18.
- **Éxito en el último commit de código:** #19. Los runs anteriores detectaron discrepancias en los términos japoneses/chinos y sus romanizaciones; se alinearon los doce conceptos abstractos con `terms.jsonl`. El último CI sobre el commit de código más reciente concluyó `success` (run 1132). El commit posterior solo actualiza documentación.
- **Éxito:** #20.
- **Éxito:** #21, #22, #23 y #24.
- **Éxito en la comprobación anterior:** #25–#34.
- **Éxito:** #35.

Los resultados CI se refieren a los commits consultados, no constituyen aprobación lingüística. El PR #19 no debe integrarse hasta que el nuevo CI confirme el último commit.

## 4. Conflicto potencial de integración: U15

PR #20 y PR #35 comparten exactamente estos archivos:

- `corpus/languages/hi/lessons/u15-l1.json`
- `corpus/languages/ur/lessons/u15-l1.json`

PR #20 también contiene la corrección gallega y el informe `localization-batch-21.md`; PR #35 contiene correcciones adicionales de hindi/urdu y completa transliteraciones de japonés/chino.

**Plan recomendado:** integrar primero la corrección focalizada #20; después actualizar/reconciliar #35 con los cambios ya integrados y volver a ejecutar CI. No integrar ambos PR en paralelo ni asumir que la ausencia actual de conflicto garantiza una integración limpia tras actualizar main.

## 5. Checklist de integración

- [ ] Obtener resultado CI satisfactorio del último commit de #19.
- [ ] Integrar #20 antes de reconciliar #35.
- [ ] Actualizar/reconciliar #35 con los cambios de U15 ya integrados.
- [ ] Volver a ejecutar CI en #35.
- [ ] Revisar mergeability y base actualizada de cada PR después de cada lote.
- [ ] Integrar PRs por unidades, verificando el árbol de main después de cada lote.
- [ ] Ejecutar validación completa de corpus y suite de pruebas sobre main.
- [ ] Confirmar que no quedan diferencias entre diálogo, tablas, ejercicios y glosarios.
- [ ] Programar revisión humana/nativa para los doce idiomas, con prioridad para hi, ja, sw, ur y zh.
- [ ] Mantener despliegue bloqueado hasta la autorización correspondiente y validación completa.

## 6. Límites y decisiones pendientes

- No se ha hecho merge ni despliegue.
- No se han certificado traducciones por hablantes nativos.
- U16 mantiene una incidencia curricular: el concepto `barco / avión` combina dos medios distintos; se documentó sin cambiar el identificador.
- U19 no contiene vocabulario meteorológico; se corrigió el título, pero si el currículo exige clima debe añadirse una unidad específica.
- La primera pasada no sustituye una revisión de naturalidad, registro, dialecto y adecuación pedagógica.

## Estado

- Primera pasada editorial/estructural: **20/20 unidades**.
- Archivos cubiertos: **240/240**.
- Informes de unidad: **20**.
- PR abiertos: **21 (#15–#35)**.
- Merge y despliegue: **no realizados**.
- Próximo hito: cerrar CI pendiente, reconciliar U15 y ejecutar integración controlada.
