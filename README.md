# Evaluación técnica SIATA · Calidad y series de tiempo

Solución reproducible de trabajo para revisión de la candidata. No es un producto operativo ni una alerta. No contiene los CSV crudos, el ZIP de datos ni el PDF del enunciado.

## Ejecutar

Python 3.12 (3.11+ requerido por la verificación de hashes). Descomprime los cuatro CSV originales, sin renombrarlos, en `data/raw/` o pasa la carpeta en `--datos`. No cambies los originales. Desde este directorio:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.pipeline --datos data/raw
python -m http.server 8000
```

Abre **http://localhost:8000/dashboard.html**. También puede abrirse directamente `dashboard.html` con `outputs/datos.js` presente; no depende de CDN y las salidas agregadas incluidas permiten usarlo sin datos crudos. Para reproducir la verificación de filtros y las vistas SVG, ejecutar `node tools/verify_dashboard.cjs`. `outputs/eventos.csv` contiene todos los eventos; la interfaz carga hasta los 40 más largos por regla y variable. Las fechas del tablero son horas tal como se entregaron, no conversiones confirmadas.

## Entradas y salidas

| Rúbrica | Ubicación |
|---|---|
| Parte 1 | [Calidad y normas](parte1/01_calidad_normas.md), [Arquitectura y Git](parte1/02_arquitectura_git.md), [Auditoría y alertas](parte1/03_auditoria_alertas.md) |
| A | `outputs/auditoria.csv`, perfil, indicadores, huecos por hora/mes, ciclos y códigos |
| B | `outputs/evaluacion.csv`, pronósticos, descomposición y ACF |
| C | `outputs/eventos.csv`, validación de banderas y desacuerdos |
| D | `outputs/correlaciones.csv`, rezagos y sensibilidad de reloj |
| E | Pruebas, dependencias, este README, [análisis detallado](docs/metodologia.md), [resumen ejecutivo](docs/resumen_ejecutivo.pdf) y [manifiesto de IA](MANIFIESTO_IA.md) |
| F | [Tablero](dashboard.html), [boceto](docs/wireframe.md), vistas exportadas en `docs/` |

### Producción

Ingesta con fecha de observación, fecha de recepción, llave idempotente y esquema versionado. Conservar crudo inmutable. Ejecutar reglas por estación/variable antes de agregar; registrar qué pruebas se aplicaron y publicar cobertura con el producto. Llevar el pipeline a un job por particiones, con monitoreo de lag, pruebas automatizadas, comparación en sombra al cambiar reglas y revisión humana de alertas críticas. La línea base se revisa por temporada, eventos intensos y deriva; no desplegar sin confirmar zona horaria, unidades y redundancia entre estaciones.

### Sobre los datos y la entrega

Extractos de la prueba SIATA v1.1, de uso exclusivo para esta evaluación; no se redistribuyen. Antes de publicar, revisa el manifiesto, verifica con `git status --ignored` y `git ls-files` que no se versionó ninguna entrada original, y prueba el tablero en un clon local. La publicación del repo y el envío del enlace quedan a cargo de la candidata. Si ya se subió un original, no basta con borrarlo del árbol: detener la publicación y limpiar el historial antes de compartirlo.
