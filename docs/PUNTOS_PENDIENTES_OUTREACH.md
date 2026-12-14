# naira·lingua — Puntos pendientes y solicitud de ayuda (outsourcing)

**Repositorio:** `https://github.com/iago84/naira-lingua`
**Estado:** v1.0.0 listo en `main`, CI verde (JS 92/92, Python 156/156, `check_all` exit 0)
**Despliegue:** GitHub Pages listo para activar (rama `main`, raíz del repo)
**Último commit:** `3a81cc5`

---

## ¿Qué es naira·lingua?

Plataforma web abierta para aprender cualquier idioma desde y hacia cualquier otro: flashcards, quiz, lecciones, diccionario y progreso. Es una web estática (vanilla JS, ES Modules), PWA instalable y offline. Código MIT, contenido CC-BY-SA.

**13 idiomas activos:** de, en, es, fr, gl, hi, it, ja, pt, ru, sw, ur, zh
**260 lecciones** (20 por idioma × 13), 2035 conceptos canónicos, 24.660 términos.

---

## Puntos pendientes que requieren intervención humana

Estos son los únicos bloqueos antes del release público. Si puedes ayudar con alguno, el esfuerzo es limitado y bien delimitado.

### 1. Revisión lingüística nativa (bloqueante para v1.0)

Necesitamos hablantes competentes (no necesariamente lingüistas profesionales) que revisen naturalidad, registro, variantes regionales y contexto cultural. El contenido está en `needs_review` (no verificado) porque las traducciones fueron asistidas por IA.

| Idioma | Qué revisar | Términos aprox. |
|--------|-------------|-----------------|
| **Japonés (ja)** | Naturalidad, kanji/kana, lectura, registro, transliteración, IPA | ~2.000 términos |
| **Chino simplificado (zh)** | Naturalidad, pinyin tonal, uso contextual, transliteración | ~2.000 términos |
| **Hindi (hi)** | Devanagari, matras, concordancia de género/número | ~2.000 términos |
| **Urdu (ur)** | Escritura RTL, formas contextuales, diacríticos | ~2.000 términos |
| **Francés, alemán, italiano, portugués, gallego, suajili, español, inglés** | Revisión final de naturalidad y registro | ~2.000 términos cada uno |

**Cómo ayudar:** Revisar los archivos JSON de lecciones en `corpus/languages/<idioma>/lessons/` y marcar los registros como `verified` o dejar notas en `reports/static-review/`. No requiere saber programar.

**Contacto sugerido:** Departamentos de lengua japonesa/china/hindi/urdu de universidades, profesorado de ELE/ESL, comunidades de idiomas.

---

### 2. Validación de niveles CEFR (bloqueante para v1.0)

Los 260 niveles CEFR (A1–C2) son estimaciones editoriales provisionales, no certificaciones. Necesitamos alguien con experiencia en enseñanza de idiomas que justifique cada nivel por objetivos, vocabulario, gramática y carga cognitiva.

**Contacto sugerido:** Profesores de idiomas con experiencia en CEFR, escuelas de idiomas, departamentos de lingüística aplicada.

---

### 3. Pruebas físicas en dispositivos (bloqueante para release)

El código está implementado y testeado (JS 92/92, Python 156/156), pero necesita validación en hardware real:

- **Móvil Android:** Responsive, instalación PWA, uso offline, teclado virtual
- **Tablet:** Diseño en pantallas medianas
- **Lectores de pantalla:** NVDA, JAWS, VoiceOver, TalkBack
- **Contraste y foco visible:** Accesibilidad WCAG
- **Audio/TTS:** Fallback cuando el navegador no soporta síntesis de voz

**Contacto sugerido:** Cualquier persona con un smartphone Android, tablet o lector de pantalla. Las pruebas toman 30–60 minutos.

---

## ¿Cómo puedo ayudar?

### Opción A: Revisión lingüística (1–3 horas por idioma)
Revisar términos y lecciones en JSON. Te enviamos los archivos y una guía de 1 página. No requiere conocimientos técnicos.

### Opción B: Validación CEFR (2–4 horas)
Revisar y justificar los niveles A1–C2 por lección. Te enviamos la tabla actual y criterios.

### Opción C: Pruebas en dispositivo (30–60 minutos)
Abrir la web en tu móvil/tablet, navegar por lecciones, flashcards, diccionario, y reportar qué falla. Te enviamos el enlace y una checklist de 10 preguntas.

### Opción D: Difusión
Compartir el proyecto con departamentos de idiomas, escuelas, o comunidades de aprendizaje de idiomas.

---

## Contacto

**Responsable:** Iago (iago84 / naira-studio.com)
**Repositorio:** https://github.com/iago84/naira-lingua
**Sitio actual:** https://iago84.github.io/naira-lingua/ (una vez activado Pages)

---

## Plantilla de email para universidades / departamentos

> Asunto: Colaboración naira·lingua — revisión nativa de [idioma] para plataforma de aprendizaje de código abierto
>
> Estimado/a [Nombre],
>
> Me pongo en contacto desde naira-studio.com. Hemos desarrollado naira·lingua, una plataforma de código abierto (MIT) para aprendizaje de idiomas any-to-any, con 13 idiomas activos y 260 lecciones.
>
> El contenido de [idioma] está actualmente en revisión pendiente (needs_review) porque fue preparado con asistencia de IA. Buscamos un hablante competente de [idioma] que revise naturalidad, registro y contexto cultural de unos 2.000 términos y lecciones. El esfuerzo es de 1–3 horas y no requiere conocimientos técnicos.
>
> ¿Sería posible coordinar una revisión puntual? Quedamos a su disposición para enviarle los materiales y una guía breve.
>
> Quedo a la espera,
> Iago

---

## Plantilla de email para pruebas de usuario

> Asunto: Prueba de usabilidad naira·lingua — 30 minutos en tu móvil
>
> Hola [Nombre],
>
> Hemos desarrollado naira·lingua, una web PWA para aprender idiomas (offline, instalable). Antes del lanzamiento público necesitamos validar que funcione bien en dispositivos reales.
>
> ¿Podrías dedicar 30–60 minutos a abrir la web en tu móvil/tablet, navegar por algunas lecciones y flashcards, y contarnos qué se ve mal o qué no funciona? Te enviamos el enlace y una checklist de 10 preguntas.
>
> No se necesita instalar nada: solo entrar a la URL y probar.
>
> Gracias,
> Iago
