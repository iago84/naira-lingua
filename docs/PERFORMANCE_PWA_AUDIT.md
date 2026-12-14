# Performance, Core Web Vitals y PWA

## Objetivo

Medir la experiencia real de carga y proteger el funcionamiento offline mediante comprobaciones automatizadas. Las puntuaciones Lighthouse son señales de laboratorio, no sustituyen datos de usuarios reales (CrUX/RUM).

## Lighthouse CI

El workflow analiza la portada y la página corporativa con Lighthouse CI en escritorio.

- Rendimiento: aviso si la puntuación baja de 0,75.
- Accesibilidad: error si baja de 0,90.
- Buenas prácticas y SEO: aviso si bajan de 0,90.
- Peso total de recursos: aviso por encima de 2,5 MB.
- Peticiones: aviso por encima de 80.

Las métricas Core Web Vitals (LCP, CLS e INP) se revisan como métricas individuales cuando estén disponibles. INP es una métrica de campo y no debe interpretarse como validada por una sola ejecución Lighthouse.

## PWA offline

Playwright realiza una primera visita online, espera a que el Service Worker controle la pestaña, simula pérdida de conexión y recarga la portada. Comprueba que el shell principal sigue visible.

Esta prueba valida la disponibilidad del shell después de una primera carga. No certifica que todos los corpus, lecciones o recursos opcionales estén descargados para uso offline.

## Datos y carga diferida

El corpus fuente ocupa aproximadamente 16,3 MB. El dataset compilado contiene recursos separados por idioma; el fichero multilingüe agregado ronda 14,5 MB. El cliente expone una carga específica para ese recurso, y no debe precargarse globalmente en la portada. Las peticiones se almacenan en caché bajo demanda.

No se deben dividir ni comprimir corpus sin modificar y validar también el pipeline `tools.build` y los consumidores de datos.

## Ejecución local

```bash
npm install --no-save --no-package-lock @playwright/test@1.56.1 @axe-core/playwright@4.10.2 @lhci/cli@0.15.1
npx playwright install chromium
npx playwright test
npx lhci autorun
```

Los informes Lighthouse se publican como artefactos de CI; Playwright conserva el informe HTML, capturas y trazas de fallos.
