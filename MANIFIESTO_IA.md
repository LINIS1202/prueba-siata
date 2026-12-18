# Manifiesto de uso de IA

Usé ChatGPT  para organizar la prueba, traducir la rúbrica en pasos de trabajo y preparar una primera versión de las respuestas, el código, el tablero y la documentación. Le pedí ayuda con tareas que se podían repetir y comprobar: verificar los SHA-256 de los cuatro archivos, ejecutar el análisis y correr las pruebas. Las cifras del modelo salieron de ejecutar el código sobre los datos, no de una estimación escrita por el asistente.

Un punto que revisé durante la preparación fue la diferencia entre una medición que parece razonable y una cuya exactitud se puede comprobar. También trabajé con un ejemplo en el que el sensor mide bien pero el sistema guarda mal la hora: el error se origina en el proceso. El asistente ejecutó las comprobaciones técnicas del paquete; no las presento como verificaciones que yo haya corrido personalmente.

El código conserva los originales fuera del repositorio y distingue una hora sin registro de un registro con un código para datos faltantes. El análisis no toma las banderas de calidad como la verdad de referencia ni interpreta los rezagos como causalidad sin confirmar el reloj y la cuenca.

Abrí el tablero y verifiqué que, al seleccionar la estación 6004 y la variable Radiación, aparece un hueco entre el 8 y el 9 de abril de 2026. En ese tramo faltan mediciones; no significa que la radiación haya sido cero.