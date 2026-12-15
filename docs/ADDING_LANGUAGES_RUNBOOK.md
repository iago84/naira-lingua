# NAIRA LINGUA — Procedimiento operativo para incorporar idiomas

**Estado:** procedimiento de mantenimiento editorial  
**Alcance:** incorporar un Language Pack nuevo sin modificar la arquitectura de la aplicación.  
**Política:** Zero Cost estricto; trabajo local, corpus versionado, GitHub Actions y GitHub Pages.

Este documento es la guía operativa de principio a fin. La especificación detallada de los archivos y metadatos está en [LANGUAGE_PACKS.md](LANGUAGE_PACKS.md); la política de revisión está en [STATIC_EDITORIAL_WORKFLOW.md](STATIC_EDITORIAL_WORKFLOW.md).

## Flujo resumido

1. Preparar corpus y metadatos.
2. Integrarlo en el registro lingüístico.
3. Generar los datos.
4. Validar vocabulario, alfabetos, transliteración y lecciones.
5. Ejecutar CI.
6. Fusionar y publicar.

No se considera terminado un idioma por el mero hecho de que exista su carpeta o aparezca en el registro. Un pack puede permanecer en `draft` hasta que su contenido esté completo y revisado.

---

## 0. Preparar el entorno y aislar el cambio

Trabajar desde una copia actualizada del repositorio y crear una rama específica por idioma:

```bash
git switch main
git pull --ff-only origin main
git switch -c feat/language-<code>
```

Sustituir `<code>` por el código de idioma de 2–3 letras minúsculas. No trabajar directamente sobre `main`.

Antes de empezar, revisar:
- [Language Packs](LANGUAGE_PACKS.md): contrato de metadatos, registro y scaffold.
- [Flujo editorial estático](STATIC_EDITORIAL_WORKFLOW.md): estados y revisión.
- [Cola de revisión lingüística](LINGUISTIC_REVIEW.md): auditoría de transliteración.

## 1. Preparar corpus y metadatos

### 1.1 Crear el scaffold

Ejecutar desde la raíz. El primer comando solo muestra el plan y no escribe archivos:

```bash
python -m tools.new_language . \
  --code <code> \
  --name "<nombre endónimo>" \
  --name-en "<English name>" \
  --locale <locale-BCP47> \
  --script <script> \
  --direction ltr \
  --flag "<emoji>" \
  --transliteration-mode <none|manual|provider>
```

Para escritura RTL, indicar `--direction rtl`. Si se usa `provider`, añadir `--provider <proveedor-local-registrado>` y comprobar que el proveedor admite ese script. No se debe escoger un proveedor por semejanza superficial del alfabeto.

Revisar el plan y repetir con `--apply` para crear el pack. El scaffold crea:
- `corpus/languages/<code>/language.json`;
- `corpus/languages/<code>/terms.jsonl`;
- `corpus/languages/<code>/lessons/README.md`;
- `corpus/alphabets/<code>.json`.

El scaffold no sobrescribe archivos existentes. Para escrituras no latinas deja el inventario vacío: no inventa glifos, lecturas ni reglas. El estado inicial es `draft`.

### 1.2 Completar el descriptor y el alfabeto

Revisar `language.json` y confirmar, como mínimo:
- código, endónimo, nombre inglés y locale BCP-47;
- script y dirección de escritura;
- modo de transliteración y proveedor, si procede;
- estado inicial `draft`.

Completar `corpus/alphabets/<code>.json` con un inventario ortográfico fiable. Incluir los signos, diacríticos, dígrafos o grafemas relevantes, agrupaciones y lecturas que requiera el formato actual. Documentar convenciones y variantes cuando puedan afectar al aprendizaje. No presentar A–Z como inventario completo si el idioma usa caracteres adicionales.

El descriptor y el alfabeto deben coincidir en `lang`, `script` y `direction`. Para pasar a `active`, el inventario debe cumplir los validadores; un alfabeto vacío solo es admisible mientras el pack siga en `draft`.

### 1.3 Preparar vocabulario

Completar `terms.jsonl` con un objeto JSON por línea. Antes de añadir entradas:
- reutilizar el concepto canónico existente de `corpus/concepts.jsonl` cuando corresponda;
- mantener IDs y relaciones estables;
- conservar la escritura nativa, categoría gramatical, significado/contexto y campos de lectura que exija el esquema;
- registrar procedencia y licencia de cada lote según el formato del corpus;
- evitar duplicados y traducciones sin contexto;
- no sobrescribir contenido `verified` sin comparación y revisión explícitas.

La transliteración debe seguir el descriptor:
- `none`: no se exige romanización;
- `manual`: las lecturas se redactan y revisan editorialmente;
- `provider`: solo se ejecuta el proveedor local declarado y compatible.

No marcar una lectura como `verified` por el mero hecho de haber sido generada por una herramienta.

### 1.4 Preparar lecciones y ejercicios

Añadir archivos JSON en `corpus/languages/<code>/lessons/`, respetando los esquemas e IDs existentes. Las lecciones deben:
- referenciar conceptos y términos válidos;
- presentar objetivos y progresión adecuados;
- usar escritura y traducciones coherentes con el idioma;
- incluir ejercicios, opciones y respuestas correctas consistentes;
- evitar ejemplos culturalmente impropios o ambiguos sin explicación.

Una propuesta asistida por IA se mantiene en `draft` o `needs_review` hasta su revisión. La aplicación no traduce ni genera contenido en tiempo de ejecución.

## 2. Integrar el idioma en el registro lingüístico

El registro es declarativo: la fuente de verdad es `corpus/languages/<code>/language.json`. No editar manualmente `js/langs.js` ni los archivos de registro generados.

Desde la raíz, validar el descriptor y generar el registro:

```bash
python -m tools.language_registry --check-generated .
python -m tools.build .
```

En un pack recién creado, el primer `--check-generated` puede detectar que los archivos generados todavía no incluyen los metadatos nuevos. En ese caso, ejecutar primero `python -m tools.build .` y repetir el chequeo:

```bash
python -m tools.build .
python -m tools.language_registry --check-generated .
```

El build actual genera, entre otros:
- `data/languages.json`: inventario canónico de packs y estados;
- `js/langs.js`: adaptador de compatibilidad para la interfaz, solo con idiomas `active`;
- `data/terms.<code>.json` y `data/lessons.<code>.json`;
- `data/alphabets.json`, `data/manifest.json` y `data/multilingual-content.json`.

Versionar los archivos generados junto con el corpus. No editar sus contenidos a mano: corregir el descriptor o corpus y volver a compilar.

## 3. Generar los datos compilados

La generación se realiza localmente, sin API, backend, modelo remoto ni servicio de traducción:

```bash
python -m tools.build .
```

Revisar el resultado y el diff:

```bash
git status --short
git diff --stat
git diff -- data/ js/langs.js
```

Comprobar que:
- el idioma aparece en `data/languages.json`;
- el manifiesto incluye el código y los recuentos esperados;
- los términos y lecciones generados corresponden al corpus;
- el alfabeto generado corresponde al descriptor;
- `js/langs.js` solo expone el idioma si su estado es `active`;
- una segunda compilación no introduce cambios espurios.

No aceptar una salida generada que borre o altere datos de otros idiomas sin una explicación y revisión del diff.

## 4. Validar vocabulario, alfabetos, transliteración y lecciones

Ejecutar los controles desde la raíz:

```bash
# Registro y archivos generados: no modifica archivos.
python -m tools.language_registry --check-generated .

# Validación integrada del corpus y regeneración si los validadores pasan.
python -m tools.check_all .

# Cobertura y estructura de lecciones.
python -m tools.audit_lessons . --format markdown --output reports/lessons/coverage.md

# Auditoría de transliteración (diagnóstica y de solo lectura).
python -m tools.translit_audit corpus --format csv --output reports/transliteration-review-<code>.csv
python -m tools.translit_audit corpus --langs <code> --show 50

# Suites de pruebas.
node --test js/tests/*.test.js
python -m pytest tests -q
```

Revisar los resultados por dimensión:

| Área | Qué comprobar | Qué no demuestra el validador |
|---|---|---|
| Vocabulario | JSONL, campos obligatorios, IDs, unicidad, conceptos, procedencia y licencia | Que la traducción sea idiomática en todos los contextos |
| Alfabeto | Script/dirección, estructura, grafemas, columnas y lecturas requeridas | Que el inventario sea lingüísticamente exhaustivo |
| Transliteración | Modo declarado, proveedor compatible, lecturas ausentes o inconsistentes | Pronunciación nativa ni equivalencia fonética universal |
| Lecciones | JSON, IDs, referencias, conceptos, ejercicios, respuestas y estructura | Calidad pedagógica o adecuación cultural por sí solas |

La auditoría de transliteración es una cola de revisión, no una corrección automática. Resolver incidencias bloqueantes y revisar manualmente las advertencias pertinentes. Mantener `needs_review` cuando falte evidencia lingüística.

### Criterio para activar un idioma

Cambiar `status` de `draft` a `active` únicamente cuando:
- el inventario ortográfico esté completo para el alcance declarado;
- el vocabulario tenga fuentes y licencias trazables;
- las lecturas/transliteraciones estén revisadas según el modo declarado;
- las lecciones, ejercicios y respuestas hayan pasado QA;
- exista revisión lingüística competente para las áreas que lo requieran;
- todos los validadores y tests estén verdes.

Después de cambiar el estado, ejecutar otra vez build, chequeo de registro, validadores y suites. Los packs incompletos deben permanecer en `draft`; eso no impide versionar su trabajo ni incluirlos en el inventario interno.

## 5. Ejecutar CI

Antes de abrir el PR, comprobar localmente que no hay cambios inesperados y que las pruebas anteriores pasan. Después:

```bash
git status --short
git diff --check
git add corpus/ data/ js/langs.js
git add docs/ reports/  # solo si los informes/documentos forman parte deliberada del cambio
git commit -m "feat: add <code> language pack"
git push -u origin feat/language-<code>
```

Abrir un Pull Request hacia `main`. En la descripción indicar:
- código, nombre y locale del idioma;
- estado propuesto (`draft` o `active`);
- fuentes y licencias del corpus;
- modo de transliteración y proveedor, si existe;
- cantidad de términos, alfabetos/grafemas, lecciones y ejercicios;
- revisiones lingüísticas realizadas y puntos que siguen pendientes;
- resultado de los comandos locales y archivos generados.

Esperar a que GitHub Actions termine. Revisar todos los jobs requeridos del workflow, no solo el resumen inicial. Si CI falla, corregir la causa en la misma rama y esperar una nueva ejecución verde. No fusionar con checks pendientes o fallidos.

## 6. Fusionar y publicar

Cuando el PR esté revisado y CI esté verde:
1. Fusionar mediante Pull Request; no hacer push directo a `main`.
2. Preferir squash merge para mantener un historial claro, salvo que el PR requiera otra estrategia.
3. Confirmar que el commit de merge está en `main`.
4. Comprobar la ejecución post-merge de CI y del workflow de generación/publicación que corresponda.
5. Verificar GitHub Pages: selector de idioma, contenido, lecciones y recursos publicados.
6. Probar una descarga del paquete offline del nuevo idioma y una lectura básica sin conexión, cuando el idioma esté activo y disponible en la interfaz.
7. Registrar cualquier limitación o incidencia; no declarar cobertura de dispositivos que no se haya probado.

La publicación de la web continúa siendo estática mediante GitHub Pages. No se añade backend ni infraestructura por incorporar un idioma.

## Checklist de cierre por idioma

- [ ] Rama específica creada desde `main` actualizado.
- [ ] Scaffold revisado y aplicado sin sobrescribir archivos.
- [ ] Descriptor `language.json` completo y coherente.
- [ ] Alfabeto y reglas ortográficas documentados con fuentes.
- [ ] Vocabulario con IDs, procedencia y licencia.
- [ ] Lecciones, ejercicios y respuestas revisados.
- [ ] Estado editorial correcto (`draft`, `needs_review`, `verified` según corresponda).
- [ ] Registro y archivos generados actualizados.
- [ ] Diff de `data/` y `js/langs.js` revisado.
- [ ] Validación de corpus, alfabetos, transliteración y lecciones correcta.
- [ ] Tests JavaScript y Python correctos.
- [ ] CI del PR verde.
- [ ] PR fusionado y commit confirmado en `main`.
- [ ] CI/publicación post-merge comprobada.
- [ ] GitHub Pages y paquete offline comprobados según el alcance.

## Reglas que no se negocian

- Zero Cost estricto: no añadir APIs pagadas, backend, cloud opcional ni servicios de traducción.
- El corpus es la fuente de verdad; `data/` y `js/langs.js` son salidas generadas.
- No inventar alfabetos, pronunciaciones, fuentes ni licencias.
- No activar contenido sin revisión lingüística y pedagógica suficiente.
- No sobrescribir contenido verificado sin revisión explícita.
- No fusionar con CI pendiente o rojo.
- No modificar arquitectura, PWA o runtime para un alta de idioma que encaje en el contrato actual.
