# NAIRA LINGUA — Improvements checklist

**Scope:** linguistic quality, lesson system, writing-system learning, pronunciation, accessibility and release validation.

> Este checklist es un backlog de implementación, no una afirmación de que todo esté resuelto. Las ediciones del corpus requieren revisión; ninguna lectura generada o importada se marca como verificada automáticamente.

## Bloque A — Corpus estático y calidad editorial

- [x] **A-001** Eliminar el revisor de modelos externos del flujo soportado y documentar el proceso editorial estático.
- [x] **A-002** Mantener la auditoría de transliteraciones como herramienta determinista y de solo lectura.
- [x] **A-003** Formalizar metadatos editoriales y validación lingüística por idioma.
- [ ] **A-004** Inventariar términos ausentes, placeholders, duplicados y estados de revisión en los 12 idiomas.
- [ ] **A-005** Revisar lotes lingüísticos priorizados; no sobrescribir registros verificados sin revisión.
- [x] **A-006** Reconstruir datasets y comprobar IDs conceptuales y compatibilidad.

## Bloque B — Lecciones y progresión pedagógica

- [ ] **B-001** Definir y validar contrato curricular, prerrequisitos y referencias de conceptos.
- [ ] **B-002** Auditar las 240 lecciones existentes antes de ampliar o regenerar contenido.
- [ ] **B-003** Completar objetivos, explicaciones, diálogos, vocabulario, ejercicios y feedback.
- [ ] **B-004** Localizar estáticamente metadatos de lección para los 12 idiomas.
- [ ] **B-005** Validar claves, distractores, alternativas y progresión gramatical.

## Bloque C — Flashcards y repetición espaciada

- [ ] **C-001** Corregir dirección A→B y B→A sin mutar los pares fuente.
- [ ] **C-002** Ocultar respuesta, transliteración e IPA hasta que el usuario solicite revelado o pista.
- [ ] **C-003** Mantener controles independientes para escritura nativa, transliteración y pronunciación.
- [ ] **C-004** Normalizar Unicode sin eliminar tonos, vocales largas ni diacríticos significativos.
- [ ] **C-005** Verificar alternativas aceptadas, cuatro grados de recuerdo y evolución SRS.
- [ ] **C-006** Versionar contenido y migrar progreso local sin pérdida silenciosa.

## Bloque D — Escrituras, QA y preparación de entrega

- [ ] **D-001** Completar práctica guiada de kana, Pinyin/tonos, Devanagari y urdu RTL.
- [ ] **D-002** Validar orden de aprendizaje, lecturas, ejemplos y metadatos de escritura.
- [ ] **D-003** Ejecutar suites JS y Python y validación integral.
- [ ] **D-004** Comprobar build reproducible y sincronización corpus/datasets.
- [ ] **D-005** Probar los 12 idiomas, ambas direcciones, lecciones, diccionario y restauración del progreso.
- [ ] **D-006** Auditar responsive, teclado, accesibilidad, RTL, TTS y funcionamiento offline.

## Política editorial y de cambios

1. El corpus versionado es la fuente de verdad; `data/` es salida compilada.
2. Los estados editoriales son `draft`, `needs_review` y `verified`.
3. Una propuesta asistida por IA no equivale a revisión de hablante nativo.
4. Mantener propuestas históricas separadas de contenido aceptado.
5. Preservar IDs, atribución, licencia y metadatos no relacionados.
6. Registrar lotes revisados, conteos, IDs, incidencias y commit de origen.
7. No fusionar a `main` ni desplegar sin autorización explícita.

## Evidencia de ejecución

- [x] **TASK-1 código/documentación** Retirado el revisor externo y sustituido por flujo editorial estático.
- [x] **TASK-1 CI** CI #181 / run `46197731036`: JavaScript, Python y validación de corpus/transliteraciones completadas correctamente.
- [x] **TASK-1 cierre** Revisión de los entrypoints de build, quality gate y runtime; sin dependencia del revisor externo.

Los informes y propuestas históricos que existan en `reports/ai-review/` se conservan como archivo de auditoría; no son fuente de verdad, no se consumen en el build y no forman parte del flujo editorial vigente.


- [x] **TASK-2** Validación lingüística estática, políticas de escritura, corrección trazable de tres placeholders y regeneración versionada de `data/`.
  - Evidencia CI: [run 46198098647](https://github.com/iago84/naira-lingua/actions/runs/46198098647) y [build-data 46198200123](https://github.com/iago84/naira-lingua/actions/runs/46198200123).
  - Pendiente editorial independiente: revisar las 4.002 incidencias de transliteración sin confundirlas con errores confirmados.


- [x] **TASK-3 parcial** Dos lotes de revisión estática preparados: 84 registros ja/zh, con originales y propuestas preservados y todos los nuevos valores en `needs_review`.
- [x] **Regeneración batch 02** Los datasets japoneses, chinos y multilingüe fueron reconstruidos en la rama de trabajo.
- [x] **Incidencia de rama** Un archivo de auditoría se creó accidentalmente en `main`; se eliminó mediante commit de reversión `5311804f7f831d2d8fb4dd8854099cdd382789d5`. El archivo ya no existe en `main`; el despliegue correctivo de Pages terminó correctamente. La copia de auditoría está en la rama de implementación.

- [x] **TASK-3 parcial — lote 03** 40 numerales japoneses/chinos (40–59) corregidos con auditoría y estado `needs_review`; CI y regeneración de datos correctos.

- [x] **TASK-3 parcial — lote 04** 40 numerales japoneses/chinos (60–79) corregidos con auditoría y estado `needs_review`; CI y regeneración de datos correctos.

- [x] **TASK-3 parcial — lote 05** 40 numerales japoneses/chinos (80–99) corregidos con auditoría y estado `needs_review`; CI y regeneración de datos correctos.

- [x] **TASK-3 parcial — lote 06** Numeral 100 en japonés y chino corregido con auditoría y estado `needs_review`; CI y regeneración de datos correctos.

- [x] **TASK-3 parcial — lote 07** 37 saludos europeos (de/en/fr/gl/it/pt) revisados, auditados y marcados `needs_review`.

- [x] **TASK-3 parcial — lote 08** Tres observaciones de sw/ur registradas sin modificar registros `verified`; propuestas separadas para revisión humana.

- [x] **TASK-3 parcial — lote 09** 114 cardinales europeos (0–19) normalizados en de/en/fr/gl/it/pt; auditoría completa y CI satisfactorio.

- [x] **TASK-3 parcial — lote 10** 120 cardinales europeos (20–39) normalizados en de/en/fr/gl/it/pt; auditoría y CI correctos.
