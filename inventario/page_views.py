from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse
from urllib.parse import urlencode

from .web_api import ApiError, crear_producto, iniciar_sesion_api, obtener_clientes, obtener_productos, obtener_ventas, registrar_venta


def _preparar_productos(productos):
    preparados = []
    for producto in productos:
        dato = dict(producto)
        stock = int(dato.get("stock_actual") or 0)
        minimo = int(dato.get("stock_minimo") or 0)
        # La API puede devolver las cantidades como texto, así que se normalizan
        # aquí para que el resumen y el aviso de stock bajo usen el mismo valor.
        dato["stock_actual"] = stock
        dato["stock_minimo"] = minimo
        dato["stock_bajo"] = minimo > 0 and stock <= minimo
        preparados.append(dato)
    return preparados


def inicio(request):
    try:
        lista_productos = _preparar_productos(obtener_productos())
        error = None
    except ApiError as exception:
        lista_productos = []
        error = str(exception)

    return render(
        request,
        "inventario/inicio.html",
        {
            "productos": lista_productos,
            "total_productos": len(lista_productos),
            "total_stock": sum(producto["stock_actual"] for producto in lista_productos),
            "stock_bajo": [producto for producto in lista_productos if producto["stock_bajo"]],
            "error": error,
        },
    )


def productos(request):
    busqueda = request.GET.get("q", "").strip()
    try:
        lista_productos = _preparar_productos(obtener_productos())
        if busqueda:
            texto = busqueda.lower()
            lista_productos = [
                producto
                for producto in lista_productos
                if texto in str(producto.get("nombre", "")).lower()
                or texto in str(producto.get("codigo_barras", "")).lower()
                or texto in str(producto.get("descripcion", "")).lower()
            ]
        error = None
    except ApiError as exception:
        lista_productos = []
        error = str(exception)
    return render(
        request,
        "inventario/productos.html",
        {
            "productos": lista_productos,
            "error": error,
            "busqueda": busqueda,
            "mensaje": request.GET.get("mensaje"),
        },
    )


def iniciar_sesion(request):
    if request.user.is_authenticated:
        return redirect("ventas-web")
    error = None
    next_url = request.GET.get("next", "/ventas/")
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        usuario = authenticate(request, username=username, password=password)
        if usuario is None:
            error = "Usuario o contraseña incorrectos."
        else:
            try:
                token = iniciar_sesion_api(username, password)
            except ApiError as exception:
                error = str(exception)
            else:
                login(request, usuario)
                request.session["api_token"] = token
                return redirect(request.POST.get("next") or next_url)
    return render(request, "inventario/login.html", {"error": error, "next": next_url})


def cerrar_sesion(request):
    logout(request)
    return redirect("productos-web")


@login_required
def producto_nuevo(request):
    token = request.session.get("api_token")
    if not token:
        logout(request)
        return redirect("login")

    datos = {
        "codigo_barras": request.POST.get("codigo_barras", "").strip(),
        "nombre": request.POST.get("nombre", "").strip(),
        "descripcion": request.POST.get("descripcion", "").strip(),
        "precio_venta": request.POST.get("precio_venta", "").strip(),
        "stock_actual": request.POST.get("stock_actual", "0").strip(),
        "stock_minimo": request.POST.get("stock_minimo", "0").strip(),
    }
    error = None

    if request.method == "POST":
        try:
            payload = {
                **datos,
                "stock_actual": int(datos["stock_actual"]),
                "stock_minimo": int(datos["stock_minimo"]),
            }
            crear_producto(token, payload)
            query = urlencode({"mensaje": "Producto creado correctamente."})
            return redirect(f"{reverse('productos-web')}?{query}")
        except (ValueError, ApiError) as exception:
            error = str(exception) or "Revisa los datos del producto."

    return render(request, "inventario/producto_nuevo.html", {"datos": datos, "error": error})


@login_required
def ventas(request):
    token = request.session.get("api_token")
    if not token:
        logout(request)
        return redirect("login")

    error = None
    mensaje = None
    if request.method == "POST":
        try:
            cliente_id = int(request.POST.get("cliente_id", "0"))
            producto_id = int(request.POST.get("producto_id", "0"))
            cantidad = int(request.POST.get("cantidad", "0"))
            registrar_venta(token, cliente_id, producto_id, cantidad)
            mensaje = "Venta registrada correctamente."
        except (ValueError, ApiError) as exception:
            error = str(exception) or "Revisa los datos de la venta."

    try:
        contexto = {
            "productos": obtener_productos(),
            "clientes": obtener_clientes(token),
            "ventas": obtener_ventas(token),
            "error": error,
            "mensaje": mensaje,
        }
    except ApiError as exception:
        contexto = {"productos": [], "clientes": [], "ventas": [], "error": str(exception), "mensaje": mensaje}
    return render(request, "inventario/ventas.html", contexto)
