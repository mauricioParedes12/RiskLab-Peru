# Herramientas de desarrollo (opcionales)

- `python tools/generar_demo.py`: recrea el dataset sintético, semilla 2026.
- `python tools/generar_documentacion.py`: fuente editable del borrador PDF y PPTX de demostración. Requiere matplotlib, reportlab, Pillow y python-pptx, además de Liberation Serif instalada (ajustar ruta según sistema). Ejecutar desde la raíz. Incluye texto y números correspondientes al caso sintético; editar los textos y resultados antes de generar documentación de datos reales.
- `PYTHONPATH=. python tools/verificar_gui.py`: verificación de la GUI mediante puente directo a Python. Requiere Playwright y Chromium en la ruta indicada; adaptar ruta a la máquina. En Windows se puede establecer `$env:PYTHONPATH="."`. Las pruebas HTTP independientes no requieren estas dependencias.

Ninguna dependencia opcional es necesaria para ejecutar el software principal.
