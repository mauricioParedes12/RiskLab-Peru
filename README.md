# RiskLab Perú

Simulador académico de riesgo cambiario para empresas importadoras peruanas, desarrollado para el curso de Métodos Numéricos de Ingeniería de Sistemas de la Universidad Nacional de San Agustín de Arequipa (2026-B).

El sistema integra regresión por mínimos cuadrados, series de Taylor y cuadratura numérica (trapecio compuesto y Simpson 1/3) para estimar la probabilidad de exceder un presupuesto en soles y el sobrecosto esperado de una obligación en dólares.

## Integrantes

- Mauricio Antonio Paredes Miranda
- Mijael Paul Leon Ramos

## Ejecución

Requisitos: Python 3.10 o superior y un navegador moderno. El software principal no requiere instalar paquetes con pip, Node.js ni una base de datos.

```powershell
git clone https://github.com/mauricioParedes12/RiskLab-Peru.git
cd RiskLab-Peru
python main.py
```

En Windows también se puede ejecutar `iniciar.bat`. En Linux se puede usar `python3`. Abrir http://127.0.0.1:8765 si no se abre el navegador automáticamente. Usar Ctrl+C para detener el servidor. Si el puerto está ocupado, ejecutar `python main.py --port 8766`.

## Uso y caso de estudio

El programa inicia con 522 cotizaciones sintéticas, que sirven como demostración y para pruebas reproducibles. Para reproducir el estudio histórico, importar `data/tipo_cambio_bcrp.csv`, configurar los parámetros y pulsar **Ejecutar análisis**.

| Parámetro | Valor |
|---|---:|
| Obligación en USD | 20 000 |
| Presupuesto en PEN | 67 406,54 |
| Orden de Taylor | 2 |
| Subintervalos | 128 |
| Multiplicador de volatilidad | 1 |
| Variación logarítmica de escenario | 5 % |

![Dashboard con datos históricos](docs/evidencias/01-dashboard.png)

El sistema cuenta con cinco pestañas: Resumen, Regresión, Taylor, Integración y Metodología. Permite modificar los escenarios, comparar errores y exportar resultados CSV.

## Datos históricos

Fuente: [BCRP, serie diaria PD04638PD](https://estadisticas.bcrp.gob.pe/estadisticas/series/diarias/resultados/PD04638PD/html/2020-01-01/2025-12-31/), tipo de cambio interbancario de venta (S/ por US$). Se utilizaron 1500 cotizaciones válidas del 02/01/2020 al 31/12/2025, tras omitir 66 registros sin cotización del archivo original de 1566 registros. La importación del archivo normalizado no descartó filas adicionales.

La descarga automática presentó problemas de formato en el servidor oficial. La ruta comprobada es descargar la serie manualmente desde [BCRPData](https://estadisticas.bcrp.gob.pe/estadisticas/series/diarias/tipo-de-cambio-nominal) e importarla:

```powershell
python download_bcrp.py --from-csv data/bcrp_original.csv
python run_experiments.py --csv data/tipo_cambio_bcrp.csv --amount 20000 --budget 67406.54 --out results/bcrp
```

La API puede intentarse con `python download_bcrp.py --start 2020-01-01 --end 2025-12-31`. Su funcionamiento depende del servicio externo; no se afirma que la descarga directa esté resuelta. Conservar el dataset sintético para las pruebas.

## Resultados experimentales

| Indicador | Resultado histórico |
|---|---:|
| Última cotización | S/ 3,3636 |
| Costo inicial | S/ 67 272,00 |
| Probabilidad de excedencia | 31,329 % |
| Sobrecosto esperado | S/ 56,84 |
| R² del ajuste completo | 0,02704 |
| RMSE de prueba AR(1) | 0,00277846 |
| RMSE de referencia (retorno cero) | 0,00279553 |
| Error absoluto de probabilidad Simpson, n=128 | 8,10 × 10⁻⁸ |
| Error absoluto de probabilidad trapecio, n=128 | 7,94 × 10⁻⁵ |

| Volatilidad simulada | Probabilidad | Sobrecosto esperado |
|---|---:|---:|
| 1× | 31,329 % | S/ 56,84 |
| 2× | 40,390 % | S/ 163,09 |
| 4× | 45,159 % | S/ 386,88 |

Los resultados históricos se encuentran en `results/bcrp/`; los archivos directamente en `results/` pertenecen al caso sintético original. La mejora del RMSE es modesta (0,61 %); no implica una capacidad predictiva alta.

## Pruebas y verificación

```powershell
python tools/generar_demo.py
python -m unittest discover -s tests -v
```

El 02/12/2026 se obtuvieron 19 pruebas aprobadas en 0,697 s, incluyendo regresión, Taylor, cuadraturas, validaciones CSV y servidor HTTP. El registro incluye una advertencia de liberación de recursos HTTP sin fallo de prueba.

En MATLAB, desde la raíz del repositorio:

```matlab
run('matlab/verificar.m')
```

La comprobación independiente se ejecutó con el dataset sintético: Simpson 0,3568943164; trapecio 0,3569589751; referencia 0,3568943865; sobrecosto Taylor S/ 74,49808159. No corresponde a la serie histórica. Las evidencias de interfaz con BCRP y las pruebas se conservan en `docs/evidencias/`.

## Arquitectura

![Arquitectura de RiskLab Perú](docs/figures/arquitectura.png)

| Ruta | Responsabilidad |
|---|---|
| `risklab/numerics.py` | Algoritmos numéricos implementados manualmente |
| `risklab/model.py` | Ajuste, validación temporal y cálculo de riesgo |
| `risklab/data.py` | Validación CSV y acceso a BCRP |
| `main.py` | Servidor HTTP local y API |
| `web/` | Interfaz HTML, CSS y JavaScript |
| `tests/` | Pruebas automatizadas |
| `matlab/` | Verificación independiente |
| `results/bcrp/` | Resultados históricos reproducibles |

## Documentación

- [Perfil del proyecto](docs/01-perfil-proyecto.md)
- [Reporte QA](docs/02-reporte-QA.md)
- [Guion de sustentación](docs/03-guion-defensa.md)
- [Evidencias](docs/evidencias/)

## Alcance y limitaciones

El horizonte es la siguiente observación válida, usualmente el siguiente día hábil; no es una proyección mensual o anual. El modelo supone residuos normales y volatilidad constante, no incorpora coberturas ni comisiones y trunca las colas de integración a ±10 desviaciones estándar. La probabilidad y el exceso esperado dependen de estas hipótesis. El exceso esperado incluye los escenarios sin sobrecosto; no representa una pérdida segura ni máxima. Herramienta académica, no de asesoramiento financiero. El servidor está destinado al uso local.

## Licencia

Consultar [LICENSE](LICENSE).
