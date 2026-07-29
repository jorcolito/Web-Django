from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from inventario.views import ClienteViewSet, ProductoViewSet, VentaViewSet

router = DefaultRouter()
router.register("productos", ProductoViewSet, basename="producto")
router.register("clientes", ClienteViewSet, basename="cliente")
router.register("ventas", VentaViewSet, basename="venta")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api-auth/", include("rest_framework.urls")),
]
