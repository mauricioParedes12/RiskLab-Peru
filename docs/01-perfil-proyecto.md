# Perfil del proyecto — RiskLab Perú

**Universidad Nacional de San Agustín de Arequipa**  
Facultad de Ingeniería de Producción y Servicios · Escuela Profesional de Ingeniería de Sistemas  
Curso: Métodos Numéricos · 2026-B · Versión D  
Integrantes: Mauricio Antonio Paredes Miranda y Mijael Paul Leon Ramos  
Docente: completar · Fecha de revisión: 02/12/2026

## Resumen ejecutivo

RiskLab Perú es una herramienta computacional que permite evaluar el riesgo cambiario de una empresa importadora que debe cubrir una obligación en dólares con un presupuesto en soles. Se integran tres métodos del curso: regresión por mínimos cuadrados para estimar la distribución condicional de los rendimientos, series de Taylor para aproximar el costo de la obligación e integración numérica para estimar la probabilidad de exceder el presupuesto y el sobrecosto esperado.

El proyecto cuenta con una interfaz gráfica local, algoritmos implementados manualmente y experimentos con 1500 cotizaciones de la serie PD04638PD del BCRP entre 2020 y 2025. El caso de estudio utiliza una obligación hipotética de USD 20 000 y un presupuesto de S/ 67 406,54. Se complementa con pruebas automatizadas, comparación analítica y una verificación independiente de un caso sintético en MATLAB.

## I. Planteamiento del problema y justificación

Una empresa que importa productos y percibe ingresos en soles se encuentra expuesta a variaciones del tipo de cambio entre el momento en que establece su presupuesto y el momento en que realiza el pago. Si el dólar se aprecia frente al sol, el costo de la obligación aumenta y puede superar el monto previsto. Un presupuesto fijo no refleja por sí mismo esa incertidumbre.

El problema consiste en transformar las observaciones históricas en indicadores de riesgo que puedan interpretarse de manera clara. Los métodos numéricos permiten estimar parámetros de un modelo, aproximar funciones no lineales y evaluar integrales, además de controlar los errores de los cálculos. Se propone una solución reproducible que facilite el análisis de escenarios, sin prometer predicciones exactas del mercado.

**Pregunta:** ¿Cómo integrar regresión por mínimos cuadrados, series de Taylor e integración numérica en un sistema que estime el riesgo de exceder un presupuesto por fluctuaciones cambiarias?

## II. Objetivos

**Objetivo general:** desarrollar un simulador computacional de riesgo cambiario mediante la aplicación conjunta de regresión, Taylor e integración numérica.

### Objetivos específicos

1. Obtener, normalizar y validar datos históricos del tipo de cambio USD/PEN.
2. Estimar los parámetros de un modelo autorregresivo AR(1) mediante mínimos cuadrados y evaluar su desempeño fuera de muestra.
3. Aproximar el costo financiero mediante polinomios de Taylor de distintos órdenes y cuantificar el error de truncamiento.
4. Implementar trapecio compuesto y Simpson 1/3 para estimar la probabilidad de excedencia y el sobrecosto esperado.
5. Evaluar la precisión, convergencia y comportamiento del sistema frente a escenarios de volatilidad.
6. Integrar los métodos en una interfaz gráfica configurable con exportación de resultados y manejo de entradas inválidas.

## III. Marco teórico y formulación matemática

### 3.1. Rendimientos y regresión

Sea S(t) la cotización en soles por dólar. El rendimiento logarítmico es r(t) = ln(S(t)/S(t−1)). Se ajusta r(t) = a + b·r(t−1) + ε(t) por mínimos cuadrados. El coeficiente b es la suma de productos centrados dividida por la suma de cuadrados centrados del predictor; a = media(y) − b·media(x). La desviación residual se estima como s = sqrt(SSE/(N−2)), donde N es el número de pares de rendimientos usados en el ajuste.

La validación utiliza una división cronológica 80/20, con 1198 pares de entrenamiento y 300 de prueba. La predicción de un paso se evalúa con rezago observado y se compara con un rendimiento cero. El modelo se reajusta con todos los datos para calcular el riesgo de la siguiente observación.

### 3.2. Series de Taylor

Para una obligación D, cotización inicial S₀ y rendimiento logarítmico R, el costo exacto es C(R) = D·S₀·exp(R). Taylor alrededor de cero aproxima exp(R) por la suma de Rʲ/j! desde j=0 hasta m. La aproximación de segundo orden es C₂(R) = D·S₀·(1 + R + R²/2). Se comparan órdenes 1 a 8 frente a la exponencial exacta mediante errores absolutos y relativos.

### 3.3. Integración numérica y riesgo

Se supone R = μ + σZ, con Z normal estándar, μ = a + b·r(último) y σ = k·s. El factor k representa el escenario de volatilidad. Para un presupuesto B, el umbral estandarizado exacto es z* = [ln(B/(D·S₀)) − μ]/σ.

La probabilidad de excedencia se obtiene integrando la densidad normal estándar φ(z) desde z* hasta infinito. El sobrecosto esperado es E[max(C−B,0)], que se aproxima integrando max(Cₘ−B,0)·φ(z) en la zona de excedencia exacta. El intervalo se limita a ±10 desviaciones estándar. Se aplican trapecio compuesto (orden teórico 2) y Simpson 1/3 (orden teórico 4), con subintervalos pares, y se contrastan con referencias normal y lognormal. El error de cuadratura se distingue del error de aproximación de Taylor.

![Flujo metodológico](figures/flujo-metodologico.png)

## IV. Requerimientos y diseño

| ID | Requerimiento funcional | Criterio de aceptación |
|---|---|---|
| RF01 | Importar CSV y utilizar datos demo | Lectura de registros válidos y rechazo de duplicados |
| RF02 | Ajustar AR(1) | Mostrar parámetros, R² y RMSE de prueba |
| RF03 | Aproximar con Taylor | Comparar órdenes 1 a 8 con referencia exacta |
| RF04 | Integrar mediante trapecio y Simpson | Mostrar probabilidad, exceso y convergencia |
| RF05 | Configurar escenarios | Cambiar obligación, presupuesto y volatilidad |
| RF06 | Exportar resultados | Descargar CSV con métricas y tablas |
| RF07 | Acceder a BCRP | Importación manual funcional; descarga directa sujeta al servicio |

| ID | Requerimiento no funcional | Criterio |
|---|---|---|
| RNF01 | Modularidad | Separación de datos, métodos, modelo y frontend |
| RNF02 | Robustez | Validación de entradas y manejo de excepciones |
| RNF03 | Reproducibilidad | Datos, scripts, resultados y pruebas disponibles |
| RNF04 | Portabilidad | Python estándar y navegador local |
| RNF05 | Trazabilidad | Historial de Git y documentación de resultados |

### 4.1. Arquitectura

![Arquitectura del sistema](figures/arquitectura.png)

El navegador envía los parámetros y el CSV mediante HTTP local a `main.py`. El módulo `risklab/data.py` procesa y valida los datos; `risklab/model.py` organiza el análisis y utiliza las funciones de `risklab/numerics.py`. El resultado JSON se devuelve a la interfaz para generar indicadores, gráficas y tablas. No se requieren servicios de almacenamiento ni infraestructura externa para el análisis de archivos locales.

### 4.2. Tecnologías

Python estándar, HTML, CSS y JavaScript; Git y GitHub para versiones; MATLAB para contraste independiente. El repositorio es https://github.com/mauricioParedes12/RiskLab-Peru.

## V. Plan de trabajo y alcance

La guía establece el periodo del 26/11/2026 al 03/12/2026. El orden de trabajo comprende planteamiento, modelado, implementación matemática, integración de la interfaz, pruebas, experimentos históricos, documentación y sustentación. Este orden representa las etapas del proyecto, no un registro diario de fechas que no hayan sido documentadas.

El sistema estudia una obligación fija en dólares y una siguiente observación válida. No incorpora comisiones, coberturas ni predicciones de largo plazo. Los escenarios de empresa y presupuesto son hipotéticos; las cotizaciones son históricas. La aprobación de la modalidad grupal y cualquier restricción de lenguaje deben confirmarse con el docente.

## Referencias de base

[1] Banco Central de Reserva del Perú, “Tipo de cambio — TC Interbancario (S/ por US$) — Venta”, serie PD04638PD. https://estadisticas.bcrp.gob.pe/estadisticas/series/diarias/tipo-de-cambio-nominal

[2] Guía de Práctica de Laboratorio 11, Trabajo Final de Métodos Numéricos, UNSA, 2026.

[3] RiskLab Perú, código fuente y resultados reproducibles. https://github.com/mauricioParedes12/RiskLab-Peru
