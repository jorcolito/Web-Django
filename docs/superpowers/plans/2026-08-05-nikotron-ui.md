# NIKOTRON UI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Mejorar la interfaz Django de NIKOTRON con el azul de la marca, un logo local y una presentación simple para un proyecto de clase.

**Architecture:** Se conservará Django con plantillas del servidor y la integración existente con la API REST. La identidad visual vivirá en un CSS local y un SVG local reutilizable desde la plantilla base; no se agregan librerías frontend ni cambios en Supabase.

**Tech Stack:** Django templates, CSS, SVG, Django test client.

## Global Constraints

- Mantener las rutas y el comportamiento actual de productos, ventas, login y logout.
- No modificar la API REST ni el esquema de Supabase.
- No agregar dependencias externas.
- Mantener textos en español y una complejidad apropiada para un proyecto de clase.

---

### Task 1: Cobertura de la identidad visual

**Files:**
- Modify: `inventario/tests.py`

**Interfaces:**
- Consumes: Las rutas existentes `inicio`, `productos-web`, `producto-nuevo`, `ventas-web` y `login`.
- Produces: Pruebas que describen el logo, la paleta de marca y los accesos principales que todas las páginas deben mostrar.

- [ ] **Step 1: Write the failing test**

Agregar pruebas que soliciten la página de inicio y la página de login y comprueben que aparece el SVG local, las variables de color de NIKOTRON y los enlaces principales.

- [ ] **Step 2: Run test to verify it fails**

Run: `python manage.py test inventario.MejorasFrontendTests -v 1`

Expected: FAIL porque la plantilla actual no contiene el logo ni las nuevas clases de marca.

- [ ] **Step 3: Write minimal implementation**

Actualizar las plantillas y el CSS para incluir los selectores comprobados por las pruebas.

- [ ] **Step 4: Run test to verify it passes**

Run: `python manage.py test inventario.MejorasFrontendTests -v 1`

Expected: PASS.

### Task 2: Logo y estilos NIKOTRON

**Files:**
- Create: `inventario/static/inventario/logo-nikotron.svg`
- Create: `inventario/static/inventario/styles.css`
- Modify: `inventario/templates/inventario/base.html`

**Interfaces:**
- Consumes: Bloques Django existentes y estado `user.is_authenticated`.
- Produces: Un encabezado, navegación, estados, tarjetas, tablas y formularios con la paleta azul oscuro/blanco de NIKOTRON.

- [ ] **Step 1: Write the failing test**

Usar las pruebas de Task 1 para fijar los nombres de archivo y clases públicas del diseño antes de cambiar el markup.

- [ ] **Step 2: Run test to verify it fails**

Run: `python manage.py test inventario.MejorasFrontendTests -v 1`

Expected: FAIL con las aserciones de logo y paleta.

- [ ] **Step 3: Write minimal implementation**

Crear un SVG sencillo basado en la referencia adjunta y mover los estilos a `styles.css`. La plantilla base cargará `{% load static %}`, mostrará el logo en el encabezado y mantendrá los enlaces existentes.

- [ ] **Step 4: Run test to verify it passes**

Run: `python manage.py test inventario.MejorasFrontendTests -v 1`

Expected: PASS.

### Task 3: Ajustar las vistas de contenido al diseño

**Files:**
- Modify: `inventario/templates/inventario/inicio.html`
- Modify: `inventario/templates/inventario/productos.html`
- Modify: `inventario/templates/inventario/producto_nuevo.html`
- Modify: `inventario/templates/inventario/ventas.html`
- Modify: `inventario/templates/inventario/login.html`

**Interfaces:**
- Consumes: Los mismos contextos de cada vista, incluyendo `productos`, `ventas`, `clientes`, `error`, `mensaje` y `stock_bajo`.
- Produces: Pantallas coherentes, legibles y utilizables en escritorio y pantallas pequeñas.

- [ ] **Step 1: Write the failing test**

Ampliar las pruebas de plantillas para comprobar que el dashboard conserva el resumen, el catálogo conserva la búsqueda y ventas conserva el formulario.

- [ ] **Step 2: Run test to verify it fails**

Run: `python manage.py test inventario -v 1`

Expected: FAIL solo si algún bloque requerido no está presente durante el ajuste.

- [ ] **Step 3: Write minimal implementation**

Usar contenedores y clases compartidas (`pagina`, `cabecera-pagina`, `tarjetas`, `tabla-contenedor`, `formulario`, `boton-principal`) sin cambiar nombres de campos ni URLs.

- [ ] **Step 4: Run test to verify it passes**

Run: `python manage.py test inventario -v 1`

Expected: PASS.

### Task 4: Verification y validation del entregable

**Files:**
- Check: `inventario/tests.py`
- Check: Todas las plantillas en `inventario/templates/inventario/`

**Interfaces:**
- Consumes: El servidor Django y, si está disponible, la API REST existente en `http://127.0.0.1:8002`.
- Produces: Evidencia de pruebas automáticas, revisión de Django y prueba manual de navegación y visualización.

- [ ] **Step 1: Run automated verification**

Run: `python manage.py check` y `python manage.py test inventario -v 1`.

Expected: El chequeo no reporta problemas y los tests terminan con 0 fallos.

- [ ] **Step 2: Run real validation**

Abrir `/`, `/productos/`, `/productos/nuevo/`, `/ventas/` y `/login/`; verificar logo, colores, enlaces, búsqueda y formulario. Con el servidor API activo, confirmar que los productos se cargan desde la API.

- [ ] **Step 3: Inspect the final diff**

Run: `git diff --check` y `git status --short`.

Expected: Sin errores de espacios y con cambios limitados a la interfaz y sus pruebas.
