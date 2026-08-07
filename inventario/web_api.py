import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings


class ApiError(Exception):
    pass


def _request(method, path, payload=None, token=None):
    url = f"{settings.API_BASE_URL.rstrip('/')}/{path.lstrip('/')}"
    headers = {"Accept": "application/json"}
    if payload is not None:
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(url, data=body, headers=headers, method=method)

    try:
        with urlopen(request, timeout=settings.API_TIMEOUT) as response:
            data = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        try:
            detail = json.loads(error.read().decode("utf-8")).get("detail", "Error en la API.")
        except (json.JSONDecodeError, UnicodeDecodeError):
            detail = "Error en la API."
        raise ApiError(str(detail)) from error
    except (URLError, TimeoutError, json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ApiError("No se pudo conectar con la API.") from error

    return data


def iniciar_sesion_api(username, password):
    response = _request("POST", "/auth/login", {"username": username, "password": password})
    return response["access_token"]


def obtener_productos():
    return _request("GET", "/productos").get("productos", [])


def crear_producto(token, producto):
    return _request("POST", "/productos", producto, token=token)


def obtener_clientes(token):
    return _request("GET", "/clientes", token=token).get("clientes", [])


def obtener_ventas(token):
    return _request("GET", "/ventas", token=token).get("ventas", [])


def registrar_venta(token, cliente_id, producto_id, cantidad):
    return _request(
        "POST",
        "/ventas",
        {
            "cliente_id": cliente_id,
            "items": [{"producto_id": producto_id, "cantidad": cantidad}],
        },
        token=token,
    )
