# Para estudiar antes de entregar

**Abre primero** el resumen de dos páginas y luego el tablero. En estación 6004, selecciona 7–12 de abril. Explica por qué una interrupción se ve como brecha y no como una línea que une el antes con el después.

**Empieza a anotar:**
1. 217 440 = minutos teóricos del periodo completo. La estación 6004 tiene 214 824 filas, pero 15 sellos fuera de malla. Por eso hay 214 809 minutos válidos de reloj y 2 631 ausentes, no 2 616.
2. El pluviómetro trae todos los sellos, pero siete valores −999 por canal. Presencia del timestamp no equivale a medición útil.
3. La hora de origen del pronóstico usa solo observaciones anteriores. Los diez días de calibración preceden a cada bloque de prueba y sirven para construir el intervalo, no para ajustar el modelo en el futuro.
4. La cobertura global puede verse buena solo porque muchas horas son secas: para lluvia ML baja de ~89% global a ~20% en horas húmedas.
5. Un aparente rezago puede cambiar por interpretación del reloj. No convertir la sensibilidad de cinco horas en hecho.
**Termina de anotar.**

**Practica en 90 segundos:** comienza con el hallazgo de calidad, muestra el tratamiento que evita inventar información y termina con qué verificarías en producción. Para practicar una modificación, cambia el umbral de salto en `src/quality.py`, ejecuta las pruebas y explica cómo medirías el costo de falsos positivos antes de adoptar ese cambio.

**Antes de publicar:** ejecuta el pipeline al menos una vez, abre el tablero en tu navegador, revisa personalmente los supuestos, actualiza el manifiesto con lo que efectivamente comprobaste y verifica los archivos rastreados. No incluyas el correo, el PDF del enunciado ni los cuatro originales. El resumen muestra exportaciones de los gráficos; añade una captura del tablero completo desde tu navegador si quieres documentar la interfaz tal como se ve.
