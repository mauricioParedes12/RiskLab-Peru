# RiskLab Perú

Simulador académico de riesgo cambiario para empresas importadoras peruanas. Versión 1.0 local. Implementa regresión por mínimos cuadrados, Taylor y cuadratura de trapecio/Simpson desde cero.

## Inicio rápido (Windows o Linux)

Requisito: Python 3.10 o superior y un navegador moderno. No requiere pip, Node.js, base de datos ni API de pago. Descomprimir el ZIP y abrir una terminal en la carpeta `RiskLab-Peru`.

```powershell
python main.py
```

Si Python se invoca con `py` (Windows) o `python3` (Linux), usar ese comando. Abrir http://127.0.0.1:8765 si el navegador no se abre. Ctrl+C detiene el servidor. Si el puerto está ocupado, ejecutar `python main.py --port 8766`.

## Uso

1. El dashboard inicia con 522 cotizaciones **sintéticas** (no son datos BCRP).
2. Indicar una obligación USD, presupuesto PEN, multiplicador de volatilidad, orden de Taylor y cantidad par de subintervalos.
3. Ejecutar análisis. Revisar Resumen, Regresión, Taylor, Integración y Metodología.
4. Exportar CSV para guardar indicadores y tablas. Para cargar datos reales, utilizar la sección BCRP o un CSV con encabezado `fecha,tipo_cambio` y fechas ISO `AAAA-MM-DD`.

## Datos reales

La serie oficial es PD04638PD (TC interbancario de venta S/ por US$). La API necesita acceso a Internet. El entorno de generación no pudo consultar la descarga directa, por lo que se entrega una serie de prueba y un descargador; no se afirma validación empírica con BCRP.

```bash
python download_bcrp.py --start 2020-01-01 --end 2025-12-31
python run_experiments.py --csv data/tipo_cambio_bcrp.csv --out results/bcrp
```

Si el servidor oficial falla, exportar la serie desde https://estadisticas.bcrp.gob.pe/estadisticas/series/diarias/tipo-de-cambio-nominal y convertir a las dos columnas indicadas. Ajustar el presupuesto al último tipo de cambio real (por ejemplo 1.002 × monto USD × última cotización). No confundir los resultados de demostración con el comportamiento real.

## Pruebas y experimentos

```bash
python -m unittest discover -s tests -v
python run_experiments.py
```

`results/` contiene los resultados reproducibles del demo. `docs/` contiene el perfil, informe de QA, borrador IEEE, presentación, captura y registro de pruebas. `matlab/verificar.m` aporta una verificación independiente para MATLAB/Octave (no ejecutada en el entorno de generación).

## Arquitectura

- `risklab/numerics.py`: regresión, Taylor, trapecio y Simpson.
- `risklab/model.py`: procesamiento, validación temporal y riesgo.
- `risklab/data.py`: CSV y API pública.
- `main.py`: API HTTP y servidor local.
- `web/`: GUI HTML/CSS/JS sin dependencias externas.
- `tests/`: pruebas unitarias e integración HTTP.

La interfaz se ejecuta localmente y no requiere un servicio en la nube. No exponer este servidor directamente a Internet.

## Modelo y alcance

El modelo estima riesgo de un siguiente intervalo entre observaciones válidas (usualmente un día hábil); AR(1) de retornos logarítmicos y residuos normales. Las aproximaciones Taylor e integraciones se contrastan con referencias analíticas. El escenario determinista es una variación logarítmica aparte. No es una plataforma de trading ni un pronóstico garantizado. Revisar normalidad, calibración y datos fuera de muestra antes de cualquier uso no académico.

## Entrega GitHub

Crear un repositorio vacío y ejecutar:

```bash
git init
git add .
git commit -m "Implementar simulador de riesgo cambiario y documentación"
git branch -M main
git remote add origin URL_DEL_REPOSITORIO
git push -u origin main
git tag v1.0-release
git push origin v1.0-release
```

Completar nombres de autores, docente y fecha; confirmar modalidad grupal y lenguaje admitido con el docente. El repositorio remoto no se creó desde aquí.
