from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Cliente, Producto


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
