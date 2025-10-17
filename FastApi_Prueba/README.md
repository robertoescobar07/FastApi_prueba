# Chat Message Processing API - Evaluación Técnica

Una API RESTful para procesar y almacenar mensajes de chat, construida con FastAPI y SQLite.

## Características

-  Recepción y validación de mensajes
-  Procesamiento de contenido (filtrado de palabras inapropiadas)
-  Almacenamiento en base de datos SQLite
-  Recuperación de mensajes con paginación y filtros
-  Manejo completo de errores con formato especificado
-  Tests automatizados con Pytest

## Stack Tecnológico

- Python 3.10+
- FastAPI
- SQLite
- SQLAlchemy
- Pydantic
- Pytest

## Instalación

1. Clonar el repositorio
2. Crear entorno virtual: `python -m venv venv`
3. Activar entorno virtual: 
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`
4. Instalar dependencias: `pip install -r requirements.txt`

## Ejecución

```bash
# Desarrollo con auto-reload
uvicorn main:app --reload

