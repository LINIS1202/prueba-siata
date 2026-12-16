# 1.7–1.8 · Arquitectura híbrida y trabajo en Git

## 1.7 · Diseño propuesto, no arquitectura existente

```mermaid
flowchart LR
  A[Estaciones: event_id y reloj] --> B[Buffer duradero local]
  B --> C[QC y alertas locales 24x7]
  B -->|Reenvío con ACK| D[AWS: cola y registro de ingesta]
  D --> E[S3 crudo inmutable]
  E --> F[Orquestación y QC versionado]
  F --> G[S3 validado en Parquet]
  G --> H[Productos y API de lectura]
  F --> I[Catálogo, linaje y métricas]
  I --> J[Operación y alertas de calidad]
  F -. reglas firmadas .-> C
```

**Servicio y despliegue.** IaaS da control de red/VM a cambio de operar SO y capacidad; PaaS delega infraestructura de cola, jobs, catálogo y API; SaaS delega la aplicación completa, útil para colaboración no crítica. Nube pública comparte infraestructura con aislamiento de cuentas; privada queda bajo administración propia; híbrida integra ambas. Elegiría infraestructura privada local para adquirir, validar lo mínimo y alertar ante una desconexión, más PaaS para análisis y publicación elástica. Sin dependencia del proveedor para activar una alerta local.

| Componente | On-premise | Nube | Justificación |
|---|---|---|---|
| Adquisición y buffer | Gateway con disco, secuencia, reloj y ACK | Cola duradera y deduplicación | Atiende cortes de WAN |
| Crudo histórico | Buffer corto protegido y respaldo rotativo | S3 versionado e inmutable, retención acordada | Evidencia y reproceso |
| Validación | Reglas esenciales sin conexión | Jobs batch/stream; comparativas y backfills | Alertar local, revisar a escala |
| Repositorio de calidad | Última versión firmada de reglas y caché de metadatos críticos | Catálogo, Git, diccionario y métricas | Disponibilidad y trazabilidad |
| Publicación | Página de contingencia o estado operativo | API de lectura, objetos abiertos y CDN | Carga pública separada de operación |
| Alertas críticas | Motor local, canal independiente y guardia | Modelos de apoyo y réplica, sin ser único emisor | Evita caídas y mensajes duplicados |

**Flujo.** Registro UTC y preservación de timestamp original y offset; registrar ingesta, versión del sensor, secuencia y permiso de publicación. Event ID lógico: red/estación/sensor/fecha/variable y secuencia; distingir reintento exacto de revisión. Persistir antes de ACK, reenviar con backoff, dead letter y reconciliar conteos/retrasos. Crudo comprimido por red/fecha; validado Parquet con partición fecha/red, compactación y columnas de linaje; producto agrega por hora/día y conserva cobertura. Catálogo registra esquemas, geometadatos, unidades y banderas; las reglas versionadas vinculan commit a productos. Backfills por partición: operación determinista, manifest de entrada + versión, staging con pruebas y publicación atómica; no sobrescribir versiones aprobadas en silencio.

**Continuidad y recuperación.** Buffer de 72 h como supuesto a dimensionar por tasa y corte máximo; enlace secundario para mensajes críticos, alertas locales incluso si no hay nube; reconciliar secuencias y marcar tardíos al volver el enlace. Metas propuestas, pendientes de prueba: alertas RTO ≤5 min en conmutación local y RPO ≤1 min con almacenamiento duplicado; histórico SaaS/API pública RTO ≤4 h/RPO ≤1 h con réplica, copias inmutables y simulacros trimestrales. Si el horizonte excede el buffer, priorizar alertas y registrar pérdidas; no prometer continuidad infinita. ID de alerta para evitar duplicar al reconciliar.

**Seguridad y gobierno.** Identidades de equipos por certificado con rotación; TLS, claves administradas y cifrado, separación ingestión/publicación, menor privilegio, cuentas y logs auditables, gestión de secretos fuera de Git. Clasificar datos antes de apertura: mediciones meteorológicas no implican por sí mismas datos personales; revisar contactos y credenciales por [Ley 1581](https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=49981). Catálogo por rol (operación, calidad, editor, consumidor); conservar crudo según política acordada, revisar retención/respaldo, exponer solo productos aprobados y licencia clara.

**Observabilidad.** Latencia evento→ingesta, lag de cola, secuencias faltantes, banderas, cambios de esquema, tasa de reprocesos y alertas de estación. Combinar rachas y cobertura con mantenimiento previsto; contextualizar con servicio de tiempo y pruebas sintéticas. **Costo:** cómputo en picos, almacenamiento/retención, replicación, API y egreso. Control: (1) lotes compactos y consultas por partición/columnas, (2) ciclos de vida de crudo y nivel frío con política, (3) caché/CDN y descargas agregadas, presupuestos por red y telemetría de egreso. **Despliegue:** Terraform con estados separados y revisión de política; CI de esquema/reglas, datos sintéticos y regresión; canary, doble corrida para cambios sensibles y rollback por versión firmada.

## 1.8 · Git para cinco personas

`main` protegido, ramas cortas por cambio, PR con razón/ejemplos, un revisor y otro para umbrales críticos; `feat(qc): ...`, `fix(...): ...` y squash acordado. CI: formato, unitarias de bordes, mini ejecución sintética, snapshot de indicadores, controles de secreto y archivos grandes. Etiqueta semántica del algoritmo; bump mayor si cambia significado, menor si se agrega regla compatible, parche si corrige un bug; manifiesto de reglas + SHA/versión. Crear ambientes de ensayo/producción, ejecutar comparación en sombra, documentar decisión y rollback. Grandes archivos en almacenamiento autorizado con checksum y permisos, nunca inyectar los CSV originales a Git/LFS de este ejercicio. Secretos en gestor y acceso de CI por identidad temporal. README: propósito, entradas autorizadas, esquema, versiones, comandos, pruebas, resultados, supuestos, licencias, colaboración y responsables.
