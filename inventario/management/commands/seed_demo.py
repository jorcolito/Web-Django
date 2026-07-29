from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

from inventario.models import Cliente, Producto


class Command(BaseCommand):
    help = "Crea usuario, productos y cliente de ejemplo para la demo."

    def handle(self, *args, **options):
        User = get_user_model()
        user, created = User.objects.get_or_create(username="vendedor")
        # Restablecer la clave también si el usuario ya existía.
        user.set_password("demo1234")
        # El usuario demo también puede entrar al panel /admin/.
        user.is_staff = True
        user.is_superuser = True
        user.save()
        productos = [
            ("TEC-001", "Teclado mecánico", "Teclado RGB para gaming", "45.90", 12),
            ("TEC-002", "Mouse inalámbrico", "Mouse ergonómico USB", "22.50", 20),
            ("TEC-003", "Audífonos Bluetooth", "Audio estéreo con micrófono", "39.99", 8),
        ]
        for codigo, nombre, descripcion, precio, stock in productos:
            Producto.objects.update_or_create(codigo=codigo, defaults={"nombre": nombre, "descripcion": descripcion, "precio": precio, "stock": stock, "activo": True})
        Cliente.objects.get_or_create(email="cliente.demo@nikotron.local", defaults={"nombre": "Cliente Demo", "telefono": "0999999999"})
        self.stdout.write(self.style.SUCCESS("Demo lista: usuario vendedor / contraseña demo1234"))
