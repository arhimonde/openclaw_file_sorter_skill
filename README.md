# OpenClaw Smart File Sorter Skill

Este proyecto proporciona un skill inteligente para organizar archivos de forma automatizada mediante el agente de IA **OpenClaw**. Expone un conjunto de herramientas basadas en FastAPI para que el LLM pueda examinar, analizar, mover y limpiar directorios de manera autónoma y segura dentro del entorno local.

## Características Destacadas

*   **Sandboxing de Seguridad Estricto**: Todas las operaciones de archivos se restringen herméticamente al directorio seguro de Descargas del usuario (`~/Downloads`). Bloquea activamente inyecciones de rutas absolutas y ataques de Directory Traversal (`../..`).
*   **Capacidades Autónomas**:
    *   **Listar Archivos (`list_files`)**: Explora el directorio raíz o subcarpetas, diferenciando visualmente carpetas mediante un sufijo `/`.
    *   **Obtener Metadatos (`get_file_metadata`)**: Extrae la extensión del archivo, tamaño preciso calculado en Megabytes, fecha de creación y fecha de modificación.
    *   **Mover Archivos (`move_file`)**: Mueve archivos entre directorios, creando las carpetas de destino automáticamente de ser necesario.
    *   **Eliminar Archivos (`delete_file`)**: Borra permanentemente archivos obsoletos o temporales con manejo de errores de permisos integrado.
*   **Auto-Registro Integrado**: Al arrancar el servicio en el puerto `5001`, se registran automáticamente los 4 endpoints en el Gateway de OpenClaw (`http://127.0.0.1:18789`) suministrando descripciones extensas y estructuras de parámetros que el LLM sabe interpretar nativamente.

## Estructura del Código

```text
openclaw_file_sorter_skill/
├── README.md
├── requirements.txt
├── file_tools.py
└── main.py
```

## Guía de Inicio Rápido

1. Instala los requerimientos del proyecto:
   ```bash
   pip install -r requirements.txt
   ```
2. Ejecuta el plugin del servidor:
   ```bash
   python main.py
   ```

El servidor local se desplegará en `http://127.0.0.1:5001` y enlazará las habilidades inmediatamente en tu servidor de OpenClaw Gateway.
