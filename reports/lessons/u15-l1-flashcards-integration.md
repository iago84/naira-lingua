# U15-L1 — reconciliación de transliteraciones de flashcards

## Contexto
La integración de la revisión U15-L1 de romanización (PR #35) encontró solapamiento con la revisión de localización U15 (PR #20) en los archivos hindi y urdu. PR #20 ya está integrado en `main`.

## Resolución
Se ha creado una rama nueva desde el `main` actualizado y se han combinado de forma selectiva los campos de transliteración de la revisión #35, conservando el contenido editorial ya integrado:
- Hindi (`hi`): transliteraciones del diálogo y mapas `answerTranslit` / `optionTranslit`.
- Urdu (`ur`): transliteraciones del diálogo y mapas `answerTranslit` / `optionTranslit`.
- Japonés (`ja`): mapas `answerTranslit` / `optionTranslit`.
- Chino (`zh`): mapas `answerTranslit` / `optionTranslit`.

No se reemplazan los archivos completos de hindi/urdu desde la rama antigua. Se preservan las correcciones gallegas de explicación y objetivos incluidas en PR #20.

## Validaciones estructurales ejecutadas
- Los cuatro archivos conservan identidad, 12 conceptos, 12 entradas de diálogo y 12 ejercicios.
- Cada ejercicio mantiene su concepto, respuesta y cuatro opciones distintas.
- Cada ejercicio tiene transliteración de respuesta y mapa de transliteración de sus cuatro opciones.
- En hindi y urdu se sincroniza también la transliteración del diálogo.
- Se preservan metadatos y `level_review: needs_review`.

## Limitación
Esta reconciliación es estructural y editorial; no equivale a certificación por hablantes nativos. La validación nativa sigue pendiente.
