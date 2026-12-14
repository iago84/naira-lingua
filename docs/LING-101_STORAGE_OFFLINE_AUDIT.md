# LING-101 — Auditoría de almacenamiento y ciclo offline

**Fecha:** 2026-12-14  
**Base auditada:** `main`, commit `21527129616f82eab2c6a2f3d29ef5e2d76d4491`.  
**Método:** revisión estática de código, pruebas y tamaños del árbol Git. No se afirma medición real de cuota ni prueba manual multidispositivo.

## 1. Decisión ejecutiva

**No migrar todavía a IndexedDB.** El estado de aprendizaje está en localStorage y no hay mediciones que demuestren que su tamaño, cuota o latencia sean insuficientes. Los grandes ficheros lingüísticos son contenido estático, no el estado de progreso del usuario. Migrar ahora añadiría complejidad y riesgo sin una necesidad demostrada.

Antes de ampliar funcionalidades hay que corregir la recuperación de datos, proteger todos los accesos al almacenamiento y ampliar la validación offline más allá de la portada.

## 2. Inventario técnico

### Progreso local — `js/store.js`

- Namespace: `naira-lingua:progress:v1`.
- Modelo: preferencias UI, último par lingüístico y mapa de pares.
- Por par: `known`, `review`, contadores `correct`/`wrong`, `schedules` y `lessons`.
- Serialización JSON síncrona sobre localStorage.
- `defaultStorage()` prueba localStorage y cae a `memoryStorage()` si falla.
- `readAll()` reconstruye defaults y normaliza estructuras internas.
- `readAll()` captura cualquier excepción y devuelve estado vacío.

**Hallazgo S-01 — alto:** un JSON corrupto se convierte silenciosamente en estado vacío. Una escritura posterior puede sobrescribir el contenido dañado. No existe aviso, copia recuperable ni exportación/importación en el store.

**S-02 — medio:** cada operación lee, parsea y serializa el documento completo; no hay medición del coste con historiales grandes.

**S-03 — medio:** las respuestas de lecciones y horarios SRS se acumulan sin política de retención/compactación ni medición del tamaño.

**S-04 — medio:** no hay coordinación explícita entre pestañas; dos snapshots concurrentes pueden provocar pérdida de la última escritura.

**S-05 — medio:** se usa `structuredClone()`, pero no se define matriz de navegadores mínimos.

### Acceso fuera del adaptador — `js/main.js`

La inicialización del tema ejecuta directamente `localStorage.getItem("naira-lingua-theme")`, fuera de `defaultStorage()` y sin try/catch. Un navegador que deniegue localStorage puede lanzar una excepción durante la inicialización, aunque el store tenga fallback a memoria.

**S-06 — alto:** centralizar la preferencia de tema o proteger su acceso.

### Caché de datos — `js/data.js`

`createDataSource()` usa un `Map` de promesas por URL: deduplica solicitudes durante la vida de la página y elimina la entrada si falla, permitiendo reintento. No es persistente entre recargas; esa persistencia depende de HTTP Cache/Service Worker.

### Service Worker — `service-worker.js`

- Cache versionada: `naira-lingua-v3`.
- Instalación con `cache.addAll(SHELL)`; un recurso fallido puede hacer fallar la instalación completa.
- Activación elimina cachés con nombre distinto y reclama clientes.
- GET same-origin usa network-first y guarda respuestas correctas no opacas.
- Sin red, usa respuesta cacheada; navegación recurre a `./index.html`.
- No intercepta peticiones externas ni métodos distintos de GET.

**O-01 — alto:** el shell no precarga explícitamente `data/terms.*.json`, `data/lessons.*.json`, manifest ni concepts. Solo quedan offline si se solicitaron y guardaron previamente. No existe descarga explícita de paquetes por idioma.

**O-02 — medio:** actualización con pestañas abiertas, fallo de instalación y rollback no están cubiertos por E2E.

**O-03 — medio:** network-first intenta red incluso si hay copia local; no se ha comparado latencia con cache-first/stale-while-revalidate.

## 3. Tamaños observados en Git

Son tamaños de blobs, no transferencia comprimida ni memoria del navegador.

| Recurso | Bytes |
|---|---:|
| `data/multilingual-content.json` | 14,543,426 |
| `data/terms.ja.json` | 678,339 |
| `data/terms.zh.json` | 669,889 |
| `data/terms.pt.json` | 640,612 |
| `data/terms.gl.json` | 640,166 |
| `data/terms.en.json` | 636,632 |
| `data/terms.es.json` | 600,723 |

El manifiesto declara 2,035 conceptos y 20 lecciones en varios idiomas; algunos idiomas declaran cero. El fichero multilingüe agregado, de 14.54 MB, no es el progreso local y no justifica por sí solo IndexedDB.

## 4. Qué prueban las pruebas actuales

- `js/tests/store.test.js`: persistencia usando `memoryStorage()`, progreso por par, reset, respuestas de lecciones y algunos casos SRS.
- `js/tests/data.test.js`: deduplicación en memoria, errores HTTP y carga del agregado.
- `js/tests/service-worker.test.js`: harness VM simulado para instalación, activación, network-first, fallback y exclusión de peticiones externas/POST.
- `e2e/responsive-accessibility.spec.js`: visita online, espera control del Service Worker, activa offline, recarga y verifica título/menú.

No se prueban cuota real, SecurityError, JSON corrupto, escrituras entre pestañas, Cache Storage real con paquetes lingüísticos ni consulta offline de diccionarios/lecciones. CI usa Playwright Chromium; no se observa matriz Firefox/WebKit ni navegadores mínimos documentados.

## 5. Matriz de riesgos

| ID | Hallazgo | Severidad | Prioridad |
|---|---|---|---|
| S-01 | JSON corrupto se convierte silenciosamente en estado vacío | Alta | P0 |
| S-06 | Tema accede a localStorage sin protección | Alta | P0 |
| O-01 | Offline E2E solo verifica shell/menú | Alta | P1 |
| S-02 | Sin medición de tamaño, cuota o latencia | Media | P1 |
| S-03 | Sin exportación/recuperación del progreso | Media | P1 |
| C-01 | Sin matriz de navegadores/structuredClone | Media | P1 |
| O-02 | Sin E2E de actualización/rollback SW | Media | P2 |
| S-04 | Sin política de concurrencia entre pestañas | Media | P2 |
| O-03 | Sin benchmark de estrategia de caché | Baja/Media | P2 |

## 6. Plan de pruebas requerido

### Almacenamiento
- [ ] localStorage ausente: app arranca con fallback.
- [ ] get/set/remove que lanzan SecurityError: comportamiento controlado.
- [ ] JSON corrupto: conservar copia recuperable y no sobrescribir automáticamente.
- [ ] QuotaExceededError: preservar última copia válida y avisar.
- [ ] Snapshot grande: medir bytes serializados y tiempos de lectura/escritura.
- [ ] Dos pestañas: detectar cambios externos y evitar pérdida silenciosa o documentar política.
- [ ] Reinicio del navegador: verificar persistencia.
- [ ] Reset de un par: no afecta a otros pares ni preferencias.

### PWA/offline
- [ ] Primera carga e instalación/control del Service Worker.
- [ ] Segunda carga offline y navegación por rutas principales.
- [ ] Diccionario: cargar términos online y repetir búsqueda offline.
- [ ] Lecciones: abrir lección descargada y guardar respuesta offline.
- [ ] Progreso: guardar repaso offline, recargar y verificar estado.
- [ ] Recurso no cacheado: error recuperable.
- [ ] Actualización de versión: nuevo shell sin perder contenido esperado.
- [ ] Instalación fallida: worker anterior sigue sirviendo la app.
- [ ] Limpieza de caché: no elimina recursos ajenos ni datos de progreso.

### Compatibilidad
Definir navegadores mínimos. Validar Chromium, Firefox y WebKit en escritorio y Safari iOS/Chrome Android en dispositivos reales antes de declarar soporte móvil amplio.

## 7. Decisión sobre IndexedDB

No migrar ahora. Reabrir la decisión solo si mediciones demuestran volumen/latencia/cuota insuficientes, se requieren consultas parciales sobre grandes historiales, o se incorporan paquetes descargables que necesitan gestión granular.

Si se aprueba: adaptador temporal, esquema versionado, copia previa, migración idempotente, verificación de integridad, fallback y pruebas de recuperación. No borrar localStorage hasta validar la migración.

## 8. Siguiente orden de trabajo

LING-102 debe:
1. proteger preferencias y progreso cuando localStorage no esté disponible;
2. diferenciar estado vacío de error de lectura y recuperar JSON corrupto;
3. medir bytes y tiempos sin exponer datos personales;
4. definir exportación/importación validada;
5. ampliar pruebas de persistencia y recuperación.

LING-104 diseñará después paquetes offline por idioma. No mezclar esa función con la migración del progreso.

## 9. Límites

No se midió localStorage real ni se ejecutaron pruebas manuales en Safari, Firefox, WebKit o dispositivos físicos. Los tamaños son del árbol Git. El harness unitario del Service Worker es simulado. Esta auditoría no certifica el despliegue público.
