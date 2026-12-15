# Auditoría integral de pares dirigidos

## Objetivo

Auditar de forma reproducible la cobertura estructural de todos los pares ordenados
entre paquetes de idioma activos. La herramienta es de solo lectura y no reescribe
lecciones ni traducciones.

## Ejecución

```bash
python -m tools.audit_directed_pairs . --format markdown --output reports/directed-pairs-audit.md
python -m tools.audit_directed_pairs . --format json --output reports/directed-pairs-audit.json
```

El conjunto de idiomas se obtiene de `corpus/languages/*/language.json` con
`status=active`. Los paquetes `draft` y `deprecated` quedan fuera del cálculo.
Con 13 idiomas activos deben aparecer 156 pares ordenados, excluyendo las
autodirecciones.

## Qué comprueba

- Existencia y legibilidad de los archivos JSON de lección.
- Coincidencia entre el idioma del descriptor/directorio y `lesson.lang`.
- Cobertura por cada par origen-destino: presencia de texto no vacío en ambos
  campos lingüísticos de cada fila de diálogo.
- Respuestas de ejercicios choice/listening con opciones: la respuesta debe
  aparecer entre las opciones.
- Opciones duplicadas.
- Consistencia de `tokens` y `answer` en ejercicios ordering.
- Estructura de pares matching.
- Correspondencia de `audioText` con la línea de diálogo identificada por
  `concept` y `audioLang`, cuando existe esa referencia.
- Presencia de locale del paquete destino en títulos de ejercicios localizados.

## Qué no certifica

La presencia de dos cadenas no demuestra que sean traducciones equivalentes.
Tampoco se infiere automáticamente la dirección de ejercicios typing: el corpus
actual contiene actividades que piden traducir al inglés incluso en paquetes de
otros idiomas. Esa decisión requiere contrato pedagógico y revisión editorial.
La naturalidad, gramática, pragmática, transliteración y pronunciación requieren
revisión lingüística especializada.

## Interpretación y seguridad

Las incidencias de cobertura se presentan como advertencias para permitir el
diagnóstico completo de pares con contenido parcial. Los errores estructurales
son independientes. El comando no modifica el corpus, no rellena traducciones y
no promueve registros a `verified`.

Los resultados deben revisarse por severidad y tipo antes de autorizar cualquier
corrección por lotes. La auditoría automática es una herramienta de triage, no
un certificado de calidad lingüística.
