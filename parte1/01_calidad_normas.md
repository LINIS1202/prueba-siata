# 1.1–1.6 · Calidad, indicadores y normas

## 1.1 · Calidad para un uso específico

Un dato es de calidad si tiene evidencia suficiente para la decisión que lo usa. Un nivel aproximado puede servir para un gráfico histórico, pero no para activar por sí solo una alerta. Siguiendo [ISO/IEC 25012](https://www.iso.org/standard/35736.html), importan la **exactitud** (proximidad a una referencia confiable), la **completitud** (registros y campos esperados presentes), la **consistencia** (sin contradicciones de unidad, tiempo o significado) y la **actualidad** (disponibilidad acorde con el uso). El instrumento aporta calibración, incertidumbre y trazabilidad metrológica; el proceso aporta captura, transmisión, reglas reproducibles, revisión y publicación; el dato resultante conserva evidencia de ambos. Ejemplo: 23 °C entra en rango, pero puede ser incorrecto si se asignó a otra estación, se desplazó cinco horas o es una repetición del último valor recibido.

## 1.2 · Del dato crudo al producto

| Aspecto | Crudo | Validado con metadatos | Para consumo |
|---|---|---|---|
| Definición | Registro original, inmutable | Original enlazado a valor interpretado, pruebas y versión | Serie o agregado estable para un uso explícito |
| Unidades y resolución | Nativas, incl. pulsos; cadencia real | Normalizadas sin confundir resolución con precisión | Unidad visible y ventana de agregación declarada |
| Banderas | Del equipo o canal, si existen | Pruebas aplicadas, resultados, revisión y estado | Calidad resumida y acceso al detalle |
| Metadatos | ID, sello original, origen, recepción | Zona, sensor, posición, modelo, calibración, linaje | DOI/ID, licencia, cobertura, método y fecha |
| Faltantes | Tal como llegan; códigos preservados | Nulo explícito y motivo si conocido; estimación separada | Hueco visible o imputación identificada y justificada |
| Usuario | Operación e ingeniería | Calidad, científicos y analistas | Ciudadanía, gestión del riesgo y aplicaciones |
| Riesgo | Confundir centinela con valor | Leer advertencia como fallo confirmado | Confundir agregado o estimación con observación |

El paso crudo→validado añade interpretación, no borra evidencia. Validado→consumo modifica forma, escala y detalle; conserva trazabilidad al registro y a la versión de reglas que produjo la salida.

## 1.3 · Tres indicadores operativos

Todos se calculan por estación y variable, por día en operación y con ventana completa en el tablero. Agregar a red sumando numeradores y denominadores; publicar también dispersión por estación para no ocultar una falla local. Umbrales iniciales, no norma oficial; recalibrarlos por criticidad y temporada.

| Campo | Completitud útil (completitud) | Conformidad básica (consistencia) | Unicidad temporal (integridad de llave) |
|---|---|---|---|
| Pregunta | ¿Qué porcentaje de minutos debe y puede usarse como observación? | ¿Cuántas observaciones candidatas pasan rango/coherencia evaluables? | ¿Una sola emisión por llave de tiempo? |
| Fórmula | 100 × slots con valor no nulo ni centinela, sin conflicto / slots esperados | 100 × candidatos sin incumplimiento de rango/coherencia / candidatos | 100 × (1 − llaves con más de una fila / llaves presentes en malla) |
| Fuente | Cadencia efectiva, cuadrícula y extracto | Extracto, configuración de reglas y unidades | Extracto antes de deduplicar |
| Umbral | ≥99.5 aceptable; [98,99.5) alerta; <98 crítico | Igual como punto de partida; separa cobertura de consistencia | 100 aceptable; [99.9,100) alerta; <99.9 crítico |
| Responsable y acción | Operación: revisar telemetría y backfill | Calidad: revisar instrumento y compararlo con vecino | Ingesta: rastrear reintentos, llave idempotente y conflicto |
| Límite | Fuente no observada no distingue falla o mantenimiento; registrar disponibilidad planificada aparte | Puede no haber regla física defendible, como nivel sin datum; entonces reportar alcance y no inferir exactitud | Retransmisión idéntica no es lo mismo que duplicado conflictivo; publicar ambos |

Frescura puede añadirse al recibir el sello de ingesta; no se deduce del sello de medición del CSV. Una falla del 0.5% puede ser crítica si coincide con una creciente; disparar, además, alertas por racha de huecos en tiempo real.

## 1.4 · Pseudocódigo para completitud útil

```text
para cada estación, variable y cambio efectivo de cadencia:
  slots := cuadrícula [inicio, fin) con origen y zona de la estación
  observaciones := parsear fechas; separar fuera de tolerancia
  eliminar duplicados idénticos; si hay conflicto en un slot, no imputar
  válidos := slots con un valor no nulo y distinto de sus centinelas
  publicar 100 * válidos / slots, ambos conteos y versión de reglas
```

La tabla larga `codigo, fecha_hora, valor, calidad` se procesa por una variable o incorpora su identificador como llave adicional. Usar vigencias del calendario de muestreo: p. ej. cada 5 min produce 288 slots al día, no 1 440. No derivar la cadencia del vacío. En este ejercicio se exige coincidencia exacta; se cuantifica aparte la sensibilidad a redondear a minuto.

## 1.5 · Aplicación de los estándares

| Grupo | Práctica en SIATA |
|---|---|
| [DAMA-DMBOK](https://dama.org/learning-resources/dama-data-management-body-of-knowledge-dmbok/) | Asignar dueño y responsable operativo de la calidad de cada red y un proceso de escalamiento. |
| [ISO 8000](https://www.iso.org/standard/81745.html), [ISO/IEC 25012](https://www.iso.org/standard/35736.html) y [25024](https://www.iso.org/standard/35749.html) | Catálogo de dimensiones y medidas con numerador/denominador, versión y pruebas de intercambio; no afirmar certificación. |
| [ISO 19115](https://www.iso.org/standard/53798.html) y [familia ISO 19157](https://www.fgdc.gov/metadata/iso-suite-of-geospatial-metadata-standards) | Describir coordenadas, CRS, extensión, linaje y alcance de resultados de calidad. |
| [OMM 8](https://community.wmo.int/site/knowledge-hub/programmes-and-initiatives/instruments-and-methods-of-observation-programme-imop/guide-instruments-and-methods-of-observation-wmo-no-8) y OMM 100 | Registrar exposición y calibración del sensor; documentar en climatología qué ventanas y cambios afectan comparabilidad. |
| OMM 1131 y [metadatos WIGOS](https://oscar.wmo.int/surface/) | Mantener historial de sitio, altura, método y vigencias; integrar auditoría y revisión de no conformidades. |
| [FAIR](https://www.nature.com/articles/sdata201618) | Identificador estable, catálogo legible por máquina, vocabulario de unidades, procedencia y licencia explícita por dataset. Accesible no significa necesariamente abierto. |

## 1.6 · Cadena de controles

| Etapa | Prueba y umbral inicial | Bandera |
|---|---|---|
| Esquema/llave | Fecha parseable, código registrado, una fila efectiva por minuto esperado | FECHA_INVALIDA, FUERA_MALLA, DUP_CONFLICTO o HUECO |
| Plausibilidad | h fuera de [0,100]%; centinela −999 documentado a partir del extracto | RANGO, CENTINELA |
| Dinámica temporal | t cambia >3 °C/min entre minutos consecutivos; t o presión sin cambio ≥120 min | SALTO, CONGELADO; sospecha, no borrado |
| Coherencia interna | `vv > vv_max + 0.05` si ambas medidas comparten intervalo y unidad | COHERENCIA |
| Coherencia espacial | Cuando existan ≥3 vecinos comparables, residuo ajustado por altitud >3 escalas MAD; no se ejecuta sin vecinos | ESPACIAL o NO_EVALUADA |

Se publican banderas por prueba con codificación estable, severidad y versión. Una revisión humana puede confirmar o reclasificar sin sobreescribir la observación original.
