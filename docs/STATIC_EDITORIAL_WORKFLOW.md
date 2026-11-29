# Flujo editorial estático

## Principio

NAIRA LINGUA no necesita un modelo, un endpoint HTTP ni un servicio de inferencia para revisar, compilar, validar o ejecutar la aplicación. El corpus versionado es la fuente de verdad y `data/` es su salida compilada determinista.

Las capacidades lingüísticas de ChatGPT pueden utilizarse durante la colaboración editorial para preparar borradores, traducciones, explicaciones y ejercicios. Esas propuestas se incorporan al repositorio como contenido estático únicamente después de revisión y validación. La aplicación y el build nunca llaman a ChatGPT ni a otro modelo.

## Ciclo editorial

1. **draft**: contenido nuevo o modificado, todavía no aceptado.
2. **needs_review**: propuesta pendiente de comprobación lingüística, pedagógica o contextual.
3. **verified**: contenido revisado y aceptado según la política del proyecto.

Una propuesta generada por IA no equivale a una revisión de hablante nativo. Cuando exista duda idiomática, cultural, dialectal o fonética, se mantiene `needs_review` y se documenta la incertidumbre.

## Procedimiento de trabajo

1. Crear una rama de trabajo y registrar el commit de origen.
2. Consultar conceptos canónicos y términos relacionados en el corpus.
3. Preparar cambios pequeños, con campos separados para escritura nativa, transliteración y pronunciación.
4. No reemplazar un registro `verified` sin comparación explícita y autorización editorial.
5. Validar esquema, IDs, unicidad, escritura, transliteración y referencias de lecciones.
6. Revisar el diff del corpus y conservar trazabilidad de los cambios.
7. Actualizar los informes de revisión y ejecutar build y suites de pruebas.
8. Marcar `verified` solo cuando se haya completado la revisión requerida; de lo contrario, conservar `needs_review`.

## Controles automáticos

Los validadores deben ser deterministas y no realizar traducción aproximada ni inferencia semántica. Pueden detectar estructura inválida, valores vacíos, duplicados, referencias rotas y metadatos incoherentes; no pueden certificar por sí solos que una traducción sea idiomática.

Comandos principales:

```bash
python -m tools.check_all .
python -m tools.audit_lessons . --format markdown --output reports/lessons/coverage.md
python -m pytest tests -q
node --test js/tests/*.test.js
```

La auditoría de transliteraciones (`python -m tools.translit_audit`) es de solo lectura y genera una cola de revisión. Sus avisos no son correcciones automáticas.

## Límites operativos

- No se requiere LM Studio, API key, endpoint compatible con OpenAI ni modelo local.
- No se realizan llamadas de red desde build, validación o runtime para generar contenido.
- No se aceptan traducciones masivas sin revisión por lotes y evidencia.
- No se sobrescriben traducciones verificadas para silenciar avisos.
- No se fusiona a `main` ni se despliega sin autorización explícita.
- Los antiguos archivos de propuestas generadas se conservan únicamente como material histórico; no son fuente de verdad ni forman parte del proceso de build.
