from decimal import Decimal

from django.db import transaction
from rest_framework import serializers

from .models import Cliente, DetalleVenta, Producto, Venta


class ProductoSerializer(serializers.ModelSerializer):
    disponible = serializers.BooleanField(source="activo", read_only=True)

    class Meta:
        model = Producto
        fields = ["id", "codigo", "nombre", "descripcion", "precio", "stock", "disponible"]


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ["id", "nombre", "email", "telefono"]


class DetalleVentaInputSerializer(serializers.Serializer):
    producto = serializers.PrimaryKeyRelatedField(queryset=Producto.objects.filter(activo=True))
    cantidad = serializers.IntegerField(min_value=1)


class DetalleVentaSerializer(serializers.ModelSerializer):
    producto = ProductoSerializer(read_only=True)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = DetalleVenta
        fields = ["producto", "cantidad", "precio_unitario", "subtotal"]


class VentaSerializer(serializers.ModelSerializer):
    detalles = DetalleVentaSerializer(many=True, read_only=True)
    items = DetalleVentaInputSerializer(many=True, write_only=True)
    vendedor = serializers.CharField(source="vendedor.username", read_only=True)

    class Meta:
        model = Venta
        fields = ["id", "cliente", "vendedor", "total", "creada_en", "items", "detalles"]
        read_only_fields = ["total", "creada_en"]

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("La venta debe incluir al menos un producto.")
        ids = [item["producto"].id for item in items]
        if len(ids) != len(set(ids)):
            raise serializers.ValidationError("No repitas un producto; suma sus cantidades en un solo item.")
        for item in items:
            if item["cantidad"] > item["producto"].stock:
                raise serializers.ValidationError(
                    f"No hay suficiente stock de {item['producto'].nombre}. Disponible: {item['producto'].stock}."
                )
        return items

    @transaction.atomic
    def create(self, validated_data):
        items = validated_data.pop("items")
        venta = Venta.objects.create(vendedor=self.context["request"].user, **validated_data)
        total = Decimal("0.00")
        for item in items:
            producto = Producto.objects.select_for_update().get(pk=item["producto"].pk)
            cantidad = item["cantidad"]
            if not producto.activo or cantidad > producto.stock:
                raise serializers.ValidationError(f"El stock de {producto.nombre} cambió. Intenta nuevamente.")
            DetalleVenta.objects.create(venta=venta, producto=producto, cantidad=cantidad, precio_unitario=producto.precio)
            producto.stock -= cantidad
            producto.save(update_fields=["stock"])
            total += producto.precio * cantidad
        venta.total = total
        venta.save(update_fields=["total"])
        return venta
