# Naira·Lingua — rendimiento de datos y sostenibilidad

**Estado:** propuesta de producto y hoja de ruta.  
**Principio rector:** la aplicación educativa esencial seguirá siendo gratuita, accesible y utilizable sin cuenta.

## 1. Objetivos

- Reducir el coste de descarga inicial y el tiempo hasta la primera interacción.
- Evitar descargar el corpus multilingüe completo cuando el usuario solo necesita un idioma o una pareja.
- Mantener la compatibilidad con GitHub Pages, Vanilla JS, ES Modules y la PWA.
- No modificar ni regenerar el contenido lingüístico durante la optimización de transporte.
- Financiar mantenimiento y crecimiento mediante apoyo voluntario y productos complementarios, nunca mediante bloqueo de aprendizaje.

## 2. Diagnóstico de partida

El repositorio contiene un corpus multilingüe grande (el inventario previo situó `data/multilingual-content.json` alrededor de 14,5 MB). La aplicación ya dispone de carga de datos bajo demanda para manifiesto, conceptos, términos y lecciones. Antes de dividir archivos o cambiar rutas hay que medir qué pantallas consumen realmente el corpus monolítico y revisar sus dependencias.

La configuración Lighthouse debe usar las claves de presupuesto admitidas por Lighthouse CI:
- `resource-summary:total:size` para bytes transferidos.
- `resource-summary:total:count` para número de recursos.

Los umbrales actuales son advertencias, no bloqueos de producto. Los resultados Lighthouse deben revisarse antes de convertirlos en gates estrictos.

## 3. Estrategia de optimización — por etapas

### Etapa A — medir y establecer línea base
1. Conservar informes Lighthouse para portada y página corporativa.
2. Registrar LCP, INP, CLS, FCP, TBT, peso total y número de peticiones.
3. Medir por separado primera visita, navegación interna y repetición con caché.
4. Inspeccionar qué vistas invocan `loadMultilingualContent()` y si el archivo monolítico se usa en producción.
5. No tocar el corpus durante esta etapa.

**Criterio de salida:** tabla de consumo por vista y lista de consumidores reales del JSON grande.

### Etapa B — carga selectiva
1. Mantener el manifiesto pequeño como índice.
2. Cargar solo los paquetes de idioma y lecciones que requiere la ruta activa.
3. Si se necesita una pareja, solicitar únicamente origen y destino.
4. Añadir caché de promesas por URL, invalidación ante error y deduplicación de peticiones.
5. No precargar todos los idiomas en la landing.
6. Mantener una ruta de compatibilidad para consumidores existentes hasta migrarlos.

**Criterio de salida:** pruebas que demuestren que la portada no solicita el corpus completo y que cada vista obtiene los mismos datos que antes.

### Etapa C — particionado de contenido
1. Generar artefactos por idioma o dominio desde una única fuente editorial.
2. Publicar un índice versionado con tamaño, hash y ruta de cada paquete.
3. Mantener IDs y semántica estables; no reescribir traducciones ni transliteraciones.
4. Añadir validación de equivalencia entre fuente y artefactos generados.
5. No borrar el JSON monolítico hasta que todos los consumidores y herramientas de construcción estén migrados.

**Criterio de salida:** validación de integridad, conteos por idioma y comparación de IDs antes/después.

### Etapa D — caché y PWA
1. Aplicar caché de larga duración solo a assets versionados/inmutables.
2. Mantener revalidación para HTML, manifiestos e índices de contenido.
3. Cachear paquetes de idioma al usarlos, con límite razonable de almacenamiento.
4. Permitir eliminar paquetes descargados y mostrar el espacio ocupado.
5. Probar primera visita offline, visita repetida offline, actualización de versión y recuperación ante caché corrupta.

**Criterio de salida:** suite Playwright de escenarios online/offline y ausencia de datos obsoletos tras actualización.

### Etapa E — compresión y entrega
1. Verificar primero qué compresión sirve el hosting (Brotli/Gzip); no almacenar copias comprimidas manualmente sin necesidad.
2. Evitar doble compresión y comprobar `Content-Encoding`, `Content-Type` y caché HTTP.
3. Comparar bytes transferidos reales, no solo tamaño del archivo local.
4. Considerar JSON compacto solo como artefacto de distribución; conservar fuentes legibles en el repositorio.

**Criterio de salida:** mejora medible del tamaño transferido sin degradar compatibilidad ni accesibilidad.

## 4. Modelo de sostenibilidad: gratuito con apoyo voluntario

### Promesa pública
- Acceso gratuito a las funciones educativas esenciales.
- Sin suscripción obligatoria, anuncios invasivos, venta de datos ni límites artificiales de estudio.
- Sin cuenta obligatoria para empezar a aprender.
- Las donaciones no desbloquean contenido esencial ni mejoran la posición de un usuario.

### Canales propuestos
1. **Invítame a un café:** donación puntual sugerida de 2 €, 3 € o 5 €.
2. **Donación libre:** el usuario elige importe y frecuencia.
3. **Apoyo mensual voluntario:** sugerencias de 2 €, 5 € y 10 €, cancelables y sin ventajas educativas exclusivas.
4. **Patrocinio transparente:** academias, docentes, bibliotecas y entidades culturales; identificación visible del patrocinador y separación editorial.
5. **Productos complementarios:** cuadernos imprimibles, guías, packs de ejercicios, materiales para docentes y publicaciones. Deben añadir comodidad o profundidad, nunca retirar de la app la materia esencial gratuita.

### Experiencia de donación
- Integrar una sección discreta en el footer y una página `/support.html`.
- Mostrar el destino de los fondos: hosting, mantenimiento, accesibilidad, contenido y nuevas funciones.
- Aclarar que donar es opcional y no crea una cuenta ni una suscripción por defecto.
- Enlazar a un proveedor de pago externo con página alojada; no recoger ni almacenar tarjetas en la aplicación.
- Abrir el proveedor en una pestaña externa con atributos de seguridad adecuados.
- No implementar enlaces ficticios. El proveedor, URL, titular, moneda, comisiones y textos legales deben verificarse antes de activar pagos.
- Ofrecer una alternativa de contacto para patrocinios y colaboraciones.

### Indicadores de sostenibilidad
- Donaciones puntuales y recurrentes, importes netos y comisiones.
- Coste mensual de hosting y herramientas.
- Ratio de conversión agregado, sin perfiles invasivos.
- Número de patrocinadores y productos editoriales vendidos.
- Publicar un resumen periódico de ingresos y gastos del proyecto cuando haya volumen suficiente.

## 5. Riesgos y controles

| Riesgo | Control |
|---|---|
| Donaciones percibidas como peaje | CTA discreto, voluntario y separado del flujo de estudio |
| Dependencia de un proveedor | Enlaces externos y diseño desacoplado del proveedor |
| Privacidad | No añadir trackers publicitarios ni fingerprinting |
| Licencias de contenido | Mantener atribución y obligaciones CC BY-SA |
| Pérdida de datos al particionar | Tests de equivalencia, hashes e IDs estables |
| Caché obsoleta | Versionado de assets e invalidación probada |
| Gastos superiores a ingresos | Infraestructura estática y presupuesto transparente |

## 6. Secuencia de implementación

1. Cerrar la CI Lighthouse y conservar informes.
2. Auditar consumidores reales del JSON monolítico.
3. Crear pruebas de carga selectiva y equivalencia.
4. Particionar contenido desde el pipeline, sin edición manual de artefactos.
5. Validar caché PWA por idioma.
6. Diseñar la página de apoyo con proveedor todavía desacoplado.
7. Activar donaciones solo después de confirmar proveedor, cuenta receptora, términos y política de privacidad.
8. Medir el impacto y publicar un informe de sostenibilidad.

## 7. Decisiones pendientes antes de activar pagos

- Proveedor preferido: Ko-fi, Buy Me a Coffee, PayPal u otro.
- Titular y cuenta receptora que aparecerán públicamente.
- Si se aceptarán solo aportaciones puntuales o también mensualidades.
- País/moneda de cobro y tratamiento fiscal aplicable.
- URL pública final y textos legales revisados.

**Decisión recomendada:** empezar con una donación puntual tipo «Invítame a un café» y donación libre; añadir apoyo mensual cuando exista una comunidad recurrente. Mantener la aplicación principal completamente gratuita.
