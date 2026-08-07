from rest_framework import filters, mixins, permissions, viewsets

from .models import Cliente, Producto, Venta
from .serializers import ClienteSerializer, ProductoSerializer, VentaSerializer


class ProductoViewSet(viewsets.ReadOnlyModelViewSet):
    """Catálogo público: solo productos activos y disponibles para consulta."""

    serializer_class = ProductoSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ["codigo", "nombre", "descripcion"]

    def get_queryset(self):
        return Producto.objects.filter(activo=True)


class ClienteViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    permission_classes = [permissions.IsAuthenticated]


class VentaViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    queryset = Venta.objects.select_related("cliente", "vendedor").prefetch_related("detalles__producto")
    serializer_class = VentaSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_staff:
            queryset = queryset.filter(vendedor=self.request.user)
        return queryset
