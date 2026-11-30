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

- [ ] Corregir y volver a ejecutar los cinco fallos JavaScript observados en CI.
- [ ] Ejecutar suite Python, validadores de corpus y auditoría curricular.
- [ ] Regenerar datasets compilados y manifest desde el corpus fuente.
- [ ] Revisar los cuatro commits de divergencia de `main`; resolver conflictos preservando cambios de ambas ramas.
- [ ] Abrir PR con comparación revisada, checks verdes y resumen de riesgos.
- [ ] Integrar mediante merge commit después de comprobar el SHA de la cabeza del PR.
- [ ] Verificar que `main` contiene el merge y que los checks posteriores pasan.

### Fase 1 — Localización estática de las 240 lecciones
**Prioridad:** P0 · **Salida:** metadatos completos y contenido pedagógico localizado.

- [ ] Completar `title`, `objectives` y `explanation` para las 10 lecciones distintas restantes (120 archivos de idioma-lección).
- [ ] Localizar también diálogos, tablas, instrucciones, feedback y opciones de ejercicios.
- [ ] Comprobar que no queden claves ausentes ni textos de idioma equivocado.
- [ ] Registrar cada lote, idiomas cubiertos, archivos y estado editorial.
- [ ] Marcar las traducciones asistidas por IA como pendientes de revisión nativa; nunca como certificadas.

### Fase 2 — Variedad y calidad de ejercicios
**Prioridad:** P0 · **Salida:** práctica equilibrada y pedagógicamente útil.

- [ ] Mantener elección múltiple como un tipo, no como formato único.
- [ ] Crear ejercicios authored de escritura (`typing`).
- [ ] Crear ejercicios de escucha (`listening`) con texto de apoyo accesible.
- [ ] Crear ejercicios de asociación (`matching`).
- [ ] Crear ejercicios de ordenación (`ordering`).
- [ ] Definir distribución mínima por unidad y progresión de dificultad.
- [ ] Validar respuestas, distractores, normalización Unicode, tonos y diacríticos.
- [ ] Añadir pruebas de persistencia, restauración y finalización de ejercicios.

### Fase 3 — Revisión lingüística y niveles
**Prioridad:** P0 · **Salida:** contenido fiable y trazable.

- [ ] Revisar japonés, chino, hindi y urdu con fuentes lingüísticas fiables y hablantes competentes.
- [ ] Revisar las propuestas pendientes del registro de revisión estática.
- [ ] Revisar naturalidad, registro, variantes regionales y contexto cultural.
- [ ] Confirmar transliteraciones, IPA, tonos y formas de escritura.
- [ ] Validar niveles CEFR por objetivos, vocabulario, gramática y carga cognitiva.
- [ ] Mantener procedencia y estado editorial de cada corrección.

### Fase 4 — QA de aplicación
**Prioridad:** P1 · **Salida:** aplicación estable en dispositivos y navegadores objetivo.

- [ ] Pruebas funcionales de selección de idiomas, flashcards, quiz, lecciones, diccionario y progreso.
- [ ] Pruebas responsive en móvil, tablet y escritorio.
- [ ] Pruebas de accesibilidad: teclado, foco, lectores de pantalla, contraste y etiquetas.
- [ ] Pruebas PWA: instalación, actualización, caché y modo offline.
- [ ] Pruebas de audio/TTS y fallback cuando el navegador no lo soporte.
- [ ] Verificar persistencia local, migraciones y recuperación ante datos dañados.
- [ ] Medir rendimiento de carga y tamaño de datasets.

### Fase 5 — Release
**Prioridad:** P1 · **Salida:** versión publicable y reproducible.

- [ ] CI verde en la cabeza final.
- [ ] Datos compilados reproducibles a partir del corpus.
- [ ] Auditoría sin huecos críticos.
- [ ] Documentación de instalación, contribución, edición editorial y release actualizada.
- [ ] Revisar licencias, atribuciones y procedencia del contenido.
- [ ] Preparar changelog, versión y notas de publicación.
- [ ] Desplegar únicamente con autorización explícita.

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
- [ ] LP-05: migrar políticas de script/dirección/transliteración a metadatos declarativos.
- [ ] LP-06: incorporar pruebas de CI, drift checks y documentación de contribución.
- [ ] LP-07: demostrar el alta de un idioma de prueba sin editar código de aplicación.

Diseño y decisiones: [LANGUAGE_PACKS.md](LANGUAGE_PACKS.md). No modificar las 240 lecciones ni desplegar durante esta fase.
