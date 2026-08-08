# NIKOTRON

Sistema de gestión de ventas e inventario de artículos tecnológicos. Este repositorio contiene la interfaz web construida con Django, que presenta el catálogo, resume el estado del inventario y registra ventas consumiendo la API REST del proyecto anterior del equipo.

**Cliente:** William Delgado · **Equipo:** Jorge Colamarco y Josías Pérez

## Qué hace

La aplicación reúne en cinco pantallas las operaciones que necesita un comercio pequeño para trabajar a diario. Cualquier visitante puede recorrer el catálogo y comprobar precios y existencias sin iniciar sesión, mientras que registrar una venta o dar de alta un producto exige autenticarse. Las pantallas obtienen su información mediante llamadas HTTP a la API de inventario, de modo que las reglas del negocio viven en el servicio remoto y la interfaz se encarga de presentarlas, validar la entrada y comunicar los errores de forma comprensible.

## Arquitectura

```mermaid
flowchart LR
    N[Navegador] --> P[Plantillas Django]
    P --> V[page_views.py]
    V --> C[web_api.py]
    C -->|HTTP + token Bearer| A[API de inventario<br/>127.0.0.1:8002]
    V -.-> M[(SQLite<br/>modelo local)]
    D[API interna DRF<br/>/api/] --> M
```

El proyecto tiene dos capas que conviene distinguir. Las páginas web consumen la API externa a través de un cliente HTTP propio, y en paralelo existe una API interna escrita con Django REST Framework que documenta el modelo del dominio y aplica las reglas transaccionales de una venta sobre la base de datos local.

## Pantallas

| Ruta | Descripción | Acceso |
|---|---|---|
| `/` | Panel con indicadores del inventario y artículos por reponer | Público |
| `/productos/` | Catálogo con búsqueda por código, nombre o descripción | Público |
| `/productos/nuevo/` | Alta de un artículo enviada hacia la API | Autenticado |
| `/ventas/` | Registro de una venta y listado de las operaciones guardadas | Autenticado |
| `/login/` y `/logout/` | Ingreso que obtiene el token de la API y cierre de sesión | Público |
| `/admin/` | Panel de administración sobre el modelo local | Administrador |

## Estructura del proyecto

```
Web-Django/
├── manage.py
├── requirements.txt
├── docs/
│   └── analisis-planificacion.md      Análisis, historias de usuario y planificación
├── nikotron/
│   ├── settings.py                    Configuración, idioma y dirección de la API
│   └── urls.py                        Rutas de páginas, API interna y administración
└── inventario/
    ├── models.py                      Producto, Cliente, Venta y DetalleVenta
    ├── serializers.py                 Validación y creación transaccional de la venta
    ├── views.py                       Recursos REST internos
    ├── page_views.py                  Vistas de las páginas y control de sesión
    ├── web_api.py                     Cliente HTTP hacia la API de inventario
    ├── tests.py                       Suite de 14 pruebas
    ├── management/commands/seed_demo.py
    ├── static/inventario/             Hoja de estilos y logotipo vectorial
    └── templates/inventario/          Las seis plantillas de la interfaz
```

## Puesta en marcha

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Abre `http://127.0.0.1:8000/` en el navegador. El comando de demostración crea el usuario `vendedor` con la contraseña `demo1234`, tres artículos tecnológicos y un cliente de ejemplo, lo que basta para recorrer todas las pantallas.

Las páginas que consumen la API remota necesitan que ese servicio esté ejecutándose. Sin él la interfaz sigue cargando y muestra un aviso en lugar de fallar, así que puedes revisar el diseño aunque la API no esté disponible.

## Configuración

Copia `.env.example` como `.env` en la raíz del proyecto y ajusta los valores. El proyecto lee ese archivo al iniciar, y cualquier variable definida en la terminal tiene prioridad sobre lo que guardes ahí.

| Variable | Contenido | Valor por defecto |
|---|---|---|
| `API_BASE_URL` | Dirección base de la API de inventario | `http://127.0.0.1:8002` |
| `API_TIMEOUT` | Segundos de espera antes de considerar fallida la llamada | `5` |

## API interna

Además de las páginas, el proyecto expone recursos REST navegables desde `/api/`.

| Método y ruta | Propósito | Acceso |
|---|---|---|
| `GET /api/productos/` | Catálogo de productos activos, acepta `?search=mouse` | Público |
| `GET /api/productos/{id}/` | Detalle de un producto | Público |
| `GET` y `POST /api/clientes/` | Consulta y alta de clientes | Autenticado |
| `GET` y `POST /api/ventas/` | Ventas del vendedor y registro de una nueva | Autenticado |

Ejemplo de registro de una venta con autenticación básica:

```bash
curl -u vendedor:demo1234 -X POST http://127.0.0.1:8000/api/ventas/ \
  -H "Content-Type: application/json" \
  -d '{"cliente": 1, "items": [{"producto": 1, "cantidad": 2}]}'
```

La operación verifica que exista inventario suficiente, bloquea la fila del producto mientras descuenta sus unidades, calcula el total a partir del precio vigente y guarda todo dentro de una sola transacción.

## Modelo de datos

| Entidad | Campos principales | Restricciones |
|---|---|---|
| `Producto` | Código, nombre, descripción, precio, existencia y estado | Código único y precio mayor que cero |
| `Cliente` | Nombre, correo electrónico y teléfono | Correo electrónico único |
| `Venta` | Cliente, vendedor, total y fecha | Borrado restringido para conservar el historial |
| `DetalleVenta` | Venta, producto, cantidad y precio unitario | Un producto no se repite dentro de la misma venta |

## Pruebas

```bash
python manage.py check
python manage.py test inventario -v 2
```

La suite cubre catorce casos repartidos en tres grupos. `VentaApiTests` verifica las reglas de la API interna, `PaginasWebTests` comprueba la integración de las páginas con el servicio remoto sustituyéndolo por un doble de prueba, y `MejorasFrontendTests` revisa el resumen del panel, el filtro del catálogo, la protección del formulario y los elementos de la identidad visual.
