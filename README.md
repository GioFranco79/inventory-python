# Inventory Management System

Sistema de gestión de inventario construido con FastAPI y PostgreSQL.

## Requisitos Previos

Asegúrate de tener instalados los siguientes componentes en tu sistema Debian:

- **Python 3.9+**: `sudo apt install python3 python3-pip python3-venv`
- **Python 3.9+**: `sudo apt install python3 python3-pip python3-venv`

## Configuración

1.  **Clonar el repositorio** (si aún no lo has hecho):
    ```bash
    git clone <url-del-repositorio>
    cd inventory_system
    ```

2.  **Crear un entorno virtual**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Instalar dependencias**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configurar variables de entorno**:
    Copia el archivo de ejemplo.
    ```bash
    cp .env.example .env
    ```

## Ejecución

### Ejecutar la Aplicación

Inicia el servidor de desarrollo de FastAPI con Uvicorn:

```bash
uvicorn main:app --reload
```

La aplicación estará disponible en `http://localhost:8000`.
La base de datos SQLite `inventory.db` se creará automáticamente en el directorio raíz.

## Acceso

- **Login**: `http://localhost:8000/`
- **Documentación API**: `http://localhost:8000/docs`

## Notas Adicionales


- Las tablas de la base de datos se crearán automáticamente al iniciar la aplicación por primera vez.
