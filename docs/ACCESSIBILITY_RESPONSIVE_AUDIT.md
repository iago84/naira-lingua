# Auditoría técnica — Responsive, accesibilidad y rendimiento

**Proyecto:** Naira·Lingua  
**Fecha:** 2026-12-14  
**Base revisada:** rama `main` antes de esta auditoría  
**Método:** inspección estática de HTML, CSS, JavaScript, vistas, PWA, manifest y workflow CI.

## Resumen ejecutivo

La aplicación tiene una base técnica razonable: web estática con Vanilla JS y ES Modules, vistas separadas, datos JSON compilados, carga diferida por idioma, persistencia local, PWA offline y CI con pruebas Node/Python.

La auditoría estática detecta deuda de accesibilidad de teclado y evidencia insuficiente de QA en dispositivos. No se ha ejecutado un navegador automatizado, Lighthouse, axe-core ni una prueba física en Android/iOS; por tanto, este documento no declara conformidad WCAG ni rendimiento medido.

## Hallazgos

| ID | Prioridad | Área | Hallazgo | Acción |
|---|---|---|---|---|
| A11Y-01 | P1 | Teclado | El CSS contiene 13 declaraciones `outline:none`; hay estilos de foco específicos, pero la cobertura no está centralizada. | Añadido baseline global `:focus-visible`. |
| A11Y-02 | P1 | Navegación | No existía enlace de salto al contenido principal. | Añadido enlace visible al recibir foco y destino principal enfocable. |
| A11Y-03 | P2 | Idioma | El selector de idioma de interfaz exponía etiqueta accesible en inglés en una interfaz inicial en español. | Etiqueta cambiada a «Idioma de la interfaz». |
| A11Y-04 | P1 | Movimiento | Había reglas parciales de movimiento reducido, no una política global para animaciones/transiciones. | Añadida reducción global respetando `prefers-reduced-motion`. |
| A11Y-05 | P1 | Lectores de pantalla | El contenedor principal era una región `aria-live` que puede anunciar reemplazos extensos de vistas completas. | Pendiente de prueba con NVDA/VoiceOver/TalkBack antes de cambiar el patrón de anuncios. |
| QA-01 | P1 | Responsive | Hay breakpoints 380, 480, 600, 640, 760 y 820 px; el CSS está distribuido en varios bloques. | Consolidar tras capturar pruebas en anchuras y orientaciones reales. |
| QA-02 | P1 | Interacción móvil | No hay evidencia automatizada de pruebas de menú, panel de voz, controles y formularios en viewport móvil. | Pendiente de Playwright o pruebas manuales guiadas. |
| PERF-01 | P1 | Rendimiento | Los JSON se cargan bajo demanda y se cachean en memoria durante la sesión. No hay mediciones de LCP, INP, CLS ni peso de transferencia. | Añadir Lighthouse CI y presupuestos de rendimiento en un incremento posterior. |
| PWA-01 | P2 | Offline | El service worker usa network-first para GET same-origin y cachea respuestas correctas. El shell no incluye todos los JSON; la primera visita offline no garantiza todos los contenidos. | Definir estrategia de precarga selectiva y validar recorridos offline. |
| QA-03 | P2 | Compatibilidad | No hay matriz de navegadores/dispositivos publicada ni pruebas visuales automatizadas. | Añadir matriz Android Chrome, iOS Safari, Firefox y escritorio Chromium/Firefox. |

## Cambios correctivos de esta iteración

- Enlace «Saltar al contenido» antes de la cabecera.
- `tabindex="-1"` en el elemento principal para permitir foco programático y destino del enlace.
- Etiqueta accesible del selector de idioma en español.
- Indicador global de foco visible para navegación por teclado.
- Respeto global de `prefers-reduced-motion`.
- Tests Node de regresión para estos requisitos.

## Matriz de QA propuesta

| Dispositivo/viewport | Orientación | Pruebas |
|---|---|---|
| 360 × 800 | Vertical | Menú, selector de idioma, tarjetas, quiz, scroll horizontal |
| 390 × 844 | Vertical | Navegación completa, voz, controles táctiles |
| 430 × 932 | Vertical | Lecciones, tablas, diccionario y progreso |
| 768 × 1024 | Vertical/horizontal | Tablet, menú y columnas |
| 1024 × 768 | Horizontal | Cabecera, tarjetas y contenido |
| 1366 × 768 | Escritorio | Navegación completa, teclado y foco |

## Plan de ejecución

1. **Incremento A — Accesibilidad base:** enlace de salto, foco, etiquetas, movimiento reducido. (Esta PR)
2. **Incremento B — Responsive funcional:** pruebas automatizadas de menú, formularios, tarjetas y vistas en viewports.
3. **Incremento C — Rendimiento:** Lighthouse, Core Web Vitals, peso de recursos y presupuestos.
4. **Incremento D — PWA/offline:** primera visita, actualización de caché, navegación sin red y recuperación.
5. **Incremento E — QA manual:** TalkBack/VoiceOver/NVDA, zoom 200%, contraste y dispositivos reales.

## Criterios de aceptación

- [ ] No hay scroll horizontal no intencionado a 360 px.
- [ ] Todas las funciones se pueden operar con teclado.
- [ ] El foco es visible y no queda oculto por la cabecera sticky.
- [ ] Lectores de pantalla anuncian cambios sin leer páginas completas de forma intrusiva.
- [ ] Controles táctiles con tamaño y separación adecuados.
- [ ] No hay errores de consola ni peticiones fallidas en recorridos principales.
- [ ] Lighthouse y pruebas de accesibilidad ejecutadas y resultados archivados.
- [ ] Recorridos offline verificados después de una primera carga online.

## Limitaciones

Esta auditoría es estática y no sustituye pruebas de navegador ni evaluación WCAG por una persona experta. Los problemas pendientes están marcados como pendientes, no como aprobados.


## Resultados de QA automatizado — 2026-12-14

La primera ejecución de Playwright reveló problemas reales, no falsos positivos:

- Selector del menú en la prueba: el nombre accesible cambia de «Abrir menú» a «Cerrar menú». Se corrigió el test para localizar el control por ID estable.
- Contraste: axe detectó texto secundario con contraste insuficiente en el tema claro. Se oscureció el color `--muted` y se ajustó el acento del tema claro para mantener contraste suficiente con texto blanco.

Tras las correcciones, el workflow completo terminó correctamente:

- Playwright + axe: **success**.
- Pruebas JavaScript existentes: **success**.
- Pruebas Python existentes: **success**.
- Registro de idiomas y validación del corpus: **success**.
- Matriz responsive: 360, 390, 430, 768, 1024 y 1366 px.
- Menú móvil, Escape, navegación de escritorio y enlace de salto: **success**.
- axe-core en portada y página corporativa: sin infracciones de impacto crítico o grave.

**Alcance:** el criterio automatizado bloquea infracciones críticas y graves. Las infracciones moderadas e información siguen necesitando revisión; el resultado no constituye una certificación WCAG.

## Ejecución local

Requisitos: Node.js 20+, Python 3.13+.

```bash
npm install --no-save --no-package-lock @playwright/test@1.56.1 @axe-core/playwright@4.10.2
npx playwright install chromium
npx playwright test
```

El informe HTML se genera en `playwright-report/`; capturas y trazas de fallos se guardan en `test-results/`.

## Próximo bloque

- Pruebas manuales con TalkBack, VoiceOver y NVDA.
- Zoom al 200 % y comprobación de reflow.
- Lighthouse y Core Web Vitals.
- Primera visita offline y recuperación tras pérdida de conexión.
