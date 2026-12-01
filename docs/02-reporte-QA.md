# Reporte QA — RiskLab Perú

## Alcance y evidencia
Motor matemático, API local y frontend implementados. Se ejecutaron 19 pruebas automatizadas en Python y validación de sintaxis JS. Chromium bloqueó la navegación HTTP en el entorno; se verificó la interfaz renderizada con un puente a las funciones Python, y se probó HTTP por separado con unittest. Registros: `test-results.txt`, `browser-qa.txt` y `dashboard.png`.

| Prueba | Criterio | Resultado |
|---|---|---|
| Regresión | Recta conocida y predictor constante | Aprobada |
| Taylor | exp(0) y reducción de error al aumentar orden | Aprobada |
| Trapecio | Integral lineal exacta | Aprobada |
| Simpson | Integral cúbica exacta y rechazo n impar | Aprobada |
| Normal | Integral de 0 a 10 igual a 0.5 dentro de tolerancia | Aprobada |
| CSV | Rechazo de encabezados/duplicados y descarte de fila inválida | Aprobada |
| Modelo | Coincidencia con cola analítica y monotonicidad en presupuesto | Aprobada |
| Sobrecosto | Menor error con Taylor de orden 6 que orden 2 | Aprobada |
| Parámetros | Rechazo de monto negativo y n impar | Aprobada |
| Cola extrema | Resultado 0 dentro del intervalo truncado | Aprobada |
| HTTP | GET GUI, POST análisis, respuesta 400 por CSV inválido | Aprobada |
| GUI | Pestañas, tensión, exportación, error y restauración | Aprobada con puente local |
| Descarga BCRP | Consulta HTTPS real y formato oficial | Pendiente (red restringida) |
| MATLAB/Octave | Ejecución del script independiente | Pendiente (no instalado) |

## Incidencias y limitaciones
- Se invalidó la exportación cuando el análisis falla o cambia la fuente, para evitar etiquetar resultados anteriores como nuevos.
- La API BCRP no fue accesible en el entorno. El descargador se incluye y los datos demo se identifican explícitamente como sintéticos.
- El error de cuadratura puede ser grande para pocos subintervalos y colas extremas. No se fuerza artificialmente la monotonía de los errores.
- El modelo AR(1) no supera al pronóstico de retorno cero en el demo. No se presenta como evidencia predictiva favorable.
- Queda pendiente ejecutar con datos reales, repetir validación, actualizar paper y comprobar en la máquina de sustentación.
