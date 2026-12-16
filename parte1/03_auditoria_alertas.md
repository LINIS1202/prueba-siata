# 1.9–1.12 · Portal, alerta temprana y referencias

## 1.9 · Auditoría breve del portal (16 de diciembre de 2026)

**Ruta reproducible:** abrir [Repositorio SIATA](https://datos.siata.gov.co/) sin iniciar sesión → observar buscador y facetas → abrir [642 · Palmitas Potrera · Disdrómetro](https://doi.org/10.83041/RSWXST) → revisar Ficheros, Metadatos, Versiones, controles de descarga y enlace de [condiciones personalizadas de V3](https://datos.siata.gov.co/api/datasets/:persistentId/versions/3.0/customlicense?persistentId=doi:10.83041/RSWXST). La ficha muestra archivos tabulares mensuales, cantidad de variables/observaciones, DOI, versión y condiciones a nivel de dataset. La interfaz de descarga se observó; no se afirma haber validado la descarga de todos los formatos ni la cobertura de todas las redes. También se comprobó que en el inicio están visibles Geovisor, métricas, soporte y guía.

| Tipo | Evidencia en esa ruta | Recomendación y principio |
|---|---|---|
| Cambiar | En inicio conviven Dataverses, Datasets y Ficheros con rótulos técnicos; las facetas alternan español e inglés (p. ej. Publication Year). | Usar Colección, Estación/dataset y Archivo, con glosario y ejemplos. Probar búsqueda guiada desde mapa y filtro de cobertura. FAIR F4. |
| Falta en la primera vista examinada | En las filas mensuales se muestran conteos y nombres, pero no se ve un resumen de unidad, zona horaria, huecos o códigos de calidad a ese nivel. No prueba ausencia en documentación secundaria. | Poner un diccionario descargable JSON/CSV y un recuadro de cobertura, timezone y banderas, por red y versión, enlazados junto a la descarga. ISO 19115, FAIR I1/R1. |
| Sobra en exposición inicial | Los dos enlaces contiguos del título de cada resultado llevan a la misma ficha; las rutas y nombres mensuales exponen repetidamente el código. | Mantener identificadores y rutas para máquinas; usar un único título/enlace accesible, fechas legibles y rutas secundarias. Medir con teclado/lector de pantalla. |
| Mejorar acceso técnico | En la ficha hay enlace de condiciones por versión y descargas por archivo; no quedó constatado un ejemplo claro de descarga por rango/variable en la ruta auditada. | Documentar ejemplo de API, límites, formatos, citación y licencia clara con vocabulario común cuando aplique. FAIR A1/R1.1. |

| Horizonte | Impacto / esfuerzo | Entrega y comprobación |
|---|---|---|
| 30 días | Alto / bajo | Nombres claros y ficha de unidad/zona/banderas en una red piloto; usuarios encuentran el significado sin abandonar la ficha. |
| 90 días | Alto / medio | Diccionario versionado, perfiles de cobertura y API con ejemplo probado; medir completitud de fichas y éxito de descarga. |
| 180 días | Alto / alto | Sumar catálogo interoperable, descarga por ventana y pruebas de accesibilidad; medir tiempo de búsqueda y reportes de confusión. |

Ciudadanía: localizar estación y periodo sin conocer su código. Investigación: replicar versión y selección. Desarrollo: automatizar y manejar esquemas de forma estable sin asumir derechos distintos a la licencia.

## 1.10 · Early Warnings for All

Según la [OMM](https://wmo.int/all-activities/build-resilience/early-warnings-all), busca cobertura mundial de alerta temprana ante amenazas hidrometeorológicas y climáticas al cierre de 2027. Pilares: (1) conocimiento del riesgo, (2) detección, observación, monitoreo, análisis y pronóstico, (3) difusión y comunicación de alertas, (4) preparación y respuesta. La calidad incide directamente en 1 (históricos y representatividad) y 2 (detección a tiempo y pronóstico calibrado), y alimenta 3 con procedencia e incertidumbre. En 4 importa especialmente que la comunicación se convierta en acción y que exista protocolo alterno si faltan mediciones.

Ejemplo: un salto grande de nivel puede ser creciente, cambio de referencia o falla; descartar todo salto podría omitir una alerta; alertar por un solo sensor podría producir falsa alarma. Corroborar con radar, estaciones vecinas y operador, sin suprimir un extremo plausible. Un dato retrasado puede ser correcto retrospectivamente y no servir para decidir.

Métricas: (a) **cobertura de evidencia crítica** = alertas evaluadas con señales críticas recientes y corroboradas / alertas evaluadas; segmentar por amenaza y zona; (b) **oportunidad** = P95 del tiempo detección validada→difusión, con proporción sobre el SLA y marcas para casos sin emisión. Evaluar eventos no detectados con catálogos externos e indicar sesgo de verificación. Comunicar hora, fuente, cobertura, incertidumbre, próxima actualización y acción recomendada en lenguaje simple. Un canal alterno mantiene el mensaje aun si falla el tablero.

## 1.11 · Comparación nacional e internacional

| Dimensión | [IDEAM DHIME](https://www.ideam.gov.co/dhime) (Colombia) | [NOAA MADIS](https://madis.ncep.noaa.gov/) (EE. UU.) |
|---|---|---|
| Publicación | Información hidrológica y meteorológica a través de consulta y descarga por variables/estaciones según producto | Observaciones de redes diversas, productos y formatos estandarizados; [portal de datos](https://madis-data.ncep.noaa.gov/) |
| Documentación/flags | [Metodologías de observación](https://ideam.gov.co/nuestra-entidad/meteorologia/datos/observados); confirmar banderas en el producto elegido | [Notas QC](https://madis.ncep.noaa.gov/madis_sfc_qc_notes.shtml) distinguen controles aplicados y fallidos; separa revisión de resultado |
| Metadatos | Catálogo de estaciones y documentación de la operación; ver detalle por fuente | Identificación de estaciones/red, descripciones y documentación por feed |
| Incertidumbre | No se verificó un intervalo probabilístico uniforme por observación; consultar metodología de cada operación | Banderas QC informan confiabilidad, no cuantifican por sí solas intervalo de medición |
| Gobierno/licencia | Responsable IDEAM; revisar términos según exportación y no inferir licencia por acceso | NOAA/NCEP integra terceros; comprobar [condiciones de datos](https://madis.ncep.noaa.gov/data_policy.shtml) y restricciones por fuente |

Adoptaría: (1) distinguir pruebas aplicadas y fallidas, impacto alto, esfuerzo medio, riesgo de incompatibilidad de códigos históricos; (2) ficha por red con unidad/datum y vigencia, alto/medio, riesgo de descripción desactualizada sin dueño; (3) términos legibles por humanos y máquinas por dataset, alto/bajo a medio, riesgo de prometer derechos de terceros no autorizados. Pilotear con una red y recoger evidencia de uso.

## 1.12 · Vacíos priorizados

1. **P1, error de reloj invisible:** registrar offset y sincronía; comparación de fase solar y desfase con NTP/GPS, con alertas de deriva. La sensibilidad de radiación en Parte 2 motiva este control.
2. **P1, impacto desigual de huecos:** medir disponibilidad donde hay alta exposición y pocas alternativas, no solo por promedio global; plan de redundancia por microcuenca.
3. **P2, revisión con trazabilidad:** conservar quién, cuándo y por qué reclasificó eventos extremos; reevaluar retrospectivamente tras mantenimiento.
4. **P2, deriva de hardware/sitio:** registro efectivo de cambios de datum, traslado, recalibración y condiciones antes/después; pruebas de campo con referencia.
5. **P3, errores de interpretación pública:** canal para reportar errores con identificador de observación y plazo de respuesta; probar legibilidad con usuarios no técnicos y con accesibilidad.
