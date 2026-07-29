# Proyecto 04: NIKOTRON

**Cliente:** William Delgado  
**Integrantes:** Jorge Colamarco y Josías

## Análisis

### Requerimiento funcional 1: Consultar productos disponibles

El sistema permitirá que cualquier usuario consulte los productos tecnológicos disponibles, sus precios, características y cantidad existente, sin necesidad de iniciar sesión.

### Requerimiento funcional 2: Registrar una venta

El sistema permitirá que un vendedor autenticado registre una venta seleccionando el cliente, los productos y las cantidades correspondientes. Al registrar la venta, el inventario se actualizará automáticamente.

### Historia de usuario 1: Usuario sin autenticación

Como posible cliente, quiero consultar los productos tecnológicos disponibles, para conocer sus precios y verificar si existe inventario antes de realizar una compra.

**Criterios de aceptación:**

- La consulta podrá realizarse sin iniciar sesión.
- Se mostrará el nombre, precio y disponibilidad del producto.
- Solo se mostrarán productos activos.
- El usuario no podrá modificar la información.

### Historia de usuario 2: Usuario autenticado

Como vendedor autenticado, quiero registrar una venta, para guardar la operación y actualizar el inventario correctamente.

**Criterios de aceptación:**

- El vendedor deberá iniciar sesión.
- La venta deberá incluir un cliente y al menos un producto.
- El sistema deberá verificar que exista suficiente inventario.
- El sistema calculará el total de la venta.
- El inventario se actualizará al completar la venta.

### Reglas del negocio

1. Cada producto deberá tener un código único.
2. El precio de un producto deberá ser mayor que cero.
3. La cantidad disponible no podrá ser negativa.
4. Solo los usuarios autenticados podrán registrar ventas.
5. Toda venta deberá estar relacionada con un cliente registrado.
6. Una venta deberá incluir al menos un producto.
7. No se podrá vender una cantidad superior al inventario disponible.
8. El sistema deberá descontar del inventario los productos vendidos.
9. Los productos relacionados con ventas no deberán eliminarse; deberán marcarse como inactivos.
10. Los vendedores podrán registrar ventas y los administradores podrán gestionar productos e inventario.

## Planificación

### Repositorio de GitHub

El equipo utilizará este repositorio de GitHub como espacio central para almacenar el código fuente, la documentación y los archivos necesarios para el desarrollo de NIKOTRON.

### Estrategia de ramas

- `main`: versión estable del proyecto.
- `develop`: integración de las funcionalidades.
- `feature/productos`: desarrollo del módulo de productos.
- `feature/ventas`: desarrollo del registro de ventas.
- `feature/inventario`: desarrollo del control de inventario.

Cada integrante trabajará en su propia rama y luego realizará un Pull Request hacia `develop` para revisar e integrar los cambios.

### Roles y responsabilidades

**Jorge Colamarco:**

- Crear la estructura inicial del proyecto.
- Desarrollar la consulta de productos.
- Configurar el repositorio de GitHub.
- Apoyar en la documentación.

**Josías:**

- Diseñar la base de datos.
- Desarrollar el registro de ventas.
- Implementar las validaciones del inventario.
- Apoyar en las pruebas.

Ambos integrantes participarán en la revisión del código, la documentación y la integración del proyecto.

## Bibliografía

Asana. (2026). *Historias de usuario: 3 ejemplos para generar valor para el usuario*. Recuperado el 21 de julio de 2026 de https://asana.com/es/resources/user-stories
