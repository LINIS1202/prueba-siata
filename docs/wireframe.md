# Boceto del tablero

Audiencia: coordinador de operación no especialista. En el primer vistazo: ¿qué estación necesita atención y qué indicador falla? En el segundo: ¿cuándo pasó, existe evidencia y se mantiene el pronóstico? Después: ¿qué eventos merecen revisión y qué cambia al remover el ciclo compartido?

```text
┌────────────────────────────────────────────────────┐
│ SALUD DE RED: filas estación×variable, 3 indicadores│
├────────────────────────────────────────────────────┤
│ SERIE: [estación] [variable] [inicio] [fin]          │
│ Observación | hueco | anomalía | bandera | intervalo│
├────────────────────────────────────────────────────┤
│ EVENTOS: [regla] [severidad]  tabla con fechas       │
├────────────────────────────────────────────────────┤
│ RELACIONES: [par] [ajuste] rezagos + correlaciones  │
├────────────────────────────────────────────────────┤
│ AYUDA: variables, unidades supuestas y limitaciones │
└────────────────────────────────────────────────────┘
```

Se diferencia estado con texto y color, viento angular con puntos (no unir 359° y 1°), precipitación con barras desde cero, pronóstico con puntos e intervalo. Las figuras del resumen son exportaciones de dos subgráficos del propio tablero.
