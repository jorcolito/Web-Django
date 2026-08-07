from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from inventario import page_views
from inventario.views import ClienteViewSet, ProductoViewSet, VentaViewSet

router = DefaultRouter()
router.register("productos", ProductoViewSet, basename="producto")
router.register("clientes", ClienteViewSet, basename="cliente")
router.register("ventas", VentaViewSet, basename="venta")

urlpatterns = [
    path("", page_views.inicio, name="inicio"),
    path("productos/", page_views.productos, name="productos-web"),
    path("productos/nuevo/", page_views.producto_nuevo, name="producto-nuevo"),
    path("ventas/", page_views.ventas, name="ventas-web"),
    path("login/", page_views.iniciar_sesion, name="login"),
    path("logout/", page_views.cerrar_sesion, name="logout"),
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api-auth/", include("rest_framework.urls")),
]
