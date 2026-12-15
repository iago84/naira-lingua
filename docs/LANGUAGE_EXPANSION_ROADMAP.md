# NAIRA-LINGUA — Hoja de ruta de expansión lingüística

**Estado:** propuesta operativa; los paquetes añadidos en esta fase permanecen en `draft`.  
**Objetivo:** ampliar el catálogo sin anunciar disponibilidad pedagógica que el corpus todavía no puede sostener.

## 1. Estado de partida

- 13 paquetes activos y 6 paquetes draft existentes.
- 156 pares dirigidos entre los 13 activos.
- Auditoría estructural inicial: 24/156 pares con campos de diálogo completos; 132/156 sin cobertura de campos para el par.
- Los datos actuales se apoyan especialmente en inglés y español como idiomas puente.

El detalle cuantitativo está en [la auditoría del 15-12-2026](../reports/2026-12-15-directed-pair-audit.md).

## 2. Paquetes incorporados como draft

Se añaden nueve scaffolds metadata-only. No se crean traducciones, vocabulario ni lecciones ficticias.

| Código | Idioma | Locale | Escritura | Dirección | Transliteración |
|---|---|---|---|---|---|
| ar | Árabe | ar-SA | Arabic | RTL | Manual |
| bn | Bengalí | bn-BD | Bengali | LTR | Manual |
| ca | Catalán | ca-ES | Latin | LTR | No requerida |
| id | Indonesio | id-ID | Latin | LTR | No requerida |
| ko | Coreano | ko-KR | Hangul | LTR | No requerida |
| nl | Neerlandés | nl-NL | Latin | LTR | No requerida |
| pl | Polaco | pl-PL | Latin | LTR | No requerida |
| tr | Turco | tr-TR | Latin | LTR | No requerida |
| vi | Vietnamita | vi-VN | Latin | LTR | No requerida |

Los inventarios no latinos se dejan vacíos deliberadamente hasta documentar grafemas, reglas y lecturas con fuentes fiables. El alfabeto latino A–Z es solo una plantilla de partida, no un inventario ortográfico certificado.

## 3. Catálogo después del scaffold

- 13 activos conservados sin cambios.
- 15 paquetes draft (6 existentes + 9 nuevos).
- 28 paquetes registrados en total.
- Los nuevos idiomas no aumentan el número de parejas activas ni aparecen como opciones de aprendizaje activo hasta superar los criterios de activación.

## 4. Orden recomendado de desarrollo

### Prioridad A — impacto y utilidad inmediata

1. Catalán (ca): proximidad con el ecosistema lingüístico de España y reutilización editorial con ES/GL.
2. Árabe (ar): amplia comunidad de hablantes; requiere QA RTL, segmentación y revisión de escritura.
3. Indonesio (id): gran base de hablantes y sistema latino relativamente accesible.
4. Turco (tr): alfabeto latino con armonía vocálica y morfología que exige ejemplos contextualizados.

### Prioridad B — expansión de mercados y escrituras

5. Coreano (ko): Hangul, partículas y niveles de cortesía; necesita contenido específico y audio revisado.
6. Bengalí (bn): escritura propia y variantes regionales; requiere revisión de tipografía y normalización Unicode.
7. Vietnamita (vi): sistema latino con diacríticos y tonos; audio/pronunciación son especialmente importantes.
8. Neerlandés (nl) y polaco (pl): buenas ampliaciones europeas; revisar respectivamente orden verbal y flexión/casos.

### Prioridad C — completar drafts ya existentes

Priorizar Hausa (ha), Yoruba (yo), Wolof (wo), Chichewa (ny), Zulu (zu) y Bambara (bm) con fuentes y colaboradores locales. No activar por disponer de descriptor o alfabeto preliminar.

## 5. Contrato de calidad para activar un idioma

Un paquete solo pasa de `draft` a `active` cuando:

- descriptor, locale, script y dirección de escritura están validados;
- inventario ortográfico documentado y revisado;
- vocabulario inicial con conceptos canónicos, contexto, procedencia y licencia;
- alcance curricular inicial definido y lecciones completas;
- cada ejercicio declara idioma del prompt, respuesta esperada y dirección didáctica;
- opciones, soluciones, audio y transliteración han pasado validaciones;
- traducciones revisadas por persona competente y su estado refleja la evidencia;
- interfaz y datasets generados reflejan el nuevo estado;
- CI, pruebas JS/Python, QA de navegador y auditoría de pares pasan.

## 6. Contrato de pareja dirigida

Cada actividad debe declarar explícitamente:

- `source_lang`: idioma que ve/usa el alumno como referencia;
- `target_lang`: idioma que aprende o produce;
- `prompt_lang`: idioma del enunciado;
- `answer_lang`: idioma esperado en la respuesta;
- `exercise_mode`: `recognition`, `comprehension` o `production`;
- `concept`: concepto canónico común a ambas expresiones.

No se debe inferir la dirección por el nombre del paquete. Una lección de chino puede contener ejercicios de comprensión inversa en inglés, pero debe etiquetarlos como tales y no presentarlos como producción escrita en chino.

## 7. Próximos incrementos técnicos

1. Revisar el selector de pareja y los filtros de datos para ocultar o etiquetar parejas sin cobertura.
2. Añadir un índice de cobertura por concepto, pareja y modalidad de ejercicio.
3. Crear plantillas editoriales por pareja, con importación segura y estados de revisión.
4. Completar primero ES↔ZH, EN↔ZH, ES↔HI, ES↔JA y EN↔FR como pilotos medibles.
5. Ampliar gradualmente a las 156 parejas actuales y después incorporar los nuevos idiomas al grafo activo.
6. Añadir un gate de activación que impida publicar un idioma sin contenido mínimo y revisión.

## 8. Principio de publicación

El número de idiomas registrados no debe confundirse con el número de idiomas disponibles. Los paquetes `draft` son trabajo en preparación. La interfaz debe mostrar disponibilidad real por pareja, no una promesa genérica de que todas las combinaciones ya están completas.
