# NIKOTRON

Sistema de gestión de ventas e inventario de artículos tecnológicos para William Delgado.

## Documentación

- [Análisis y planificación](docs/analisis-planificacion.md)

## Estado del proyecto

Se agregó un MVP funcional con Django REST Framework para mostrar el avance del catálogo y del registro de ventas.

## Puesta en marcha

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Usuario demo: `vendedor` / `demo1234`.

## Endpoints para la demostración

- `GET /api/productos/`: catálogo público de productos activos. Acepta `?search=mouse`.
- `GET /api/productos/1/`: detalle de un producto.
- `GET /api/clientes/`: clientes (requiere autenticación).
- `POST /api/ventas/`: registra una venta y descuenta el inventario.
- `GET /api/ventas/`: muestra las ventas del vendedor autenticado.
- `/admin/`: administración completa de datos.

Ejemplo de registro de venta usando autenticación básica:

```bash
curl -u vendedor:demo1234 -X POST http://127.0.0.1:8000/api/ventas/ \
  -H "Content-Type: application/json" \
  -d '{"cliente": 1, "items": [{"producto": 1, "cantidad": 2}]}'
```

La API valida que exista stock, calcula el total y actualiza el inventario en una sola operación. Para probarla visualmente, abre `/api/` en el navegador: DRF mostrará una interfaz navegable.
