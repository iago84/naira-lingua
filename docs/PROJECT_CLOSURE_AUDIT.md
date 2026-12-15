# NAIRA LINGUA — Auditoría de cierre y mantenimiento

**Fecha:** 2026-12-15  
**Base auditada:** `main`, `d812c5a238bfe3efddcc07bc1f529e4cc290df03` (antes de este cierre documental).  
**Política aprobada:** Zero Cost estricto.  
**Objetivo:** estabilizar y mantener; no añadir mejoras sin necesidad demostrada.

## 1. Decisión de cierre

NAIRA LINGUA queda en **mantenimiento estable**, preparada para recibir nuevos corpus e idiomas mediante el flujo editorial existente. No se considera necesario incorporar backend, servicios cloud, bases de datos gestionadas, APIs de pago ni infraestructura adicional.

El cierre se refiere a la etapa de estabilización técnica, no al fin del desarrollo de contenido. La integración de nuevos idiomas seguirá siendo una actividad editorial controlada y separada de la arquitectura de la aplicación.

## 2. Política técnica Zero Cost

- Publicación estática mediante GitHub Pages.
- Código, corpus y datos compilados versionados en Git.
- JavaScript nativo y módulos ES; compilación editorial local.
- Progreso y preferencias en almacenamiento del navegador, con exportación/importación local.
- Service Worker y Cache Storage para la PWA y paquetes de idioma seleccionados por el usuario.
- GitHub Actions estándar para CI y generación de datos, dentro de las condiciones gratuitas aplicables al repositorio público.
- Sin dependencias obligatorias de proveedores externos ni costes por uso.
- No introducir cuentas, telemetría, sincronización remota ni backend como requisito del producto.

Cualquier futura propuesta que implique gasto, servicio externo o credenciales debe quedar fuera del alcance por defecto y requerir una decisión explícita independiente.

## 3. Auditoría del app shell y manifiesto

Se inspeccionó el árbol Git completo de `main` y se contrastó con `service-worker.js` y `manifest.webmanifest`.

- Los 27 recursos declarados en `SHELL` existen en el repositorio; `./` representa la raíz del sitio.
- Los iconos declarados en el manifiesto (PNG de 192/512 y SVG) existen.
- `support.html` no forma parte del shell offline. La página de soporte y destinos externos no se consideran parte del flujo de estudio offline.
- Los datos lingüísticos no se precargan todos al instalar la PWA. La disponibilidad offline depende del paquete de idioma que el usuario haya descargado.
- El Service Worker mantiene el fallback de navegación y conserva las cachés de paquetes de idioma durante la activación.

**Resultado:** no se detectó un recurso ausente en el shell ni en los iconos declarados. No se amplía la lista de recursos ni se añade precarga global de idiomas.

## 4. Auditoría de paquetes offline

La implementación actual usa una caché aislada por idioma con versión `v1`. Cada paquete incluye manifiesto, conceptos, alfabetos, términos y lecciones. El usuario elige cuándo descargar y cuándo eliminar cada idioma.

La prueba E2E existente `e2e/offline-packs.spec.js` verifica:
1. Acceso a la pantalla de gestión de datos.
2. Descarga del paquete inglés.
3. Presencia de los recursos compartidos y específicos.
4. Lectura de vocabulario con la red desactivada.
5. Eliminación de la caché del paquete.

Se añade una prueba unitaria determinista para verificar que un fallo HTTP durante la descarga restaura las respuestas anteriores y elimina los recursos parciales nuevos. También se comprueba que un código de idioma inválido se rechaza antes de abrir la caché.

**Límite:** estas pruebas no simulan una cuota real agotada del navegador ni sustituyen pruebas manuales en dispositivos físicos. No se declara soporte offline universal ni para todas las rutas y combinaciones de idiomas.

## 5. Integridad del progreso

El progreso permanece separado de Cache Storage. Descargar, volver a descargar o eliminar un paquete de idioma no debe modificar el progreso local. La exportación/importación JSON y las funciones de recuperación existentes siguen siendo el mecanismo de copia y recuperación del usuario.

No se migra a IndexedDB: no existe una medición que demuestre que localStorage sea insuficiente para el alcance actual.

## 6. CI y almacenamiento de artefactos

CI ejecuta Playwright/axe, Lighthouse CI, pruebas JavaScript, pruebas Python y validación del corpus. La auditoría encontró 183 artefactos retenidos en Actions en el momento de la consulta.

Para evitar guardar informes de ejecuciones correctas de forma rutinaria:
- Lighthouse CI guarda sus informes en el directorio local del runner; no los sube a almacenamiento público temporal de terceros.
- Los informes Playwright y Lighthouse se adjuntan a GitHub Actions solo cuando falla el workflow.
- La retención de esos informes se limita a 7 días.
- Los logs y resultados de ejecución siguen disponibles en GitHub Actions según la política de GitHub.

Los runners estándar y los límites gratuitos de GitHub siguen sujetos a las condiciones vigentes del plan y del repositorio. No se promete uso ilimitado fuera de esas condiciones.

## 7. PR de la línea LING-106.5

- PR #76 (`LING-106.5`): planificación adicional de resiliencia y ciclo de vida. No es necesaria para mantener la implementación actual y convertiría una lista de mejoras futuras en trabajo obligatorio.
- PR #77 (`LING-106.5a`): estimación de cuota y solicitud manual de persistencia. No introduce servicios de pago, pero añade interfaz y mantenimiento sin que exista un problema de cuota reproducido ni una necesidad funcional demostrada.

**Decisión:** cerrar ambos PR sin fusionarlos bajo la política Zero Cost estricto y mantenimiento. Se conserva el comportamiento actual y se incorpora la prueba específica de rollback. No iniciar LING-106.5b, 106.5c, 106.5d ni 106.5e salvo que aparezca un defecto reproducible o una necesidad real.

## 8. Límites y comprobaciones futuras

No se ha realizado en esta auditoría una prueba física en iOS/Safari o Android/Chrome, una simulación de cuota real agotada ni una certificación WCAG. Tampoco se afirma que todas las rutas funcionen offline sin descargar previamente los idiomas necesarios.

Estas comprobaciones no bloquean el cierre de la etapa de estabilización. Solo deben reabrirse si:
- aparece un fallo reproducible en producción;
- se cambia el ciclo de vida del Service Worker o el formato de los paquetes;
- se introduce un cambio de almacenamiento del progreso;
- una nueva funcionalidad requiere explícitamente ampliar el soporte offline.

## 9. Criterio de mantenimiento y nuevos idiomas

Para incorporar un idioma nuevo:
1. Añadir o actualizar el corpus y sus metadatos siguiendo el registro de idiomas.
2. Ejecutar localmente la compilación y validación del corpus.
3. Revisar transliteración, alfabetos, términos y lecciones.
4. Ejecutar CI completo y revisar el diff de los datos generados.
5. Fusionar únicamente con validaciones correctas.

No es necesario cambiar hosting, añadir infraestructura, migrar la base de datos ni alterar la PWA para cada idioma que encaje en el esquema actual.

## 10. Estado final esperado

- [x] Política Zero Cost estricto definida.
- [x] Arquitectura estática/local-first mantenida.
- [x] Recursos del shell e iconos contrastados con el árbol del repositorio.
- [x] Flujo selectivo de paquetes offline y su prueba E2E documentados.
- [x] Laguna de rollback cubierta con prueba unitaria.
- [x] PR no esenciales identificados para cierre sin merge.
- [x] Retención de artefactos CI reducida.
- [ ] CI verde sobre el commit final de cierre.

**Conclusión:** NAIRA LINGUA queda congelado funcionalmente en su alcance actual y pasa a mantenimiento. El crecimiento previsto es editorial: nuevos idiomas y contenido, no nuevas capas de infraestructura.
