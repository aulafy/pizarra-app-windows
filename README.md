# Pizarra para Windows · versión preliminar

Análisis local de fútbol amateur basado en [Pizarra para Mac 0.9.5](https://github.com/aulafy/pizarra-app-mac/tree/d69352b3ec74ba513f26ce568789ee8a5b6c9280). Licencia AGPL-3.0. Las métricas son orientativas.

## Arranque en Windows 10 y 11 x64

1. Descarga el paquete Pizarra-Windows-x64 de la última ejecución correcta de [Windows](../../actions/workflows/windows.yml). Extrae todo en una carpeta con permisos de escritura.
2. Abre Pizarra.exe (o Pizarra.cmd). La primera instalación requiere internet y varios GB libres para Python 3.12 y PyTorch CPU. Si usas el código fuente, instala antes uv y añádelo al PATH.
3. En la biblioteca pulsa Descargar modelos. Después abre un vídeo local. Deja la consola abierta mientras trabajas. Ctrl+C detiene el servidor.
4. Utiliza siempre la misma carpeta. Los vídeos y análisis se guardan en uploads, output y web/data. Haz una copia antes de actualizar.

La interfaz abre Edge en modo aplicación o el navegador predeterminado. El servidor escucha en 127.0.0.1:8795. La descarga de detectores depende de los originales de Roboflow Sports en Google Drive. SigLIP y los modelos de movimiento proceden de las publicaciones de Mac. Las funciones exclusivas de Apple como MLX quedan fuera de esta edición. El paquete no tiene firma de editor.

Los documentos históricos de Mac se conservan como referencia. Las instrucciones para Windows son las de esta página.
