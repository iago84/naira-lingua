# NAIRA LINGUA 2.0 — Diseño de contenido estático y aprendizaje

**Estado:** aprobado por el propietario del proyecto el 28-11-2026  
**Repositorio:** `iago84/naira-lingua`  
**Base técnica observada:** `main`, plataforma vanilla JS + ES Modules, corpus JSONL/JSON, build Python y PWA estática.

## 1. Objetivo

Convertir NAIRA LINGUA en una plataforma de aprendizaje multilingüe cuyo contenido esté preparado, validado y versionado en el repositorio. La aplicación no dependerá de LM Studio, de un endpoint de modelos ni de IA en tiempo de ejecución. La generación y revisión de contenido se realizará durante el trabajo editorial y sus resultados se incorporarán como datos estáticos después de controles de calidad.

## 2. Estado actual conocido

- 12 idiomas: de, en, es, fr, gl, hi, it, ja, pt, sw, ur y zh.
- 2.035 conceptos por idioma según `data/manifest.json`.
- 20 lecciones por idioma según el manifiesto.
- Fuentes: `corpus/concepts.jsonl`, `corpus/languages/<lang>/terms.jsonl`, `corpus/languages/<lang>/lessons/*.json` y `corpus/alphabets/<lang>.json`.
- Compilación: `tools/build.py`, `tools/build_multilingual_content.py`; salida en `data/`.
- Flashcards: `js/pairs.js`, `js/views/study.js`; SRS y persistencia local: `js/store.js`.
- Lecciones: `js/views/lessons.js`, `tools/build_lessons.py`, `tools/validate_lessons.py`.
- Escrituras y lectura: `js/views/alphabet.js`, `js/core/reading.js`, `tools/validate_alphabets.py`.
- Ya existe una cola de revisión IA basada en endpoint OpenAI-compatible en `tools/ai_content_review.py`; contradice la decisión de eliminar LM Studio como dependencia del flujo editorial y debe retirarse del camino soportado.

## 3. Enfoques considerados

1. Traducción automática masiva sin etapas: rápida, pero eleva el riesgo de traducciones literales, falsos equivalentes y cambios incorrectos en escrituras complejas.
2. Traducción manual concepto a concepto sin automatización de calidad: más control, pero difícil de escalar y mantener coherencia en 12 idiomas.
3. **Enfoque híbrido estático por etapas (elegido):** propuestas lingüísticas y pedagógicas generadas durante el trabajo editorial, corpus versionado, controles automáticos deterministas, metadatos de revisión y tratamiento explícito de incertidumbre. No existe inferencia ni servicio de IA en runtime.

## 4. Objetivos

- Mantener los 12 idiomas y los IDs conceptuales compartidos.
- Separar significado, término escrito, escritura nativa, transliteración/romanización y pronunciación.
- Preparar lecciones progresivas con objetivos, explicación, diálogo, vocabulario, práctica, feedback y evaluación.
- Corregir el flujo de flashcards en ambas direcciones, con respuesta oculta, pistas separadas y SRS persistente.
- Incorporar práctica específica para sistemas de escritura, incluidos japonés, chino, hindi y urdu.
- Validar datos, interfaz, accesibilidad, funcionamiento offline y regresiones.

## 5. No objetivos

- No añadir backend, cuentas ni sincronización cloud en esta etapa.
- No depender de LM Studio, APIs de modelos ni servicios externos para traducir o ejecutar la aplicación.
- No afirmar certificación de hablantes nativos ni precisión fonética no verificada.
- No cambiar silenciosamente traducciones verificadas ni reescribir todo el corpus para limpiar avisos.
- No fusionar a `main` ni desplegar sin autorización explícita.

## 6. Reglas de contenido

Cada fila de término debe mantener su `concept` estable y distinguir `term`, `script`, `translit`, `ipa` y `review` conforme al esquema existente. Se añadirán campos de procedencia/revisión solo tras comprobar compatibilidad con los validadores y el build. Las variantes válidas se almacenarán explícitamente; no se aceptarán por fuzzy matching genérico.

Los estados editoriales distinguirán, como mínimo: `draft`, `needs_review` y `verified`. Una propuesta generada por el modelo no equivale a revisión nativa. Los datos dudosos no reemplazarán datos existentes verificados.

## 7. Flashcards y evaluación

- Dirección de estudio explícita: origen→destino o destino→origen.
- Anverso sin revelar respuesta; acción explícita para mostrarla.
- Escritura nativa como respuesta primaria cuando el objetivo sea aprender esa escritura.
- Transliteración, IPA/guía de lectura y TTS como ayudas independientes, configurables.
- Alternativas de respuesta curadas por idioma y concepto.
- Normalización Unicode NFC; no eliminar acentos, tonos ni diacríticos por defecto.
- Urdu y cualquier texto RTL deben conservar orden lógico y mostrarse con dirección adecuada.
- Grados de recuerdo inequívocos: de nuevo/difícil/bien/fácil, mapeados a la escala SRS interna.
- Persistencia local compatible con el namespace actual o migración explícita y reversible.
- La voz del navegador es TTS, no grabación nativa ni evaluación de pronunciación.

## 8. Lecciones y alfabetos

Las lecciones mantendrán IDs conceptuales neutrales al idioma. La secuencia debe respetar prerrequisitos: objetivos, explicación, ejemplos/diálogo, vocabulario y ejercicios con claves y feedback. Se auditará el contenido existente antes de regenerar o ampliar lecciones. No se generarán diálogos ficticios presentados como traducciones literales si el corpus no ofrece evidencia suficiente.

La práctica de escritura será específica por sistema: kana y combinaciones japonesas; caracteres, pinyin, iniciales/finales y tonos en chino; Devanagari y matras en hindi; escritura Urdu Nastaliq, RTL y formas contextuales. Chino no se describirá como alfabeto; japonés no se reducirá a un alfabeto único.

## 9. Arquitectura y compatibilidad

Conservar vanilla JS, ES Modules, Python y JSON. El corpus seguirá siendo fuente de verdad; `data/` será una salida determinista versionada. Mantener compatibilidad con los JSON por idioma y el paquete `multilingual-content.json`. El progreso seguirá local-first. Los cambios se harán incrementalmente y con tests antes del código.

## 10. Criterios de aceptación

- Ninguna dependencia de LM Studio/modelos en runtime ni en el flujo de build/publicación.
- 12 idiomas y concept IDs conservados; diferencias y huecos informados, no ocultos.
- Tests para flashcards bidireccionales, revelado, alternativas, Unicode NFC, diacríticos/tonos, RTL y persistencia SRS.
- Tests para estructura, prerrequisitos y claves de lecciones, y para metadatos de sistemas de escritura.
- Build y validadores reproducibles; datasets compilados sincronizados con el corpus.
- Suite JS, Python y validación integral sin regresiones.
- Auditoría responsive, teclado, lector de pantalla y PWA/offline.
- Ningún merge ni despliegue sin aprobación explícita.

## 11. Decisiones de implementación delegadas

El implementador puede dividir módulos grandes, añadir utilidades pequeñas y ajustar los esquemas si conserva compatibilidad y documenta migraciones. Los cambios editoriales deben ser trazables, conservadores y acompañados de pruebas. Si aparece una decisión que cambie el alcance, el formato de contenido o la política de revisión, se detendrá y se solicitará aprobación.
