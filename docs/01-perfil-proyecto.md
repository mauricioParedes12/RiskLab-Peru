# Perfil de proyecto — RiskLab Perú
**UNSA · Facultad de Ingeniería de Producción y Servicios · Ingeniería de Sistemas**  
Métodos Numéricos · Autores y docente: completar

## Resumen ejecutivo
Se propone una herramienta local para cuantificar el riesgo que enfrentan las empresas importadoras cuando deben realizar pagos en dólares y cuentan con un presupuesto en soles. La aplicación estima la distribución condicional de retornos logarítmicos mediante regresión AR(1), aproxima el costo en soles con Taylor y calcula la probabilidad de exceder el presupuesto y el sobrecosto esperado mediante integración numérica. Se comparan dos cuadraturas y se analizan sus errores. La versión inicial usa una serie sintética reproducible, con importación o descarga de la serie oficial PD04638PD como ruta para el estudio empírico.

## I. Planteamiento del problema y objetivos
Las empresas que adquieren bienes en dólares y venden en soles se exponen a variaciones en los costos de sus obligaciones. Un cambio relativamente pequeño de la cotización puede reducir el margen disponible cuando el presupuesto es ajustado. El objetivo no es anticipar con certeza el dólar, sino expresar una exposición como probabilidad y sobrecosto esperado bajo hipótesis explícitas. ¿Cómo integrar regresión, Taylor e integración numérica para estimar el riesgo cambiario de una obligación de corto plazo?

**Objetivo general:** desarrollar un simulador computacional de riesgo cambiario mediante mínimos cuadrados, series de Taylor e integración numérica.

**Objetivos específicos:** (1) preparar y validar datos de tipo de cambio; (2) estimar una media condicional y volatilidad residual por regresión; (3) aproximar costos con Taylor y medir su error; (4) calcular probabilidad y sobrecosto con trapecio y Simpson; (5) verificar precisión y convergencia mediante referencias analíticas y pruebas; (6) implementar GUI configurable y exportación.

**Alcance:** una obligación fija en USD; horizonte de una observación futura; moneda PEN; simulación educativa sin costos bancarios ni coberturas. No se pretende asesorar decisiones reales.

## II. Marco teórico y formulación
Con S(t) como cotización, r(t)=ln(S(t)/S(t-1)). Se ajusta r(t)=a+b r(t-1)+e(t) mediante mínimos cuadrados centrados. La pendiente es Sxy/Sxx y el intercepto es media(y)-b media(x). La desviación residual se estima con sqrt(SSE/(n-2)); en tensión se multiplica por un factor k. Sea mu=a+b r(último), sigma=k s y Z normal estándar. R=mu+sigma Z.

El costo exacto es C=D S0 exp(R). Taylor de orden m lo aproxima mediante C_m=D S0 sum(R^j/j!, j=0..m). El umbral exacto de riesgo es z*= (ln(B/(D S0))-mu)/sigma. La probabilidad es la integral de phi(z) desde z* hasta infinito. El sobrecosto esperado es E[max(C-B,0)], aproximado al integrar max(C_m-B,0) phi(z) sobre la región de excedencia exacta. Se acota el intervalo a [-10,10]. Se calculan trapecio y Simpson compuestos con n par, y se contrastan con la cola normal y una fórmula lognormal exacta.

## III. Diseño del sistema
| ID | Requisito | Verificación |
|---|---|---|
| RF01 | Cargar CSV y demo | Archivo válido/inválido |
| RF02 | Ajustar regresión y validar cronológicamente | Coeficientes y RMSE |
| RF03 | Aproximar con Taylor 1–8 | Tabla de errores |
| RF04 | Integrar con trapecio y Simpson | Tabla de convergencia |
| RF05 | Simular monto, presupuesto y tensión | Variación de indicadores |
| RF06 | Exportar resultados CSV | Descarga desde navegador |
| RF07 | Consultar BCRP opcionalmente | Requiere red; pendiente verificación real |
| RNF01 | Separación GUI y motor | Módulos Python independientes |
| RNF02 | Validación y mensajes de error | Pruebas unitarias y GUI |
| RNF03 | Reproducibilidad | Demo, experimentos, resultados y pruebas |

Arquitectura: navegador → API HTTP local → validación CSV → regresión → distribución condicional → Taylor + integración → JSON → gráficas y exportación. El backend utiliza Python estándar, sin solvers de caja negra. MATLAB/Octave queda como herramienta de contraste opcional; confirmar lenguaje con el docente.

## IV. Plan de trabajo
Planteamiento/modelado → implementación matemática → integración y GUI → QA → experimentos → paper y defensa. La guía exige perfil, beta con QA, release final, paper de 6–8 páginas y exposición. La modalidad aparece individual; confirmar autorización de grupo.
