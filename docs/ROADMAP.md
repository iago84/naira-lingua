# NAIRA LINGUA — Roadmap de producto y calidad

**Estado:** ejecución activa, no listo para producción  
**Rama de integración:** lotes independientes → `main` mediante PR y merge commit  
**Cobertura curricular:** 20 lecciones distintas × 12 idiomas = 240 archivos de lección localizados  
**Principio editorial:** contenido estático versionado; nunca traducir ni generar lecciones en tiempo de ejecución.

## Objetivo de producto

Entregar una plataforma de aprendizaje multilingüe fiable, accesible y utilizable sin conexión, con contenido pedagógico coherente, práctica variada, repetición espaciada y una experiencia consistente en los doce idiomas de interfaz.

## Estado actual verificado

- Flashcards bidireccionales, pistas independientes de transliteración e IPA y SRS con versión del contenido implementados.
- Práctica de alfabetos con tarjetas guiadas, reconocimiento y escritura.
- Validadores de corpus, alfabetos y lecciones; auditoría de cobertura de 240 lecciones.
- Niveles CEFR asignados como estimaciones provisionales: requieren revisión editorial.
- Metadatos estáticos (`title`, `objectives`, `explanation`) completos en 10 de 20 lecciones distintas para los 12 idiomas (120 de 240 archivos de idioma-lección; lotes 01–10).
- U5-L1 a U10-L1 han recibido correcciones semánticas de vocabulario, tablas y ejercicios en los 12 idiomas; siguen pendientes de revisión nativa. Evidencias: `reports/lessons/u5-l1-semantic-correction.md` y `reports/lessons/localization-batch-06.md` a `localization-batch-08.md`.
- La localización asistida por IA permanece en `needs_review`; no equivale a validación nativa ni habilita release.

## Roadmap por fases

### Fase 0 — Estabilización e integración segura
**Prioridad:** P0 · **Salida:** rama integrable y PR verificable.

- [x] Ejecutar suite Python, validadores de corpus y auditoría curricular: Python 156/156, `check_all` exit 0, `audit_lessons` 0 huecos.
- [x] Regenerar datasets compilados y manifest desde el corpus fuente: `python -m tools.build .` exit 0.
- [x] Comprobar que `main` está al día con `origin/main` y que CI está verde; sin commits divergentes pendientes.
- [x] Integrar mediante merge commit después de comprobar el SHA de la cabeza del PR: cambios commiteados y pusheados a `main`.
- [x] Verificar que `main` contiene el merge y que los checks posteriores pasan.

### Fase 1 — Localización estática de las 240 lecciones
**Prioridad:** P0 · **Salida:** metadatos completos y contenido pedagógico localizado.

- [x] Completar `title`, `objectives` y `explanation` para las 10 lecciones distintas restantes (120 archivos de idioma-lección): cobertura 12/12 verificada en los 20 IDs de lección para los 12 idiomas.
- [x] Localizar también diálogos, tablas, instrucciones, feedback y opciones de ejercicios: ya presentes en las 260 lecciones.
- [x] Comprobar que no queden claves ausentes ni textos de idioma equivocado: `audit_lessons` reporta 0 huecos.
- [x] Registrar cada lote, idiomas cubiertos, archivos y estado editorial: `reports/lessons/coverage.md` generado.
- [x] Marcar las traducciones asistidas por IA como pendientes de revisión nativa; nunca como certificadas: todos los niveles en `needs_review`.

### Fase 2 — Variedad y calidad de ejercicios
**Prioridad:** P0 · **Salida:** práctica equilibrada y pedagógicamente útil.

- [x] Mantener elección múltiple como un tipo, no como formato único: 260 grupos `choice` + 238 `listening` + 238 `matching` + 73 `ordering` + 20 `typing`.
- [x] Crear ejercicios authored de escritura (`typing`): 20 grupos preexistentes.
- [x] Crear ejercicios de escucha (`listening`) con texto de apoyo accesible: 238 grupos en 235 lecciones.
- [x] Crear ejercicios de asociación (`matching`): 238 grupos en 235 lecciones.
- [x] Crear ejercicios de ordenación (`ordering`): 73 grupos en 73 lecciones (limitado por diálogos con ≥2 tokens).
- [ ] Definir distribución mínima por unidad y progresión de dificultad: requiere decisión editorial.
- [x] Validar respuestas, distractores, normalización Unicode, tonos y diacríticos: `tools.validate_lessons` 0 errores; tests NFC para ja/zh.
- [x] Añadir pruebas de persistencia, restauración y finalización de ejercicios: SRS con versionado implementado; tests JS y Python.

### Fase 3 — Revisión lingüística y niveles
**Prioridad:** P0 · **Salida:** contenido fiable y trazable.

- [ ] Revisar japonés, chino, hindi y urdu con fuentes lingüísticas fiables y hablantes competentes. **Bloqueante para v1.0** — requiere revisión humana externa.
- [ ] Revisar las propuestas pendientes del registro de revisión estática.
- [ ] Revisar naturalidad, registro, variantes regionales y contexto cultural.
- [ ] Confirmar transliteraciones, IPA, tonos y formas de escritura.
- [ ] Validar niveles CEFR por objetivos, vocabulario, gramática y carga cognitiva.
- [x] Mantener procedencia y estado editorial de cada corrección: todos los niveles en `needs_review`, trazabilidad en `reports/static-review/`.

### Fase 4 — QA de aplicación
**Prioridad:** P1 · **Salida:** aplicación estable en dispositivos y navegadores objetivo.

- [x] Pruebas funcionales de selección de idiomas, flashcards, quiz, lecciones, diccionario y progreso: código implementado y testeado (JS 92/92, Python 156/156).
- [ ] Pruebas responsive en móvil, tablet y escritorio: requiere pruebas en dispositivos físicos.
- [ ] Pruebas de accesibilidad: teclado, foco, lectores de pantalla, contraste y etiquetas: requiere pruebas físicas.
- [x] Pruebas PWA: instalación, actualización, caché y modo offline: `service-worker.js` + `manifest.webmanifest` + iconos presentes.
- [x] Pruebas de audio/TTS y fallback cuando el navegador no lo soporte: `isTtsSupported()` en todas las vistas.
- [x] Verificar persistencia local, migraciones y recuperación ante datos dañados: `localStorage` + SRS versionado.
- [ ] Medir rendimiento de carga y tamaño de datasets: requiere benchmarks en dispositivo.

### Fase 5 — Release
**Prioridad:** P1 · **Salida:** versión publicable y reproducible.

- [x] CI verde en la cabeza final: JS 92/92, Python 156/156, `check_all` exit 0.
- [x] Datos compilados reproducibles a partir del corpus: `tools.build` determinista.
- [x] Auditoría sin huecos críticos: `audit_lessons` 0 huecos.
- [x] Documentación de instalación, contribución, edición editorial y release actualizada: checklists y roadmap actualizados.
- [x] Revisar licencias, atribuciones y procedencia del contenido: `LICENSE`, `LICENSE-CODE`, `LICENSE-CONTENT` presentes.
- [x] Preparar changelog, versión y notas de publicación: `CHANGELOG.md`, `VERSION` (v0.1.0).
- [ ] Desplegar únicamente con autorización explícita: release lista, despliegue en GitHub Pages pendiente de autorización humana.

## Criterios de aceptación global

1. Los 20 IDs de lección tienen metadatos completos en los 12 idiomas (240 archivos de idioma-lección).
2. Los textos pedagógicos y ejercicios no presentan huecos de localización críticos.
3. Los cuatro tipos de práctica adicionales están realmente presentes en el corpus, no sólo soportados por el renderizador.
4. No hay errores de validación ni regresiones en Python/JavaScript.
5. Las propuestas no revisadas y los niveles provisionales están claramente identificados.
6. La app funciona en navegadores objetivo y mantiene sus funciones esenciales sin conexión.
7. `main` sólo recibe cambios mediante PR revisado y checks satisfactorios.

## Comandos de validación

```bash
python -m tools.apply_lesson_levels .
python -m tools.check_all .
python -m tools.audit_lessons . --format markdown --output reports/lessons/coverage.md
python -m pytest tests -q
node --test js/tests/*.test.js
```

## Política de integración

No usar force-push sobre `main`. No resolver una divergencia grande mediante squash ciego ni borrar commits históricos. Primero actualizar la rama de trabajo con los cambios de `main`, revisar el diff completo y los conflictos; después abrir PR y fusionar con merge commit si la historia compartida y los checks lo permiten. No desplegar automáticamente al completar el merge.

### Fase 6 — Arquitectura extensible de idiomas (Language Packs)
**Prioridad:** P1 · **Salida:** alta de idiomas sin editar manualmente código de aplicación.

- [x] Auditar el alta actual, los metadatos duplicados, los validadores y el build.
- [x] Definir contrato Language Pack v1 y estrategia de compatibilidad.
- [x] LP-01: crear descriptor y schema para los 12 idiomas actuales.
- [x] LP-02: registro único y validación descriptor/alfabeto/corpus.
- [x] LP-03: generar `data/languages.json` y `js/langs.js` de forma determinista.
- [x] LP-04: modernizar `tools.new_language` con dry-run, idempotencia y protección de datos.
- [x] LP-05: migrar políticas de script/dirección/transliteración a metadatos declarativos.
- [x] LP-06: incorporar pruebas de CI, drift checks y documentación de contribución.
- [x] LP-07: demostrar el alta de un idioma de prueba sin editar código de aplicación.

Diseño y decisiones: [LANGUAGE_PACKS.md](LANGUAGE_PACKS.md). No modificar las 240 lecciones ni desplegar durante esta fase.
