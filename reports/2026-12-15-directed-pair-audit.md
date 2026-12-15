# NAIRA-LINGUA — Resultado de auditoría de pares dirigidos

**Fecha de ejecución:** 2026-12-15  
**Workflow:** CI #2294 — ejecución PR, resultado `success`  
**Commit auditado:** `f2161e1426bc14ccf01fd73a9bd3bb77f5198121`  
**Artefacto:** `directed-pair-audit` (JSON + Markdown)

## Alcance

- 13 idiomas activos: `de, en, es, fr, gl, hi, it, ja, pt, ru, sw, ur, zh`.
- 156 pares dirigidos (13 × 12, sin auto-pares).
- 260 archivos de lección legibles: 20 por cada paquete activo.
- 31.560 avisos estructurales: 31.558 ausencias de texto de pareja y 2 títulos sin locale destino.
- No se registraron errores estructurales en esta ejecución; los avisos indican falta de campos, no traducciones semánticamente incorrectas.

## Cobertura detectada

| Indicador | Resultado |
|---|---:|
| Pares con cobertura de campos al 100 % | 24 / 156 |
| Pares con cobertura al 0 % | 132 / 156 |
| Cobertura de pares completos | 15,38 % |

Los 24 pares con cobertura estructural completa son las combinaciones con inglés o español como idioma de origen y uno de los 12 paquetes destino. El corpus actual funciona, en gran parte, con inglés y español como idiomas puente. No existe aún cobertura general para todas las combinaciones entre los 13 idiomas.

**Importante:** el porcentaje mide la presencia de campos de diálogo para el par en el archivo de lecciones del idioma destino. No certifica equivalencia de traducción, gramática, naturalidad, pronunciación ni calidad pedagógica. La ausencia de campo no prueba que una cadena existente esté mal traducida; indica que esa pareja no está materializada en ese contenido.

## Prioridades correctivas

1. Definir un contrato explícito de pareja: origen, destino, idioma del prompt, respuesta esperada y modalidad de cada ejercicio.
2. Generar un inventario de cobertura por concepto y pareja, no solo por fila de diálogo.
3. Completar progresivamente los pares prioritarios mediante lotes pequeños, trazables y revisables.
4. Añadir QA editorial con estados `draft`, `needs_review` y `verified`; nunca marcar traducciones generadas como verificadas automáticamente.
5. Revisar la interfaz para que solo ofrezca combinaciones con cobertura suficiente o indique claramente que están en preparación.
6. Repetir auditoría después de cada lote y comparar deltas.

## Limitaciones

La herramienta es determinista y de solo lectura. Comprueba presencia estructural, opciones/respuestas, ordering, matching, metadatos de audio y locale de títulos. No detecta por sí sola traducciones plausibles pero incorrectas ni decide la dirección pedagógica de ejercicios typing. Los resultados deben complementarse con revisión lingüística humana.
