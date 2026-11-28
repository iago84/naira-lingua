# Cola de revisión lingüística

## Propósito

La auditoría de transliteraciones es una cola diagnóstica de solo lectura, no un
sistema de certificación de pronunciación. Una fila señalada no es
automáticamente incorrecta. En particular, `auto_imported` y `needs_review`
indican que una lectura todavía no ha sido verificada por una persona.

El exportador nunca reescribe `corpus/languages/*/terms.jsonl`, sustituye una
lectura verificada ni cambia el estado editorial.

El procedimiento general de revisión está documentado en
[STATIC_EDITORIAL_WORKFLOW.md](STATIC_EDITORIAL_WORKFLOW.md).

## Exportar la cola de revisión

Ejecutar desde la raíz del repositorio:

```bash
python -m tools.translit_audit corpus --format csv --output reports/transliteration-review.csv
python -m tools.translit_audit corpus --format json --output reports/transliteration-review.json
python -m tools.translit_audit corpus --langs ja,zh --format csv --output reports/transliteration-review-ja-zh.csv
python -m tools.translit_audit corpus --langs ja,zh --show 30
```

El CSV contiene idioma, índice de fila, ID de concepto, término, lectura,
escritura, estado de revisión, incidencia, gravedad y metadatos de origen. El
índice sirve para localizar la fila en el snapshot exacto utilizado al generar
el informe; vuelve a generar el informe después de cualquier cambio del corpus.

JSON contiene los mismos registros más un resumen y `schema_version`. Ambos
formatos son UTF-8 y preservan escrituras nativas y diacríticos.

## Categorías de incidencias

| Incidencia | Significado | Acción |
|---|---|---|
| `missing-reading` | Un término no latino carece de lectura romanizada | Añadir lectura convencional y solicitar revisión |
| `same-as-source` | La lectura duplica la escritura original | Comprobar si falta realmente la transliteración |
| `script-mismatch` | Los metadatos no coinciden con la escritura esperada | Verificar metadatos sin alterar el término |
| `unverified-reading-needs-human-review` | Registro importado o pendiente | Contrastar con diccionario fiable o hablante competente |

`blocking` se reserva para datos ausentes, idénticos o incompatibles.
`human-review` es un recordatorio de curación, no una prueba de error.

## Protocolo

1. Generar el informe y registrar el commit de origen.
2. Revisar un idioma y un lote manejable cada vez. Empezar por japonés y chino.
3. Comprobar escritura, convención de lectura, contexto y categoría gramatical.
4. En japonés, revisar partículas, vocales largas y lecturas de kanji. En
   mandarín, comprobar tonos léxicos y contexto; el sandhi tonal pertenece a la
   realización oral y no debe improvisarse como cambio ortográfico.
5. Contrastar con diccionarios fiables y solicitar revisión humana para
   ambigüedades o entradas de alto impacto.
6. Modificar solo la fila revisada, preservando ID, fuente, licencia y metadatos
   no relacionados.
7. Marcar `verified` únicamente después de la comprobación correspondiente.
8. Ejecutar validadores, auditoría, build y pruebas; regenerar el informe.

## Seguridad y alcance

- No aplicar masivamente salidas automáticas de romanización sobre lecturas verificadas.
- No tratar todos los registros pendientes como incorrectos.
- No confundir urdu escrito en alfabeto derivado del árabe con árabe.
- La cola no contiene grabaciones ni garantiza la precisión de TTS.
- Las propuestas editoriales se incorporan como datos estáticos y requieren
  revisión; build y runtime no dependen de servicios de inferencia.
