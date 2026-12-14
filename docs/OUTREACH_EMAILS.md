# naira·lingua — Plantillas de outreach para revisión lingüística

**Repositorio:** `https://github.com/iago84/naira-lingua`
**Sitio:** `https://iago84.github.io/naira-lingua/`
**Idiomas que necesitan revisión nativa:** ja, zh, hi, ur (bloqueantes para v1.0)
**Otros idiomas para revisión final:** de, en, es, fr, gl, hi, it, pt, ru, sw, ur, zh

---

## 1. Email para universidades / departamentos de idiomas

**Asunto:** Colaboración naira·lingua — revisión nativa de [IDIOMA] para plataforma de aprendizaje de código abierto

**Para:** Departamento de [Idioma], [Universidad]

**Cuerpo:**

```
Estimado/a [Nombre o "Responsable del Departamento de Idiomas"],

Me pongo en contacto desde naira-studio.com. Hemos desarrollado naira·lingua,
una plataforma de código abierto (licencia MIT) para el aprendizaje de
idiomas "de cualquier idioma a cualquier otro", con flashcards, lecciones,
quiz, diccionario y progreso. Es una web estática, PWA instalable y
funciona sin conexión.

Sitio: https://iago84.github.io/naira-lingua/
Repositorio: https://github.com/iago84/naira-lingua

El contenido de [IDIOMA] está actualmente marcado como "pendiente de revisión"
(needs_review) porque fue preparado con asistencia de IA. Buscamos un
hablante competente de [IDIOMA] que revise la naturalidad, el registro,
las variantes regionales y el contexto cultural de aproximadamente
2.000 términos y 20 lecciones.

El esfuerzo estimado es de 1 a 3 horas y no requiere conocimientos técnicos.
Le enviaríamos:
1. Una lista de términos con propuestas de traducción y transliteración
2. Los archivos JSON de las lecciones para ver el contexto
3. Un formulario sencillo para marcar qué revisar y qué cambiar

¿Sería posible coordinar una revisión puntual? Quedamos a su disposición
para enviarle los materiales y una guía breve de 1 página.

Quedo a la espera,

Iago
naira-studio.com
```

---

## 2. Email para revisores individuales (profesores, traductores, hablantes nativos)

**Asunto:** Revisión lingüística de [IDIOMA] en naira·lingua — 1-3 horas, código abierto

**Cuerpo:**

```
Hola [Nombre],

Te escribo sobre naira·lingua, una plataforma abierta para aprender idiomas
(de cualquier par a cualquier par). El contenido de [IDIOMA] está listo
técnicamente pero necesita revisión de un hablante nativo para certificar
que suena natural y es culturalmente adecuado.

¿Te interesaría dedicar 1-3 horas a revisar ~2.000 términos y 20 lecciones
de [IDIOMA]? Te enviamos todo en formato sencillo (JSON + lista de términos)
y un formulario web para anotar tus correcciones. No se requiere programar.

Sitio: https://iago84.github.io/naira-lingua/
Repositorio: https://github.com/iago84/naira-lingua

Gracias por tu tiempo,

Iago
```

---

## 3. Formulario para revisores (HTML sencillo)

El siguiente formulario puede publicarse como una página HTML estática o
usarse como plantilla para Google Forms. Los revisores lo rellenan y las
respuestas se envían por correo o se recopilan en una hoja de cálculo.

Guardar como `docs/reviewer-form.html`:

```html
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>naira·lingua — Formulario de revisión lingüística</title>
  <style>
    body{font-family:system-ui,Segoe UI,Roboto,sans-serif;line-height:1.6;max-width:720px;margin:2rem auto;padding:0 1rem;color:#2e2a22}
    h1{font-family:Georgia,serif;color:#b06a2c}
    .card{border:1px solid #e6ddc8;border-radius:10px;padding:1.5rem;margin:1rem 0;background:#fffdf8}
    label{display:block;margin:.75rem 0 .25rem;font-weight:600}
    input,select,textarea{width:100%;padding:.5rem;border:1px solid #e6ddc8;border-radius:6px;font:inherit}
    .term-row{border:1px solid #e6ddc8;padding:.75rem;margin:.5rem 0;border-radius:8px;background:#faf6ee}
    .term-concept{font-family:monospace;font-size:.85em;color:#8a7a55}
    .term-original{font-weight:600}
    .term-proposal{color:#b06a2c}
    .btn{background:#b06a2c;color:#fff;border:none;padding:.75rem 1.5rem;border-radius:6px;font:600 1rem system-ui;cursor:pointer}
    .btn:hover{background:#a05a20}
    .muted{color:#8a7a55;font-size:.9em}
  </style>
</head>
<body>
  <h1>naira·lingua — Revisión lingüística</h1>
  <p class="muted">Gracias por revisar el contenido de <strong>[IDIOMA]</strong>. Marca cada término como <em>aprobado</em>, <em>necesita cambios</em> o <em>no aplica</em>, y deja tus observaciones.</p>

  <form id="reviewForm">
    <div class="card">
      <label>Tu nombre o correo (opcional)</label>
      <input type="text" name="reviewer" placeholder="tu@correo.com o nombre">
    </div>

    <div class="card">
      <label>Idioma revisado</label>
      <select name="language" required>
        <option value="ja">Japonés</option>
        <option value="zh">Chino simplificado</option>
        <option value="hi">Hindi</option>
        <option value="ur">Urdu</option>
        <option value="other">Otro</option>
      </select>
    </div>

    <!-- Ejemplo de un término (se repetiría para cada término del lote) -->
    <div class="term-row">
      <div class="term-concept">Concepto: c:saludos-y-expresiones.hola</div>
      <div><span class="term-original">Español:</span> hola</div>
      <div><span class="term-proposal">Propuesta [IDIOMA]:</span> こんにちは</div>
      <div><span class="term-proposal">Translit:</span> konnichiwa</div>
      <label>Estado</span></label>
      <select name="term_c_saludos-y-expresiones_hola">
        <option value="approved">Aprobado (suena natural)</option>
        <option value="needs_changes">Necesita cambios</option>
        <option value="not_applicable">No aplica</option>
      </select>
      <label>Tu corrección o nota</label>
      <textarea name="note_c_saludos-y-expresiones_hola" rows="2" placeholder="Escribe aquí el término correcto si es diferente..."></textarea>
    </div>

    <div class="card">
      <label>Observaciones generales</label>
      <textarea name="generalNotes" rows="4" placeholder="Comentarios sobre naturalidad, registro, variantes regionales..."></textarea>
    </div>

    <p class="muted">Total de términos revisados: <span id="termCount">0</span> de N</p>
    <button type="submit" class="btn">Enviar revisión</button>
  </form>

  <script>
    document.getElementById('reviewForm').addEventListener('submit',function(e){
      e.preventDefault();
      const data=new FormData(this);
      const body=Object.fromEntries(data);
      // En un entorno real, esto se enviaría a un endpoint o se descargaría como JSON
      const blob=new Blob([JSON.stringify(body,null,2)],{type:'application/json'});
      const url=URL.createObjectURL(blob);
      const a=document.createElement('a');a.href=url;a.download='revision-naira-lingua-[IDIOMA].json';a.click();
      alert('Revisión lista para descargar. Envía el archivo a iago@naira-studio.com');
    });
    document.getElementById('termCount').textContent=document.querySelectorAll('.term-row').length;
  </script>
</body>
</html>
```

---

## 4. Datos para compartir con revisores

Para cada idioma, enviar:

| Archivo | Qué contiene | Ruta en el repo |
|---------|-------------|-----------------|
| `terms.jsonl` | Todos los términos con propuestas de traducción y transliteración | `corpus/languages/[IDIOMA]/terms.jsonl` |
| `lessons/*.json` | Lecciones con diálogos, tablas y ejercicios | `corpus/languages/[IDIOMA]/lessons/` |
| `language.json` | Metadatos del idioma (alfabeto, dirección, escritura) | `corpus/languages/[IDIOMA]/language.json` |
| Guía de revisión | Instrucciones de 1 página | `docs/REVIEWER_GUIDE.md` (por crear) |

---

## 5. Flujo de trabajo con el revisor

1. **Tú envías** el email + archivos JSON + enlace al formulario HTML
2. **El revisor** descarga el formulario, rellena sus correcciones y genera un JSON
3. **Tú recibes** el JSON y aplicas los cambios al corpus (o se los pides a GPT para que los aplique)
4. **Tú commiteas** los cambios verificados a `main` (cambiando `needs_review` → `verified`)

---

## 7. Resultados del estimador automático de niveles CEFR

El agente `tools/cefr_estimator.py` analizó las 260 lecciones y generó un reporte en `reports/cefr_estimation.json`. A continuación, el resumen por idioma de diferencias entre el nivel actual y el nivel estimado:

| Idioma | Estimado (A1/A2/B1/…) | Actual | Diferencias | Prioridad revisión |
|--------|----------------------|--------|-------------|-------------------|
| de | A1:8, A2:12 | A1:16, A2:3, B1:1 | 11/20 | Media |
| en | A1:12, A2:8 | A1:16, A2:3, B1:1 | 7/20 | **Revisor disponible** |
| es | A1:7, A2:13 | A1:16, A2:3, B1:1 | 10/20 | Media |
| fr | A1:10, A2:10 | A1:16, A2:3, B1:1 | 9/20 | **Revisor disponible** |
| gl | A1:9, A2:11 | A1:16, A2:3, B1:1 | 8/20 | Media |
| hi | A1:13, A2:7 | A1:16, A2:3, B1:1 | 6/20 | **Revisor disponible** |
| it | A1:3, A2:17 | A1:16, A2:3, B1:1 | 14/20 | Alta |
| ja | A1:20 | A1:16, A2:3, B1:1 | 4/20 | **Bloqueante** |
| pt | A1:7, A2:13 | A1:16, A2:3, B1:1 | 10/20 | Media |
| ru | A1:2, A2:18 | A1:16, A2:3, B1:1 | 15/20 | Alta |
| sw | A1:14, A2:6 | A1:16, A2:3, B1:1 | 7/20 | Media |
| ur | A1:17, A2:3 | A1:16, A2:3, B1:1 | 2/20 | **Bloqueante** |
| zh | A1:20 | A1:16, A2:3, B1:1 | 4/20 | **Bloqueante** |

**Idiomas bloqueantes para v1.0 (sin revisor nativo disponible):** ja, zh, ur
**Idiomas con revisor disponible:** en, fr, hi
**Idiomas pendiente de asignar:** de, es, gl, it, pt, ru, sw

El reporte completo con confianza y factores por lección está en: `reports/cefr_estimation.json`

**Cómo usar este reporte:**
1. El estimador da una confianza baja (0.50) porque cada lección tiene poco texto. **No es una verdad absoluta, es una pista para priorizar.**
2. Los niveles "diferentes" son candidatos a revisión. El revisor humano confirma o corrige.
3. Para cada lección marcada como diferente, el revisor lee el diálogo y las tablas en el idioma objetivo y decide si el nivel CEFR es correcto.

---

## 8. ¿A quién contactar?

| Tipo | Ejemplos |
|------|----------|
| Universidades | Departamentos de Lengua Japonesa, Chino, Hindi, Urdu |
| Escuelas de idiomas | Profesorado de ELE/ESL con experiencia en CEFR |
| Comunidades | Foros de aprendizaje de idiomas, grupos de intercambio |
| Plataformas | ProZ.com, TranslatorsCafe, Upwork (buscar "native speaker review") |

---


## 7. Plantilla para Google Forms (alternativa al HTML)

Si prefieres Google Forms, crear un formulario con estos campos:

1. Nombre / Correo (opcional)
2. Idioma revisado (selección múltiple: ja, zh, hi, ur, otro)
3. Para cada término: Concepto, Original, Propuesta, Estado (Aprobado / Necesita cambios / No aplica), Nota de corrección
4. Observaciones generales (texto largo)
5. Confirmo que soy hablante competente de [idioma] (casilla de verificación)

El formulario se puede compartir por enlace y las respuestas se recopilan en una hoja de cálculo de Google.
