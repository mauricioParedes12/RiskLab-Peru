# Reporte de aseguramiento de calidad — RiskLab Perú

UNSA · Métodos Numéricos · 2026-B  
Mauricio Antonio Paredes Miranda y Mijael Paul Leon Ramos  
Validación local: 02/12/2026 · Beta identificada como `v0.9-beta`; revisión posterior a la beta.

## 1. Alcance

Se evaluó el motor matemático, la importación de CSV, la API HTTP local y la interfaz. Las pruebas controladas utilizan el dataset sintético; la experimentación utiliza la serie histórica PD04638PD. Se contrastan resultados numéricos con referencias analíticas y se documenta una comprobación independiente en MATLAB con datos sintéticos.

## 2. Pruebas automatizadas

Comando: `python -m unittest discover -s tests -v`.

**Resultado: 19 pruebas aprobadas, 0 fallos, 0 errores, 0,697 s.**

| Grupo | Pruebas | Resultado |
|---|---|---|
| Regresión | regression_exact, regression_constant | 2/2 |
| Taylor | taylor_zero, taylor_convergence, taylor_loss | 3/3 |
| Integración y normal | trapezoid_linear, simpson_cubic, simpson_odd, normal, tail | 5/5 |
| Validación CSV y periodo | csv_duplicate, csv_invalid, csv_skip, period | 4/4 |
| Modelo y parámetros | bad_amount, bad_n, budget_monotonic, pipeline | 4/4 |
| Servidor | http | 1/1 |

Los estados HTTP 200 y 400 corresponden a solicitudes correctas y al rechazo esperado de una solicitud inválida. Se observó una `ResourceWarning` relacionada con la limpieza de un objeto HTTPError; no provocó una prueba fallida y queda como mejora de mantenimiento.

![Evidencia de pruebas automatizadas](evidencias/11-pruebas.png)

## 3. Verificación matemática en MATLAB

Comando: `run('matlab/verificar.m')`. Se ejecutó el caso sintético, independiente del estudio BCRP.

| Magnitud | Resultado |
|---|---:|
| Intercepto | −0,0000064524 |
| Pendiente | 0,1127038806 |
| Desviación residual | 0,0041046765 |
| Probabilidad Simpson | 0,3568943164 |
| Probabilidad trapecio | 0,3569589751 |
| Probabilidad de referencia | 0,3568943865 |
| Sobrecosto esperado Taylor | S/ 74,49808159 |

Los errores absolutos de probabilidad son aproximadamente 7,01×10⁻⁸ para Simpson y 6,46×10⁻⁵ para trapecio. La verificación demuestra la precisión de la cuadratura bajo las hipótesis del caso sintético, no una validación predictiva del mercado.

![Verificación independiente en MATLAB](evidencias/12-matlab.png)

## 4. Integración con datos históricos

El CSV original identifica la serie PD04638PD del BCRP. De 1566 registros se excluyeron 66 sin cotización; quedaron 1500 observaciones válidas sin fechas repetidas. El análisis del CSV normalizado descartó 0 filas. Se ejecutó el flujo desde la importación hasta la generación de `analysis.json`, `history.csv`, `conv.csv`, `taylor.csv`, `test.csv` y `scenarios.csv` en `results/bcrp/`.

Configuración: USD 20 000, presupuesto S/ 67 406,54, Taylor de orden 2, 128 subintervalos, volatilidad 1× y variación logarítmica de escenario de 0,05. Se obtuvo 31,329 % de probabilidad y S/ 56,84 de exceso esperado, coincidentes con la interfaz.

| Verificación histórica | Resultado |
|---|---:|
| RMSE de prueba AR(1) | 0,00277846 |
| RMSE de retorno cero | 0,00279553 |
| Error absoluto de Taylor, orden 2, escenario 0,05 | S/ 1,419195 |
| Error absoluto de probabilidad Simpson, n=128 | 8,1023×10⁻⁸ |
| Error absoluto de probabilidad trapecio, n=128 | 7,9399×10⁻⁵ |
| Error de cuadratura del exceso, Simpson | S/ 0,00003959 |
| Error de Taylor del exceso frente a referencia exacta | S/ 0,00063547 |

Las referencias analíticas no verifican las hipótesis estadísticas. El R² de 0,02704 y la mejora modesta del RMSE reflejan una capacidad predictiva limitada.

## 5. Pruebas de interfaz y evidencias

| ID | Funcionalidad comprobada | Resultado observado | Evidencia |
|---|---|---|---|
| GUI-01 | Importar datos y mostrar resumen | 1500 registros, 31,329 %, S/ 56,84 | [01](evidencias/01-dashboard.png) |
| GUI-02 | Mostrar ajuste AR(1) | Parámetros, RMSE y gráfica | [02](evidencias/02-regresion.png) |
| GUI-03 | Mostrar aproximaciones Taylor | Órdenes 1–8 y errores | [03](evidencias/03-taylor.png) |
| GUI-04 | Comparar cuadraturas | Tabla y curva de convergencia | [04](evidencias/04-integracion.png) |
| GUI-05 | Consultar metodología | Explicación y limitaciones visibles | [05](evidencias/05-metodologia.png) |
| GUI-06 | Escenario base | 31,329 %; S/ 56,84 | [06](evidencias/06-volatilidad-normal.png) |
| GUI-07 | Tensión 2× | 40,390 %; S/ 163,09 | [07](evidencias/07-volatilidad-elevada.png) |
| GUI-08 | Tensión 4× | 45,159 %; S/ 386,88 | [08](evidencias/08-volatilidad-extrema.png) |
| GUI-09 | Exportación CSV | Archivo descargado y abierto; Excel muestra comas sin separar por configuración regional | [09](evidencias/09-exportacion.png) |
| GUI-10 | Rechazo de monto negativo | El navegador exige valor ≥ 1 antes de enviar el formulario | [10](evidencias/10-validacion-error.png) |

![Interfaz de análisis](evidencias/01-dashboard.png)

![Validación de entrada negativa](evidencias/10-validacion-error.png)

La captura de validación muestra la restricción del formulario; la comprobación del backend está cubierta por `test_bad_amount` y `test_http`. No se interpreta como una prueba exhaustiva de usabilidad o seguridad.

## 6. Registro de incidencias

| Incidencia | Acción | Estado |
|---|---|---|
| API BCRP devuelve contenido no JSON o no CSV esperado | Alternativa de importación manual `--from-csv` | Mitigada; descarga automática sigue sin verificarse |
| Líneas vacías en CSV normalizado | Eliminar líneas vacías sin cambiar cotizaciones | Resuelta para el archivo utilizado |
| Dataset sintético ausente | Regenerar con `tools/generar_demo.py` | Resuelta; 19 pruebas aprobadas |
| Advertencia HTTPError al finalizar test | Registrar para corregir cierre explícito de recursos | Pendiente no bloqueante |
| CSV en una columna de Excel | Importar con delimitador coma | Limitación de presentación, no de cálculo |

## 7. Conclusión

El software superó las pruebas automatizadas y se reprodujeron los indicadores del caso histórico en la interfaz. Simpson mostró menor error de cuadratura que el trapecio en el caso evaluado y Taylor mostró convergencia con el orden. El sistema es adecuado para la demostración académica con las limitaciones indicadas. Antes del release definitivo corresponde revisar los documentos y realizar una prueba de ejecución desde una copia limpia del repositorio.
