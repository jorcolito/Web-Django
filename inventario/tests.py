from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from unittest.mock import patch

from .models import Cliente, Producto
from .web_api import ApiError


class VentaApiTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="vendedor", password="clave")
        self.cliente = Cliente.objects.create(nombre="Ana", email="ana@example.com")
        self.producto = Producto.objects.create(codigo="TEST-001", nombre="Producto", precio="10.00", stock=3)

    def test_catalogo_es_publico(self):
        response = self.client.get(reverse("producto-list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["codigo"], "TEST-001")

    def test_venta_descuenta_stock_y_calcula_total(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(reverse("venta-list"), {"cliente": self.cliente.id, "items": [{"producto": self.producto.id, "cantidad": 2}]}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["total"], "20.00")
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 1)

    def test_venta_rechaza_stock_insuficiente(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(reverse("venta-list"), {"cliente": self.cliente.id, "items": [{"producto": self.producto.id, "cantidad": 4}]}, format="json")
        self.assertEqual(response.status_code, 400)


class PaginasWebTests(APITestCase):
    def test_catalogo_publico_usa_la_api_anterior(self):
        datos = [{"id_producto": 1, "codigo_barras": "API-001", "nombre": "Teclado", "precio_venta": "20.00", "stock_actual": 4}]
        with patch("inventario.page_views.obtener_productos", return_value=datos):
            response = self.client.get(reverse("productos-web"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Teclado")

    def test_ventas_requiere_login(self):
        response = self.client.get(reverse("ventas-web"))
        self.assertRedirects(response, "/login/?next=/ventas/")

    def test_ventas_envia_datos_a_la_api(self):
        user = get_user_model().objects.create_user(username="vendedor", password="demo1234")
        self.client.force_login(user)
        session = self.client.session
        session["api_token"] = "token-demo"
        session.save()
        with patch("inventario.page_views.obtener_productos", return_value=[]), patch("inventario.page_views.obtener_clientes", return_value=[]), patch("inventario.page_views.obtener_ventas", return_value=[]), patch("inventario.page_views.registrar_venta") as registrar:
            response = self.client.post(reverse("ventas-web"), {"cliente_id": "1", "producto_id": "2", "cantidad": "3"})
        self.assertEqual(response.status_code, 200)
        registrar.assert_called_once_with("token-demo", 1, 2, 3)

    def test_catalogo_muestra_error_de_la_api(self):
        with patch("inventario.page_views.obtener_productos", side_effect=ApiError("API apagada")):
            response = self.client.get(reverse("productos-web"))
        self.assertContains(response, "API apagada")


class MejorasFrontendTests(APITestCase):
    def setUp(self):
        self.productos = [
            {
                "id_producto": 1,
                "codigo_barras": "TEC-001",
                "nombre": "Teclado",
                "descripcion": "Teclado USB",
                "precio_venta": "20.00",
                "stock_actual": 4,
                "stock_minimo": 2,
            },
            {
                "id_producto": 2,
                "codigo_barras": "MOU-001",
                "nombre": "Mouse",
                "descripcion": "Mouse inalámbrico",
                "precio_venta": "12.00",
                "stock_actual": 1,
                "stock_minimo": 3,
            },
        ]

    def test_inicio_muestra_resumen_del_inventario(self):
        with patch("inventario.page_views.obtener_productos", return_value=self.productos):
            response = self.client.get(reverse("inicio"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Resumen del inventario")
        self.assertContains(response, "Productos activos")
        self.assertContains(response, "Stock bajo")

    def test_catalogo_filtra_productos_por_busqueda(self):
        with patch("inventario.page_views.obtener_productos", return_value=self.productos):
            response = self.client.get(reverse("productos-web"), {"q": "teclado"})

        self.assertContains(response, "Teclado")
        self.assertNotContains(response, "Mouse")

    def test_catalogo_muestra_aviso_de_stock_bajo(self):
        with patch("inventario.page_views.obtener_productos", return_value=self.productos):
            response = self.client.get(reverse("productos-web"))

        self.assertContains(response, "Stock bajo")

    def test_formulario_de_producto_requiere_login(self):
        response = self.client.get("/productos/nuevo/")

        self.assertRedirects(response, "/login/?next=/productos/nuevo/")

    def test_formulario_de_producto_envia_datos_a_la_api(self):
        user = get_user_model().objects.create_user(username="vendedor", password="demo1234")
        self.client.force_login(user)
        session = self.client.session
        session["api_token"] = "token-demo"
        session.save()
        datos = {
            "codigo_barras": "AUD-001",
            "nombre": "Audífonos",
            "descripcion": "Audífonos para la demostración",
            "precio_venta": "25.50",
            "stock_actual": "8",
            "stock_minimo": "2",
        }

        with patch("inventario.page_views.crear_producto", create=True) as crear:
            response = self.client.post("/productos/nuevo/", datos)

        self.assertRedirects(response, "/productos/?mensaje=Producto+creado+correctamente.")
        crear.assert_called_once_with(
            "token-demo",
            {
                "codigo_barras": "AUD-001",
                "nombre": "Audífonos",
                "descripcion": "Audífonos para la demostración",
                "precio_venta": "25.50",
                "stock_actual": 8,
                "stock_minimo": 2,
            },
        )

    def test_paginas_muestran_la_marca_nikotron(self):
        with patch("inventario.page_views.obtener_productos", return_value=[]):
            response = self.client.get(reverse("inicio"))

        self.assertContains(response, "inventario/logo-nikotron.svg")
        self.assertContains(response, "inventario/styles.css")
        self.assertContains(response, "marca-logo")

    def test_login_muestra_la_misma_marca_y_navegacion(self):
        response = self.client.get(reverse("login"))

        self.assertContains(response, "inventario/logo-nikotron.svg")
        self.assertContains(response, "login-card")
        self.assertContains(response, "Productos")
