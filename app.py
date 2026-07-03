from html import escape
from urllib.parse import quote
from copy import deepcopy
import json
import os

import streamlit as st
import streamlit.components.v1 as components

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
except Exception:
    psycopg2 = None
    RealDictCursor = None


# ============================================================
# CONFIGURACIÓN RÁPIDA
# Todo se cambia desde aquí.
# Incluye catálogo, carrito, página de producto y panel admin escondido con PostgreSQL.
# ============================================================

EMPRESA = {
    "nombre": "Ejemplos",
    "logo_texto": "E",
    "logo_imagen": "",  # URL opcional. Si está vacío usa logo_texto.
    "slogan": "Catálogo demo profesional listo para adaptar a cualquier negocio.",
    "descripcion": (
        "Página de muestra para presentar productos, recibir cotizaciones y enviar consultas "
        "por WhatsApp. Todo el contenido se cambia directamente en el archivo app.py."
    ),
    "telefono_visible": "+56 9 1234 5678",
    "whatsapp_numero": "56912345678",
    "correo": "contacto@ejemplo.cl",
    "direccion": "Santiago, Chile",
    "envios": "Despachos y entregas coordinadas según disponibilidad.",
}

USAR_DEGRADADO = True

# ============================================================
# COLORES EDITABLES
# Cambia aquí el estilo completo de Streamlit, tarjetas, botones y formularios.
# ============================================================

COLORES = {
    "fondo_solido": "#050816",
    "fondo_degradado": "linear-gradient(135deg, #050816 0%, #0B1120 48%, #111827 100%)",

    "texto": "#F8FAFC",
    "texto_suave": "#CBD5E1",
    "texto_muted": "#94A3B8",
    "texto_invertido": "#FFFFFF",

    "principal": "#7C3AED",
    "principal_hover": "#6D28D9",
    "secundario": "#22D3EE",
    "azul": "#2563EB",
    "whatsapp": "#22C55E",
    "danger": "#EF4444",

    "nav_fondo": "rgba(8, 13, 30, 0.88)",
    "nav_borde": "rgba(148, 163, 184, 0.16)",

    "logo_fondo": "linear-gradient(135deg, #7C3AED, #22D3EE)",
    "logo_borde": "rgba(255,255,255,0.18)",

    "tarjeta": "rgba(15, 23, 42, 0.88)",
    "tarjeta_2": "#111C31",
    "tarjeta_3": "#17233A",
    "borde": "#24324A",
    "borde_suave": "rgba(148, 163, 184, 0.16)",
    "sombra": "rgba(2, 8, 23, 0.45)",

    "hero_degradado": "linear-gradient(135deg, #0F172A 0%, #1D4ED8 48%, #7C3AED 100%)",
    "hero_texto": "#FFFFFF",
    "hero_texto_suave": "#D6E4FF",

    "chip_fondo": "rgba(124, 58, 237, 0.12)",
    "chip_borde": "rgba(124, 58, 237, 0.30)",
    "chip_texto": "#EDE9FE",

    "success_fondo": "rgba(34, 197, 94, 0.12)",
    "success_borde": "rgba(34, 197, 94, 0.35)",
    "success_texto": "#BBF7D0",

    "carrito_fondo": "#111C31",
    "carrito_borde": "rgba(34, 211, 238, 0.28)",
}

COLORES_FORMULARIO = {
    "label": "#E2E8F0",
    "fondo": "#0F172A",
    "texto": "#F8FAFC",
    "placeholder": "#64748B",

    "borde": "#334155",
    "borde_focus": "#7C3AED",
    "fondo_focus": "#111827",

    "dropdown_fondo": "#0F172A",
    "dropdown_texto": "#F8FAFC",
    "dropdown_hover": "#1E293B",
    "dropdown_seleccionado": "#312E81",

    "stepper_fondo": "#111827",
    "stepper_texto": "#F8FAFC",
    "stepper_borde": "#334155",
    "stepper_hover": "#1E293B",
}

# Colores internos de Streamlit.
# Si ves algo blanco, gris, rojo o con borde feo, normalmente se controla desde aquí.
COLORES_STREAMLIT = {
    # Contenedores internos
    "contenedor_fondo": "rgba(15, 23, 42, 0.88)",
    "contenedor_fondo_2": "#111C31",
    "contenedor_fondo_3": "#17233A",
    "contenedor_borde": "rgba(148, 163, 184, 0.18)",

    # Textos internos
    "caption": "#94A3B8",
    "help": "#94A3B8",
    "link": "#22D3EE",

    # Divider / separadores
    "divider": "rgba(148, 163, 184, 0.18)",

    # Alertas Streamlit
    "alerta_fondo": "rgba(15, 23, 42, 0.92)",
    "alerta_borde": "rgba(148, 163, 184, 0.22)",
    "alerta_texto": "#E2E8F0",
    "success_fondo": "rgba(34, 197, 94, 0.12)",
    "success_borde": "rgba(34, 197, 94, 0.35)",
    "success_texto": "#BBF7D0",
    "warning_fondo": "rgba(245, 158, 11, 0.12)",
    "warning_borde": "rgba(245, 158, 11, 0.35)",
    "warning_texto": "#FDE68A",
    "error_fondo": "rgba(239, 68, 68, 0.12)",
    "error_borde": "rgba(239, 68, 68, 0.35)",
    "error_texto": "#FCA5A5",
    "info_fondo": "rgba(34, 211, 238, 0.10)",
    "info_borde": "rgba(34, 211, 238, 0.32)",
    "info_texto": "#BAE6FD",

    # Tabs, expander, popover, tooltips
    "tab_fondo": "rgba(124, 58, 237, 0.12)",
    "tab_fondo_activo": "linear-gradient(135deg, #7C3AED, #22D3EE)",
    "tab_texto": "#EDE9FE",
    "tooltip_fondo": "#0B1220",
    "tooltip_texto": "#F8FAFC",

    # Sliders, checks, radios
    "control_fondo": "#0F172A",
    "control_borde": "#334155",
    "control_activo": "#7C3AED",
    "control_activo_2": "#22D3EE",

    # Elementos de archivos / uploader
    "uploader_fondo": "rgba(15, 23, 42, 0.72)",
    "uploader_borde": "rgba(148, 163, 184, 0.22)",
}

ESTILO = {
    "radio": 24,
    "radio_grande": 34,
    "radio_boton": 999,
    "ancho_maximo": 1240,
    "altura_imagen": 230,
}

PRODUCTOS = [
    {
        "id": "producto_ejemplo_1",
        "nombre": "Producto Ejemplo 1",
        "categoria": "Categoría demo",
        "precio": 64990,
        "descripcion": "Producto de muestra para presentar características, materiales y opciones disponibles.",
        "medidas": "50 x 50 x 70 cm",
        "material": "Material demostrativo",
        "destacado": True,
        "imagen": "",
        "colores": [
            {"nombre": "Blanco", "hex": "#FFFFFF"},
            {"nombre": "Negro", "hex": "#111827"},
        ],
    },
    {
        "id": "producto_ejemplo_2",
        "nombre": "Producto Ejemplo 2",
        "categoria": "Línea profesional",
        "precio": 85990,
        "descripcion": "Artículo demo ideal para mostrar una segunda opción dentro del catálogo.",
        "medidas": "60 x 45 x 90 cm",
        "material": "Acero / madera / material a definir",
        "destacado": True,
        "imagen": "",
        "colores": [
            {"nombre": "Azul", "hex": "#3B82F6"},
            {"nombre": "Gris", "hex": "#94A3B8"},
        ],
    },
    {
        "id": "producto_ejemplo_3",
        "nombre": "Producto Ejemplo 3",
        "categoria": "Accesorios",
        "precio": 39990,
        "descripcion": "Producto complementario para ampliar la muestra del catálogo.",
        "medidas": "A definir",
        "material": "Material demostrativo",
        "destacado": True,
        "imagen": "",
        "colores": [
            {"nombre": "Verde", "hex": "#10B981"},
            {"nombre": "Morado", "hex": "#8B5CF6"},
        ],
    },
    {
        "id": "producto_ejemplo_4",
        "nombre": "Producto Premium",
        "categoria": "Línea profesional",
        "precio": 119990,
        "descripcion": "Producto demo premium para mostrar una opción de mayor valor dentro del catálogo.",
        "medidas": "80 x 50 x 90 cm",
        "material": "Material premium / terminación a definir",
        "destacado": False,
        "imagen": "",
        "colores": [
            {"nombre": "Grafito", "hex": "#334155"},
            {"nombre": "Azul premium", "hex": "#2563EB"},
        ],
    },
    {
        "id": "producto_ejemplo_5",
        "nombre": "Kit Complementario",
        "categoria": "Accesorios",
        "precio": 29990,
        "descripcion": "Accesorio demo para ampliar el pedido y aumentar el valor de la cotización.",
        "medidas": "Pack variable",
        "material": "Material demostrativo",
        "destacado": False,
        "imagen": "",
        "colores": [
            {"nombre": "Negro", "hex": "#020617"},
            {"nombre": "Blanco", "hex": "#F8FAFC"},
        ],
    },
    {
        "id": "producto_ejemplo_6",
        "nombre": "Producto Especial",
        "categoria": "Categoría demo",
        "precio": 74990,
        "descripcion": "Producto demo pensado para mostrar variedad dentro de una misma categoría.",
        "medidas": "A definir",
        "material": "Material demostrativo",
        "destacado": False,
        "imagen": "",
        "colores": [
            {"nombre": "Cian", "hex": "#22D3EE"},
            {"nombre": "Violeta", "hex": "#7C3AED"},
        ],
    },
]

PAGINAS = ["Inicio", "Productos", "Detalle", "Contacto"]

# Copia demo para usar como respaldo si la base de datos aún no tiene productos.
PRODUCTOS_DEMO = deepcopy(PRODUCTOS)

# Panel escondido:
# Entra agregando ?admin=panel al final del link de la página.
# Ejemplo: https://tuweb.up.railway.app/?admin=panel
# En Railway puedes cambiar la clave desde Variables:
# ADMIN_PASSWORD=tu_clave_segura
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

# Usamos una tabla propia para evitar errores si creaste manualmente una tabla productos_web
# con columnas de otro tipo. Puedes cambiarla en Railway con PRODUCTOS_TABLE.
DB_TABLE_NAME = os.getenv("PRODUCTOS_TABLE", "productos_web")


# ============================================================
# CONFIGURACIÓN STREAMLIT
# ============================================================

st.set_page_config(page_title=EMPRESA["nombre"], page_icon="🛒", layout="wide")

try:
    st.set_option("client.toolbarMode", "minimal")
except Exception:
    pass


# ============================================================
# ESTADO Y FUNCIONES
# ============================================================

def iniciar_estado():
    st.session_state.setdefault("pagina", "Inicio")
    st.session_state.setdefault("carrito", [])
    st.session_state.setdefault("ultimo_agregado", None)
    st.session_state.setdefault("categoria_activa", "Todas")
    st.session_state.setdefault("producto_activo", PRODUCTOS[0]["id"] if PRODUCTOS else None)
    st.session_state.setdefault("_scroll_objetivo", None)
    st.session_state.setdefault("producto_activo", PRODUCTOS[0]["id"] if PRODUCTOS else None)
    st.session_state.setdefault("_scroll_objetivo", None)


def precio(valor):
    return f"${int(valor):,.0f}".replace(",", ".")


def normalizar_texto(texto):
    return str(texto).lower().strip()


def key_segura(texto):
    return "".join(caracter if caracter.isalnum() else "_" for caracter in str(texto))

def limpiar_query_producto():
    """Limpia el producto de la URL cuando se navega a otra sección."""
    try:
        if "producto" in st.query_params:
            del st.query_params["producto"]
    except Exception:
        try:
            st.experimental_set_query_params()
        except Exception:
            pass


def poner_producto_en_url(producto_id):
    """Deja el producto en la URL para que la imagen pueda abrir su propio detalle."""
    try:
        st.query_params["producto"] = producto_id
    except Exception:
        try:
            st.experimental_set_query_params(producto=producto_id)
        except Exception:
            pass


def leer_producto_desde_url():
    """Lee ?producto=ID y abre el detalle cuando el usuario entra desde una imagen/link."""
    producto_id = None

    try:
        producto_id = st.query_params.get("producto")
    except Exception:
        try:
            params = st.experimental_get_query_params()
            producto_id = params.get("producto", [None])[0]
        except Exception:
            producto_id = None

    if isinstance(producto_id, list):
        producto_id = producto_id[0] if producto_id else None

    if producto_id and obtener_producto(producto_id):
        st.session_state.producto_activo = producto_id
        st.session_state.pagina = "Detalle"


def forzar_scroll_arriba(objetivo):
    """Sube arriba solo cuando cambia la página o cambia el producto activo."""
    if st.session_state.get("_scroll_objetivo") == objetivo:
        return

    st.session_state["_scroll_objetivo"] = objetivo

    components.html(
        """
        <script>
        const doc = window.parent.document;
        const html = doc.documentElement;
        const body = doc.body;

        function subirArriba() {
            try {
                window.parent.scrollTo({ top: 0, left: 0, behavior: "smooth" });
                html.scrollTop = 0;
                body.scrollTop = 0;

                const main = doc.querySelector('[data-testid="stAppViewContainer"]');
                if (main) { main.scrollTop = 0; }

                const block = doc.querySelector('.main');
                if (block) { block.scrollTop = 0; }
            } catch (e) {}
        }

        subirArriba();
        setTimeout(subirArriba, 80);
        setTimeout(subirArriba, 220);
        </script>
        """,
        height=0,
        width=0,
    )



def leer_cantidad_manual(valor, cantidad_actual=1):
    try:
        numero = int(str(valor).strip())
        return max(1, min(99, numero))
    except Exception:
        return max(1, min(99, int(cantidad_actual)))


def ir_a_pagina(pagina):
    if pagina in PAGINAS:
        if pagina != "Detalle":
            limpiar_query_producto()
        st.session_state.pagina = pagina


def seleccionar_categoria(categoria):
    st.session_state.categoria_activa = categoria
    st.session_state.categoria_lista = categoria


def seleccionar_categoria_desde_lista():
    st.session_state.categoria_activa = st.session_state.get("categoria_lista", "Todas")


def obtener_producto(producto_id):
    for producto in PRODUCTOS:
        if producto.get("id") == producto_id:
            return producto
    return PRODUCTOS[0] if PRODUCTOS else None


def seleccionar_producto(producto_id):
    st.session_state.producto_activo = producto_id
    st.session_state.pagina = "Detalle"
    poner_producto_en_url(producto_id)


def volver_a_productos():
    limpiar_query_producto()
    st.session_state.pagina = "Productos"


def imagenes_producto(producto):
    imagenes = []

    for imagen in producto.get("imagenes", []):
        if str(imagen).strip():
            imagenes.append(str(imagen).strip())

    imagen_principal = producto.get("imagen", "").strip()

    if imagen_principal and imagen_principal not in imagenes:
        imagenes.insert(0, imagen_principal)

    return imagenes


def productos_sugeridos(producto, maximo=3):
    misma_categoria = [
        item for item in PRODUCTOS
        if item.get("id") != producto.get("id") and item.get("categoria") == producto.get("categoria")
    ]

    otros = [
        item for item in PRODUCTOS
        if item.get("id") != producto.get("id") and item not in misma_categoria
    ]

    return (misma_categoria + otros)[:maximo]


def cantidad_carrito():
    return sum(int(item["cantidad"]) for item in st.session_state.carrito)


def total_carrito():
    return sum(int(item["precio"]) * int(item["cantidad"]) for item in st.session_state.carrito)


def vaciar_carrito():
    st.session_state.carrito = []
    st.session_state.ultimo_agregado = None


def buscar_item_carrito(item_id):
    for item in st.session_state.carrito:
        if item.get("item_id") == item_id:
            return item
    return None


def cambiar_cantidad_producto(qty_key, input_key, delta):
    actual = int(st.session_state.get(qty_key, 1))
    nuevo = max(1, min(99, actual + int(delta)))
    st.session_state[qty_key] = nuevo
    st.session_state[input_key] = str(nuevo)


def actualizar_cantidad_producto_manual(input_key, qty_key):
    actual = int(st.session_state.get(qty_key, 1))
    nueva = leer_cantidad_manual(st.session_state.get(input_key, actual), actual)
    st.session_state[qty_key] = nueva
    st.session_state[input_key] = str(nueva)


def cambiar_cantidad_item(item_id, delta):
    item = buscar_item_carrito(item_id)
    if not item:
        return

    stock_maximo = max(1, int(item.get("stock", 99)))
    item["cantidad"] = max(0, min(stock_maximo, int(item["cantidad"]) + int(delta)))

    if item["cantidad"] <= 0:
        st.session_state.carrito.remove(item)


def eliminar_item_carrito(item_id):
    item = buscar_item_carrito(item_id)
    if item:
        st.session_state.carrito.remove(item)


def actualizar_cantidad_item_manual(item_id, input_key):
    item = buscar_item_carrito(item_id)
    if not item:
        return

    actual = int(item.get("cantidad", 1))
    stock_maximo = max(1, int(item.get("stock", 99)))
    item["cantidad"] = min(stock_maximo, leer_cantidad_manual(st.session_state.get(input_key, actual), actual))
    st.session_state[input_key] = str(item["cantidad"])


def agregar_carrito(producto, color, cantidad):
    item_id = f"{producto['id']}_{color['nombre']}"
    stock_maximo = stock_producto(producto)

    if stock_maximo <= 0:
        st.session_state.ultimo_agregado = None
        return

    cantidad = max(1, min(stock_maximo, int(cantidad)))

    for item in st.session_state.carrito:
        if item["item_id"] == item_id:
            item["stock"] = stock_maximo
            item["cantidad"] = min(stock_maximo, int(item["cantidad"]) + cantidad)
            st.session_state.ultimo_agregado = item_id
            return

    st.session_state.carrito.append(
        {
            "item_id": item_id,
            "producto_id": producto["id"],
            "nombre": producto["nombre"],
            "color": color["nombre"],
            "precio": int(producto["precio"]),
            "cantidad": cantidad,
            "stock": stock_maximo,
        }
    )

    st.session_state.ultimo_agregado = item_id


def categorias_disponibles():
    return sorted({producto["categoria"] for producto in PRODUCTOS})


def filtrar_productos(busqueda="", categoria="Todas"):
    lista = PRODUCTOS

    if categoria != "Todas":
        lista = [producto for producto in lista if producto["categoria"] == categoria]

    if busqueda.strip():
        texto = normalizar_texto(busqueda)
        lista = [
            producto for producto in lista
            if texto in normalizar_texto(
                f"{producto['nombre']} {producto['categoria']} {producto['descripcion']} {producto['material']}"
            )
        ]

    return lista


def link_whatsapp(mensaje_personalizado=None):
    if mensaje_personalizado:
        mensaje = mensaje_personalizado
    elif not st.session_state.carrito:
        mensaje = f"Hola, quiero información sobre {EMPRESA['nombre']}."
    else:
        lineas = [f"Hola, quiero cotizar productos de {EMPRESA['nombre']}:", ""]

        for item in st.session_state.carrito:
            subtotal = int(item["precio"]) * int(item["cantidad"])
            lineas.append(
                f"- {item['nombre']} | Color: {item['color']} | Cantidad: {item['cantidad']} | Subtotal: {precio(subtotal)}"
            )

        lineas.append("")
        lineas.append(f"Total aproximado: {precio(total_carrito())}")
        mensaje = "\n".join(lineas)

    return f"https://wa.me/{EMPRESA['whatsapp_numero']}?text={quote(mensaje)}"


def boton_whatsapp(texto, mensaje=None):
    st.markdown(
        f'<a class="whatsapp-link" href="{link_whatsapp(mensaje)}" target="_blank">{escape(texto)}</a>',
        unsafe_allow_html=True,
    )


def boton_correo(texto):
    asunto = quote("Consulta desde página de muestra")
    cuerpo = quote("Hola, quiero información sobre sus productos.")
    url = f"mailto:{EMPRESA['correo']}?subject={asunto}&body={cuerpo}"
    st.markdown(
        f'<a class="email-link" href="{url}">{escape(texto)}</a>',
        unsafe_allow_html=True,
    )



# ============================================================
# BASE DE DATOS POSTGRESQL + ADMIN ESCONDIDO
# ============================================================

def rerun_app():
    try:
        st.rerun()
    except Exception:
        st.experimental_rerun()


def get_query_param(nombre):
    try:
        valor = st.query_params.get(nombre)
    except Exception:
        try:
            valor = st.experimental_get_query_params().get(nombre, [None])
        except Exception:
            valor = None

    if isinstance(valor, list):
        return valor[0] if valor else None

    return valor


def es_admin_desde_url():
    valor = get_query_param("admin")
    return str(valor).lower().strip() in {"1", "true", "si", "panel", "productos", "admin"}


def base_datos_configurada():
    return bool(os.getenv("DATABASE_URL")) and psycopg2 is not None


def tabla_productos_db():
    nombre = str(DB_TABLE_NAME or "productos_web").strip()

    # Seguridad: solo letras, números y guion bajo para usarlo como nombre de tabla.
    nombre_seguro = "".join(caracter for caracter in nombre if caracter.isalnum() or caracter == "_")

    return nombre_seguro or "productos_web"


def conectar_db():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL no está configurada.")

    if psycopg2 is None:
        raise RuntimeError("Falta instalar psycopg2-binary en requirements.txt.")

    return psycopg2.connect(database_url, cursor_factory=RealDictCursor)


def crear_tablas_db():
    tabla = tabla_productos_db()

    with conectar_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                CREATE TABLE IF NOT EXISTS {tabla} (
                    id TEXT PRIMARY KEY,
                    nombre TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    precio INTEGER NOT NULL,
                    descripcion TEXT,
                    medidas TEXT,
                    material TEXT,
                    imagen TEXT,
                    stock INTEGER NOT NULL DEFAULT 0,
                    destacado BOOLEAN DEFAULT false,
                    activo BOOLEAN DEFAULT true,
                    colores_json TEXT DEFAULT '[]',
                    imagenes_json TEXT DEFAULT '[]',
                    creado_en TIMESTAMP DEFAULT NOW(),
                    actualizado_en TIMESTAMP DEFAULT NOW()
                );
                """
            )

            # Columnas extra por si la tabla ya existía de una versión anterior.
            cur.execute(f"ALTER TABLE {tabla} ADD COLUMN IF NOT EXISTS colores_json TEXT DEFAULT '[]';")
            cur.execute(f"ALTER TABLE {tabla} ADD COLUMN IF NOT EXISTS imagenes_json TEXT DEFAULT '[]';")
            cur.execute(f"ALTER TABLE {tabla} ADD COLUMN IF NOT EXISTS actualizado_en TIMESTAMP DEFAULT NOW();")
            conn.commit()


def parsear_colores_texto(texto):
    colores = []

    for linea in str(texto or "").splitlines():
        linea = linea.strip()
        if not linea:
            continue

        if "|" in linea:
            nombre, hex_color = linea.split("|", 1)
        elif "," in linea:
            nombre, hex_color = linea.split(",", 1)
        else:
            nombre, hex_color = linea, COLORES["principal"]

        nombre = nombre.strip() or "Único"
        hex_color = hex_color.strip() or COLORES["principal"]

        colores.append({"nombre": nombre, "hex": hex_color})

    if not colores:
        colores = [{"nombre": "Único", "hex": COLORES["principal"]}]

    return colores


def colores_a_texto(colores):
    lineas = []

    for color in colores or []:
        if isinstance(color, dict):
            lineas.append(f"{color.get('nombre', 'Único')}|{color.get('hex', COLORES['principal'])}")

    return "\n".join(lineas)


def parsear_imagenes_texto(texto):
    return [linea.strip() for linea in str(texto or "").splitlines() if linea.strip()]


def imagenes_a_texto(imagenes):
    return "\n".join([str(imagen).strip() for imagen in imagenes or [] if str(imagen).strip()])


def producto_desde_fila_db(fila):
    colores = [{"nombre": "Único", "hex": COLORES["principal"]}]
    imagenes = []

    try:
        colores_db = json.loads(fila.get("colores_json") or "[]")
        if isinstance(colores_db, list) and colores_db:
            colores = colores_db
    except Exception:
        pass

    try:
        imagenes_db = json.loads(fila.get("imagenes_json") or "[]")
        if isinstance(imagenes_db, list):
            imagenes = [str(imagen) for imagen in imagenes_db if str(imagen).strip()]
    except Exception:
        pass

    return {
        "id": fila.get("id", ""),
        "nombre": fila.get("nombre", ""),
        "categoria": fila.get("categoria", "Sin categoría"),
        "precio": int(fila.get("precio") or 0),
        "descripcion": fila.get("descripcion") or "",
        "medidas": fila.get("medidas") or "A definir",
        "material": fila.get("material") or "A definir",
        "imagen": fila.get("imagen") or "",
        "imagenes": imagenes,
        "stock": int(fila.get("stock") or 0),
        "destacado": bool(fila.get("destacado")),
        "activo": bool(fila.get("activo")),
        "colores": colores,
    }


def leer_productos_db(incluir_inactivos=False):
    crear_tablas_db()
    tabla = tabla_productos_db()

    where = "" if incluir_inactivos else "WHERE activo = true"

    with conectar_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT
                    id, nombre, categoria, precio, descripcion, medidas, material,
                    imagen, stock, destacado, activo, colores_json, imagenes_json,
                    creado_en, actualizado_en
                FROM {tabla}
                {where}
                ORDER BY destacado DESC, creado_en DESC, nombre ASC;
                """
            )
            filas = cur.fetchall()

    return [producto_desde_fila_db(fila) for fila in filas]


def cargar_productos_app():
    """Carga productos desde PostgreSQL. Si no hay DB o está vacía, usa productos demo."""
    if not base_datos_configurada():
        st.session_state["_db_estado"] = "sin_db"
        return deepcopy(PRODUCTOS_DEMO)

    try:
        productos_db = leer_productos_db(incluir_inactivos=False)

        if productos_db:
            st.session_state["_db_estado"] = "ok"
            return productos_db

        st.session_state["_db_estado"] = "db_vacia"
        return deepcopy(PRODUCTOS_DEMO)

    except Exception as error:
        st.session_state["_db_estado"] = "error"
        st.session_state["_db_error"] = str(error)
        return deepcopy(PRODUCTOS_DEMO)


def guardar_producto_db(producto):
    crear_tablas_db()
    tabla = tabla_productos_db()

    colores_json = json.dumps(producto.get("colores", []), ensure_ascii=False)
    imagenes_json = json.dumps(producto.get("imagenes", []), ensure_ascii=False)

    with conectar_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                INSERT INTO {tabla} (
                    id, nombre, categoria, precio, descripcion, medidas, material,
                    imagen, stock, destacado, activo, colores_json, imagenes_json, actualizado_en
                )
                VALUES (
                    %(id)s, %(nombre)s, %(categoria)s, %(precio)s, %(descripcion)s,
                    %(medidas)s, %(material)s, %(imagen)s, %(stock)s, %(destacado)s,
                    %(activo)s, %(colores_json)s, %(imagenes_json)s, NOW()
                )
                ON CONFLICT (id) DO UPDATE SET
                    nombre = EXCLUDED.nombre,
                    categoria = EXCLUDED.categoria,
                    precio = EXCLUDED.precio,
                    descripcion = EXCLUDED.descripcion,
                    medidas = EXCLUDED.medidas,
                    material = EXCLUDED.material,
                    imagen = EXCLUDED.imagen,
                    stock = EXCLUDED.stock,
                    destacado = EXCLUDED.destacado,
                    activo = EXCLUDED.activo,
                    colores_json = EXCLUDED.colores_json,
                    imagenes_json = EXCLUDED.imagenes_json,
                    actualizado_en = NOW();
                """,
                {
                    **producto,
                    "colores_json": colores_json,
                    "imagenes_json": imagenes_json,
                },
            )
            conn.commit()


def eliminar_producto_db(producto_id):
    crear_tablas_db()
    tabla = tabla_productos_db()

    with conectar_db() as conn:
        with conn.cursor() as cur:
            cur.execute(f"DELETE FROM {tabla} WHERE id = %s;", (producto_id,))
            conn.commit()


def actualizar_activo_producto_db(producto_id, activo):
    crear_tablas_db()
    tabla = tabla_productos_db()

    with conectar_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE {tabla} SET activo = %s, actualizado_en = NOW() WHERE id = %s;",
                (bool(activo), producto_id),
            )
            conn.commit()


def actualizar_destacado_producto_db(producto_id, destacado):
    crear_tablas_db()
    tabla = tabla_productos_db()

    with conectar_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE {tabla} SET destacado = %s, actualizado_en = NOW() WHERE id = %s;",
                (bool(destacado), producto_id),
            )
            conn.commit()


def actualizar_stock_producto_db(producto_id, stock):
    crear_tablas_db()
    tabla = tabla_productos_db()

    with conectar_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE {tabla} SET stock = %s, actualizado_en = NOW() WHERE id = %s;",
                (max(0, int(stock)), producto_id),
            )
            conn.commit()


def cargar_productos_demo_db():
    errores = []

    for producto in PRODUCTOS_DEMO:
        try:
            copia = deepcopy(producto)
            copia.setdefault("stock", 10)
            copia.setdefault("activo", True)
            copia.setdefault("imagenes", [])
            guardar_producto_db(copia)
        except Exception as error:
            errores.append(f"{producto.get('nombre', producto.get('id', 'producto'))}: {error}")

    if errores:
        raise RuntimeError(" | ".join(errores[:3]))


def stock_producto(producto):
    if "stock" not in producto or producto.get("stock") is None:
        return 99

    try:
        return max(0, int(producto.get("stock", 0)))
    except Exception:
        return 0


def stock_badge_html(producto):
    if "stock" not in producto:
        return '<div class="stock-pill stock-ok">Disponible</div>'

    stock = stock_producto(producto)

    if stock <= 0:
        return '<div class="stock-pill stock-out">Sin stock</div>'

    if stock <= 3:
        return f'<div class="stock-pill stock-warn">Últimas {stock} unidades</div>'

    return f'<div class="stock-pill stock-ok">Stock disponible: {stock}</div>'


def slug_admin(texto):
    texto = normalizar_texto(texto)
    texto = texto.replace("á", "a").replace("é", "e").replace("í", "i")
    texto = texto.replace("ó", "o").replace("ú", "u").replace("ñ", "n")
    slug = key_segura(texto).strip("_")
    return slug or "producto_nuevo"


def admin_autenticado():
    st.session_state.setdefault("admin_autenticado", False)

    if st.session_state.admin_autenticado:
        return True

    st.markdown('<div class="section-title">Panel privado</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Ingresa la clave para administrar productos, stock y visibilidad.</div>',
        unsafe_allow_html=True,
    )

    clave = st.text_input("Clave de administrador", type="password", key="admin_password_input")

    if st.button("Entrar al panel", use_container_width=True, key="admin_login_btn"):
        if clave == ADMIN_PASSWORD:
            st.session_state.admin_autenticado = True
            rerun_app()
        else:
            st.error("Clave incorrecta.")

    st.caption("Clave actual por defecto: admin123. Cámbiala en Railway Variables con ADMIN_PASSWORD.")
    return False


def pagina_admin():
    st.markdown('<div class="admin-page-marker"></div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="admin-shell">
            <div class="section-title">Panel administrador</div>
            <div class="section-subtitle">
                Página escondida para crear productos, editar precios, manejar stock,
                activar/ocultar productos y poner productos destacados.
            </div>
            <div class="admin-notice">
                Link privado: agrega <strong>?admin=panel</strong> al final del link público.<br>
                Ejemplo: <strong>https://tuweb.up.railway.app/?admin=panel</strong>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption(f"Tabla que usa este panel: {tabla_productos_db()}")

    if not base_datos_configurada():
        st.error("La base de datos no está lista para el panel.")
        st.markdown(
            """
            Para usar este panel en Railway agrega estas variables en el servicio de la app:

            DATABASE_URL=${{Postgres.DATABASE_URL}}
            ADMIN_PASSWORD=tu_clave_segura

            Y en requirements.txt debe estar psycopg2-binary.
            """
        )
        return

    try:
        crear_tablas_db()
    except Exception as error:
        st.error(f"No se pudo preparar la tabla productos_web: {error}")
        return

    if not admin_autenticado():
        return

    try:
        productos_admin = leer_productos_db(incluir_inactivos=True)
    except Exception as error:
        st.error(f"No se pudieron leer productos: {error}")
        return

    total_productos = len(productos_admin)
    activos = len([p for p in productos_admin if p.get("activo")])
    destacados = len([p for p in productos_admin if p.get("destacado")])
    stock_total = sum(stock_producto(p) for p in productos_admin)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Productos", total_productos)
    m2.metric("Activos", activos)
    m3.metric("Destacados", destacados)
    m4.metric("Stock total", stock_total)

    tabs = st.tabs(["Productos", "Agregar / editar", "Stock"])

    with tabs[0]:
        st.markdown("### Productos guardados en PostgreSQL")

        if not productos_admin:
            st.info("La tabla está vacía. Puedes cargar productos demo o crear uno nuevo.")
            if st.button("Cargar productos demo en la base de datos", use_container_width=True, key="admin_cargar_demo"):
                try:
                    cargar_productos_demo_db()
                    st.success("Productos demo cargados.")
                    rerun_app()
                except Exception as error:
                    st.error(f"No se pudieron cargar los productos demo: {error}")
        else:
            for producto in productos_admin:
                with st.container(border=True):
                    c1, c2, c3, c4, c5 = st.columns([2.25, 1.15, 1.0, 1.2, 1.2])
                    c1.markdown(
                        f"""
                        <strong>{escape(producto['nombre'])}</strong><br>
                        <small>{escape(producto['categoria'])} · {precio(producto['precio'])}</small><br>
                        <small>ID: {escape(producto['id'])}</small>
                        """,
                        unsafe_allow_html=True,
                    )
                    c2.markdown(stock_badge_html(producto), unsafe_allow_html=True)

                    estado = "Activo" if producto.get("activo") else "Oculto"
                    destacado = " · ⭐ Destacado" if producto.get("destacado") else ""
                    c3.markdown(f"{estado}{destacado}")

                    if c4.button(
                        "Quitar destacado" if producto.get("destacado") else "Poner destacado",
                        key=f"admin_destacado_{key_segura(producto['id'])}",
                        use_container_width=True,
                    ):
                        actualizar_destacado_producto_db(producto["id"], not producto.get("destacado"))
                        rerun_app()

                    if c5.button(
                        "Ocultar" if producto.get("activo") else "Activar",
                        key=f"admin_toggle_{key_segura(producto['id'])}",
                        use_container_width=True,
                    ):
                        actualizar_activo_producto_db(producto["id"], not producto.get("activo"))
                        rerun_app()

                    if st.button(
                        "Eliminar producto",
                        key=f"admin_delete_{key_segura(producto['id'])}",
                        use_container_width=True,
                    ):
                        eliminar_producto_db(producto["id"])
                        st.success("Producto eliminado.")
                        rerun_app()

    with tabs[1]:
        st.markdown("### Crear o editar producto")

        opciones = ["Crear producto nuevo"] + [f"{p['nombre']} ({p['id']})" for p in productos_admin]
        opcion = st.selectbox("Qué quieres hacer", opciones, key="admin_modo_edicion")

        editando = opcion != "Crear producto nuevo"
        producto_base = {
            "id": "",
            "nombre": "",
            "categoria": "",
            "precio": 0,
            "descripcion": "",
            "medidas": "",
            "material": "",
            "imagen": "",
            "imagenes": [],
            "stock": 0,
            "destacado": False,
            "activo": True,
            "colores": [{"nombre": "Único", "hex": COLORES["principal"]}],
        }

        if editando:
            indice = opciones.index(opcion) - 1
            producto_base = productos_admin[indice]

        with st.form("admin_form_producto"):
            nombre = st.text_input("Nombre del producto", value=producto_base.get("nombre", ""))
            id_sugerido = producto_base.get("id") or slug_admin(nombre)
            producto_id = st.text_input(
                "ID interno",
                value=id_sugerido,
                disabled=editando,
                help="No uses espacios. Ejemplo: mesa_auxiliar_2_niveles",
            )

            categoria = st.text_input("Categoría", value=producto_base.get("categoria", ""))
            precio_producto = st.number_input(
                "Precio",
                min_value=0,
                step=1000,
                value=int(producto_base.get("precio") or 0),
            )
            stock = st.number_input(
                "Stock disponible",
                min_value=0,
                step=1,
                value=stock_producto(producto_base),
            )

            descripcion = st.text_area("Descripción", value=producto_base.get("descripcion", ""), height=110)
            medidas = st.text_input("Medidas", value=producto_base.get("medidas", ""))
            material = st.text_input("Material", value=producto_base.get("material", ""))
            imagen = st.text_input("Imagen principal URL", value=producto_base.get("imagen", ""))

            imagenes_texto = st.text_area(
                "Galería de imágenes, una URL por línea",
                value=imagenes_a_texto(producto_base.get("imagenes", [])),
                height=90,
            )

            colores_texto = st.text_area(
                "Colores, uno por línea. Formato: Nombre|#HEX",
                value=colores_a_texto(producto_base.get("colores", [])),
                height=90,
            )

            destacado = st.checkbox(
                "Producto destacado",
                value=bool(producto_base.get("destacado")),
                help="Los productos destacados aparecen primero y pueden mostrarse en la portada.",
            )
            activo = st.checkbox("Visible en la página", value=bool(producto_base.get("activo", True)))

            guardar = st.form_submit_button("Guardar producto", use_container_width=True)

        if guardar:
            producto_id_final = producto_base.get("id") if editando else slug_admin(producto_id or nombre)

            if not nombre.strip():
                st.error("El producto necesita nombre.")
            elif not categoria.strip():
                st.error("El producto necesita categoría.")
            else:
                guardar_producto_db(
                    {
                        "id": producto_id_final,
                        "nombre": nombre.strip(),
                        "categoria": categoria.strip(),
                        "precio": int(precio_producto),
                        "descripcion": descripcion.strip(),
                        "medidas": medidas.strip() or "A definir",
                        "material": material.strip() or "A definir",
                        "imagen": imagen.strip(),
                        "imagenes": parsear_imagenes_texto(imagenes_texto),
                        "stock": int(stock),
                        "destacado": bool(destacado),
                        "activo": bool(activo),
                        "colores": parsear_colores_texto(colores_texto),
                    }
                )
                st.success("Producto guardado correctamente.")
                rerun_app()

    with tabs[2]:
        st.markdown("### Ajuste rápido de stock")

        if not productos_admin:
            st.info("Primero crea o carga productos.")
            return

        opciones_stock = [f"{p['nombre']} ({p['id']})" for p in productos_admin]
        opcion_stock = st.selectbox("Producto", opciones_stock, key="admin_stock_producto")
        producto_stock = productos_admin[opciones_stock.index(opcion_stock)]

        nuevo_stock = st.number_input(
            "Nuevo stock",
            min_value=0,
            step=1,
            value=stock_producto(producto_stock),
            key="admin_stock_nuevo",
        )

        if st.button("Actualizar stock", use_container_width=True, key="admin_stock_guardar"):
            actualizar_stock_producto_db(producto_stock["id"], nuevo_stock)
            st.success("Stock actualizado.")
            rerun_app()

        st.markdown(
            f"""
            <div class="cart-empty-box">
                Producto: <strong>{escape(producto_stock['nombre'])}</strong><br>
                Stock actual: <strong>{stock_producto(producto_stock)}</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ============================================================
# ESTILOS
# ============================================================

def aplicar_estilos():
    fondo = COLORES["fondo_degradado"] if USAR_DEGRADADO else COLORES["fondo_solido"]

    st.markdown(
        f"""
        <style>
        :root {{
            --fondo: {fondo};
            --texto: {COLORES['texto']};
            --texto-suave: {COLORES['texto_suave']};
            --texto-muted: {COLORES['texto_muted']};
            --principal: {COLORES['principal']};
            --principal-hover: {COLORES['principal_hover']};
            --secundario: {COLORES['secundario']};
            --azul: {COLORES['azul']};
            --tarjeta: {COLORES['tarjeta']};
            --tarjeta-2: {COLORES['tarjeta_2']};
            --tarjeta-3: {COLORES['tarjeta_3']};
            --borde: {COLORES['borde']};
            --borde-suave: {COLORES['borde_suave']};
            --radio: {int(ESTILO['radio'])}px;
            --radio-grande: {int(ESTILO['radio_grande'])}px;
        }}

        html {{
            scroll-behavior: smooth;
        }}

        .stApp {{
            background: var(--fondo) !important;
            color: var(--texto) !important;
        }}

        .main .block-container {{
            max-width: {int(ESTILO['ancho_maximo'])}px;
            padding-top: 1rem;
            padding-bottom: 7rem;
        }}

        h1, h2, h3, h4, h5, h6 {{
            color: var(--texto) !important;
            letter-spacing: -0.04em;
        }}

        p, span, div, label {{
            color: var(--texto) !important;
        }}

        div[data-testid="stMarkdownContainer"] p {{
            color: var(--texto-suave) !important;
        }}

        .section-title {{
            font-size: clamp(30px, 4vw, 48px);
            font-weight: 950;
            line-height: 1;
            letter-spacing: -0.06em;
            margin: 6px 0 10px 0;
            color: var(--texto) !important;
        }}

        .section-subtitle {{
            color: var(--texto-suave) !important;
            font-size: 16px;
            line-height: 1.55;
            max-width: 820px;
            font-weight: 700;
        }}

        /* =========================
           BARRA SUPERIOR PROFESIONAL
           ========================= */
        .nav-shell {{
            position: sticky;
            top: 0;
            z-index: 999999;
            margin-bottom: 20px;
            padding: 14px;
            border-radius: var(--radio);
            background: {COLORES['nav_fondo']};
            border: 1px solid {COLORES['nav_borde']};
            box-shadow: 0 22px 55px {COLORES['sombra']};
            backdrop-filter: blur(18px);
        }}

        .brand-wrap {{
            display: flex;
            align-items: center;
            gap: 12px;
            min-height: 50px;
        }}

        .logo-box {{
            width: 50px;
            height: 50px;
            min-width: 50px;
            border-radius: 17px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: {COLORES['logo_fondo']};
            border: 1px solid {COLORES['logo_borde']};
            box-shadow: 0 12px 28px rgba(124, 58, 237, .32);
            color: white !important;
            font-weight: 950;
            font-size: 22px;
            overflow: hidden;
        }}

        .logo-box img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
        }}

        .brand-name {{
            color: var(--texto) !important;
            font-size: 22px;
            font-weight: 950;
            line-height: 1;
            letter-spacing: -0.05em;
        }}

        .brand-slogan {{
            color: var(--texto-muted) !important;
            font-size: 12px;
            font-weight: 750;
            margin-top: 4px;
        }}

        .nav-spacer {{
            height: 4px;
        }}

        /* BOTONES STREAMLIT CON DISEÑO */
        .stButton > button {{
            min-height: 44px !important;
            border: 1px solid rgba(148, 163, 184, 0.16) !important;
            border-radius: {int(ESTILO['radio_boton'])}px !important;
            background:
                linear-gradient(135deg, rgba(15,23,42,.88), rgba(17,28,49,.88)) padding-box,
                linear-gradient(135deg, rgba(124,58,237,.55), rgba(34,211,238,.35)) border-box !important;
            color: var(--texto) !important;
            font-weight: 950 !important;
            box-shadow: 0 12px 26px rgba(2, 8, 23, .24) !important;
            transition: all .16s ease !important;
        }}

        .stButton > button * {{
            color: inherit !important;
        }}

        .stButton > button:hover {{
            background: linear-gradient(135deg, {COLORES['principal']}, {COLORES['secundario']}) !important;
            color: white !important;
            border-color: transparent !important;
            transform: translateY(-1px);
            box-shadow: 0 16px 34px rgba(124, 58, 237, .36) !important;
        }}

        div[class*="st-key-nav_"] button {{
            box-shadow: none !important;
        }}

        div[class*="st-key-carrito_top"] button,
        div[class*="st-key-carrito_flotante_btn"] button {{
            background: linear-gradient(135deg, {COLORES['principal']}, {COLORES['secundario']}) !important;
            color: white !important;
            border: 0 !important;
            box-shadow: 0 16px 34px rgba(124, 58, 237, .36) !important;
        }}

        /* HERO */
        .hero {{
            min-height: 430px;
            padding: clamp(26px, 5vw, 48px);
            border-radius: var(--radio-grande);
            background: {COLORES['hero_degradado']};
            border: 1px solid rgba(255,255,255,.10);
            box-shadow: 0 30px 90px rgba(2, 8, 23, .50);
            display: grid;
            grid-template-columns: minmax(0, 1.12fr) minmax(280px, .88fr);
            gap: 26px;
            align-items: center;
            overflow: hidden;
            position: relative;
        }}

        .hero::after {{
            content: "";
            position: absolute;
            width: 300px;
            height: 300px;
            right: -90px;
            top: -90px;
            border-radius: 999px;
            background: rgba(255,255,255,.08);
            filter: blur(6px);
        }}

        .hero::before {{
            content: "";
            position: absolute;
            width: 260px;
            height: 260px;
            left: -80px;
            bottom: -100px;
            border-radius: 999px;
            background: rgba(34, 211, 238, .12);
            filter: blur(8px);
        }}

        .hero-content {{
            position: relative;
            z-index: 2;
        }}

        .badge {{
            display: inline-flex;
            padding: 8px 14px;
            border-radius: 999px;
            background: rgba(255,255,255,.10);
            color: {COLORES['hero_texto']} !important;
            font-size: 13px;
            font-weight: 950;
            margin-bottom: 18px;
            border: 1px solid rgba(255,255,255,.14);
        }}

        .hero-title {{
            color: {COLORES['hero_texto']} !important;
            font-size: clamp(42px, 7vw, 78px);
            font-weight: 950;
            line-height: .92;
            letter-spacing: -0.08em;
            margin-bottom: 18px;
        }}

        .hero-text {{
            color: {COLORES['hero_texto_suave']} !important;
            font-size: 18px;
            line-height: 1.65;
            font-weight: 700;
        }}

        .hero-preview {{
            position: relative;
            z-index: 2;
            padding: 18px;
            border-radius: 30px;
            background: rgba(15, 23, 42, .58);
            border: 1px solid rgba(255,255,255,.12);
            box-shadow: inset 0 1px 0 rgba(255,255,255,.08);
        }}

        .preview-window {{
            border-radius: 24px;
            overflow: hidden;
            background: #08111F;
            border: 1px solid rgba(255,255,255,.12);
        }}

        .preview-bar {{
            height: 42px;
            display: flex;
            align-items: center;
            gap: 7px;
            padding: 0 14px;
            background: rgba(255,255,255,.06);
        }}

        .preview-dot {{
            width: 10px;
            height: 10px;
            border-radius: 999px;
            background: var(--secundario);
        }}

        .preview-body {{
            padding: 24px;
            min-height: 250px;
            background:
                radial-gradient(circle at top right, rgba(34,211,238,.22), transparent 34%),
                radial-gradient(circle at bottom left, rgba(124,58,237,.24), transparent 38%),
                linear-gradient(135deg, #0F172A, #111827);
        }}

        .preview-card {{
            padding: 18px;
            border-radius: 22px;
            background: rgba(255,255,255,.08);
            border: 1px solid rgba(255,255,255,.12);
            margin-bottom: 14px;
        }}

        .preview-line {{
            height: 12px;
            border-radius: 999px;
            background: rgba(255,255,255,.16);
            margin-top: 10px;
        }}

        .preview-btn {{
            height: 42px;
            border-radius: 999px;
            background: linear-gradient(135deg, {COLORES['principal']}, {COLORES['secundario']});
            margin-top: 16px;
        }}

        /* TARJETAS */
        .info-card,
        .feature-card,
        .category-card,
        .process-card,
        .faq-card,
        .final-cta {{
            background: var(--tarjeta);
            border: 1px solid var(--borde-suave);
            border-radius: var(--radio);
            box-shadow: 0 20px 55px {COLORES['sombra']};
            backdrop-filter: blur(10px);
        }}

        .info-card,
        .feature-card,
        .category-card,
        .process-card,
        .faq-card {{
            padding: 22px;
            height: 100%;
        }}

        .info-card h3,
        .feature-card h3,
        .category-card h3,
        .process-card h3,
        .faq-card h4 {{
            margin-top: 0;
            color: var(--texto) !important;
        }}

        .info-card p,
        .feature-card p,
        .category-card p,
        .process-card p,
        .faq-card p {{
            color: var(--texto-suave) !important;
            font-weight: 700;
            line-height: 1.55;
        }}

        .stat-row {{
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 14px;
            margin: 18px 0 8px 0;
        }}

        .stat-card {{
            padding: 18px;
            border-radius: 22px;
            background: rgba(15, 23, 42, .70);
            border: 1px solid var(--borde-suave);
            box-shadow: 0 16px 36px rgba(2,8,23,.28);
        }}

        .stat-number {{
            font-size: 28px;
            font-weight: 950;
            color: var(--texto) !important;
            line-height: 1;
        }}

        .stat-label {{
            color: var(--texto-muted) !important;
            font-size: 12px;
            font-weight: 850;
            margin-top: 8px;
        }}

        /* PRODUCTOS CON CONTAINER BORDER */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: var(--tarjeta) !important;
            border: 1px solid var(--borde-suave) !important;
            border-radius: var(--radio) !important;
            box-shadow: 0 20px 55px {COLORES['sombra']} !important;
            padding: 8px !important;
            transition: all .18s ease;
        }}

        div[data-testid="stVerticalBlockBorderWrapper"]:has(.product-card-hover-target) {{
            transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease, background .22s ease !important;
            will-change: transform;
        }}

        div[data-testid="stVerticalBlockBorderWrapper"]:has(.product-card-hover-target):hover {{
            border-color: rgba(34,211,238,.72) !important;
            transform: translateY(-9px) scale(1.012) !important;
            box-shadow:
                0 30px 82px rgba(34, 211, 238, .13),
                0 22px 62px rgba(124, 58, 237, .18),
                0 14px 40px rgba(2, 8, 23, .48) !important;
            background:
                radial-gradient(circle at top right, rgba(34,211,238,.10), transparent 34%),
                rgba(15, 23, 42, .94) !important;
        }}

        div[data-testid="stVerticalBlockBorderWrapper"]:has(.product-card-hover-target):hover .product-title {{
            color: {COLORES['secundario']} !important;
        }}

        .product-title {{
            font-size: 22px;
            font-weight: 950;
            line-height: 1.12;
            margin-bottom: 8px;
            color: var(--texto) !important;
        }}

        .product-category {{
            display: inline-flex;
            width: fit-content;
            color: {COLORES['chip_texto']} !important;
            background: {COLORES['chip_fondo']};
            border: 1px solid {COLORES['chip_borde']};
            border-radius: 999px;
            padding: 5px 10px;
            font-size: 11px;
            font-weight: 950;
            margin-bottom: 12px;
            text-transform: uppercase;
            letter-spacing: .06em;
        }}

        .product-description {{
            color: var(--texto-suave) !important;
            line-height: 1.48;
            font-weight: 750;
            min-height: 66px;
        }}

        .product-image-placeholder {{
            height: {int(ESTILO['altura_imagen'])}px;
            border-radius: 22px;
            background:
                radial-gradient(circle at top right, rgba(124,58,237,.24), transparent 30%),
                radial-gradient(circle at bottom left, rgba(34,211,238,.20), transparent 30%),
                linear-gradient(135deg, #111827 0%, #182338 100%);
            border: 1px dashed rgba(148,163,184,.24);
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
            padding: 18px;
            color: var(--texto-muted) !important;
            font-weight: 950;
            margin: 14px 0;
            transition: transform .22s ease, border-color .22s ease, filter .22s ease;
        }}

        .product-image-link {{
            display: block;
            text-decoration: none !important;
            color: inherit !important;
        }}

        .product-image-link img {{
            width: 100%;
            height: {int(ESTILO['altura_imagen'])}px;
            object-fit: cover;
            border-radius: 22px;
            margin: 14px 0;
            border: 1px solid var(--borde-suave);
            box-shadow: 0 14px 34px rgba(2,8,23,.24);
            transition: transform .22s ease, filter .22s ease, box-shadow .22s ease;
        }}

        .product-image-link:hover img,
        .product-image-link:hover .product-image-placeholder {{
            transform: translateY(-3px) scale(1.015);
            filter: brightness(1.07);
            border-color: rgba(34,211,238,.52);
        }}

        .color-dot {{
            width: 17px;
            height: 17px;
            display: inline-block;
            border-radius: 999px;
            border: 1px solid rgba(255,255,255,.28);
            margin-right: 8px;
            vertical-align: middle;
        }}

        .price {{
            font-size: 28px;
            font-weight: 950;
            margin: 12px 0;
            color: var(--texto) !important;
        }}

        .success-box {{
            padding: 10px 12px;
            border-radius: 16px;
            background: {COLORES['success_fondo']};
            border: 1px solid {COLORES['success_borde']};
            color: {COLORES['success_texto']} !important;
            font-weight: 850;
            text-align: center;
            margin-top: 10px;
        }}


        .detail-shell {{
            padding: clamp(20px, 4vw, 34px);
            border-radius: var(--radio-grande);
            background:
                radial-gradient(circle at top right, rgba(34,211,238,.14), transparent 34%),
                radial-gradient(circle at bottom left, rgba(124,58,237,.14), transparent 34%),
                rgba(15, 23, 42, .84);
            border: 1px solid var(--borde-suave);
            box-shadow: 0 26px 76px rgba(2, 8, 23, .44);
            margin-bottom: 22px;
        }}

        .detail-image-placeholder {{
            min-height: 430px;
            border-radius: 28px;
            background:
                radial-gradient(circle at top right, rgba(124,58,237,.24), transparent 30%),
                radial-gradient(circle at bottom left, rgba(34,211,238,.20), transparent 30%),
                linear-gradient(135deg, #111827 0%, #182338 100%);
            border: 1px dashed rgba(148,163,184,.30);
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
            padding: 24px;
            color: var(--texto-muted) !important;
            font-weight: 950;
            margin-bottom: 14px;
        }}

        .detail-title {{
            color: var(--texto) !important;
            font-size: clamp(34px, 5vw, 60px);
            font-weight: 950;
            line-height: .95;
            letter-spacing: -0.07em;
            margin-bottom: 12px;
        }}

        .detail-description {{
            color: var(--texto-suave) !important;
            font-size: 17px;
            line-height: 1.65;
            font-weight: 730;
            margin-bottom: 18px;
        }}

        .detail-meta-grid {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 12px;
            margin: 16px 0;
        }}

        .detail-meta-card {{
            padding: 14px;
            border-radius: 18px;
            background: rgba(15,23,42,.72);
            border: 1px solid var(--borde-suave);
        }}

        .detail-meta-label {{
            color: var(--texto-muted) !important;
            font-size: 11px;
            font-weight: 950;
            text-transform: uppercase;
            letter-spacing: .06em;
            margin-bottom: 5px;
        }}

        .detail-meta-value {{
            color: var(--texto) !important;
            font-size: 14px;
            font-weight: 900;
        }}

        .detail-price {{
            color: var(--texto) !important;
            font-size: 34px;
            font-weight: 950;
            margin: 14px 0;
        }}

        .suggestion-title {{
            font-size: 30px;
            font-weight: 950;
            letter-spacing: -0.05em;
            margin: 20px 0 8px 0;
            color: var(--texto) !important;
        }}

        .stock-pill {{
            display: inline-flex;
            width: fit-content;
            padding: 7px 11px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 950;
            margin: 10px 0;
            border: 1px solid transparent;
        }}

        .stock-ok {{
            background: rgba(34, 197, 94, .12);
            border-color: rgba(34, 197, 94, .34);
            color: #BBF7D0 !important;
        }}

        .stock-warn {{
            background: rgba(245, 158, 11, .14);
            border-color: rgba(245, 158, 11, .38);
            color: #FDE68A !important;
        }}

        .stock-out {{
            background: rgba(239, 68, 68, .14);
            border-color: rgba(239, 68, 68, .38);
            color: #FCA5A5 !important;
        }}

        /* CATEGORÍAS */
        .category-strip {{
            padding: 16px;
            border-radius: var(--radio);
            background: rgba(15,23,42,.64);
            border: 1px solid var(--borde-suave);
            box-shadow: 0 14px 34px rgba(2,8,23,.26);
        }}

        div[class*="st-key-cat_"] button {{
            min-height: 42px !important;
            background: {COLORES['chip_fondo']} !important;
            border: 1px solid {COLORES['chip_borde']} !important;
            color: {COLORES['chip_texto']} !important;
            box-shadow: none !important;
        }}

        div[class*="st-key-cat_"] button:hover {{
            background: linear-gradient(135deg, {COLORES['principal']}, {COLORES['secundario']}) !important;
            color: white !important;
            border-color: transparent !important;
        }}

        .category-select-card {{
            margin-top: 14px;
            padding: 14px;
            border-radius: 20px;
            background: rgba(15,23,42,.62);
            border: 1px solid var(--borde-suave);
            box-shadow: 0 14px 34px rgba(2,8,23,.22);
        }}

        .category-select-title {{
            color: var(--texto) !important;
            font-size: 13px;
            font-weight: 950;
            margin-bottom: 4px;
        }}

        .category-select-subtitle {{
            color: var(--texto-muted) !important;
            font-size: 12px;
            font-weight: 750;
            margin-bottom: 8px;
        }}

        /* FORMULARIOS */
        div[data-testid="stWidgetLabel"] p,
        label,
        .stSelectbox label,
        .stTextInput label,
        .stTextArea label,
        .stNumberInput label,
        .quantity-label,
        .cart-qty-label {{
            color: {COLORES_FORMULARIO['label']} !important;
            font-weight: 850 !important;
        }}

        input,
        textarea,
        div[data-baseweb="select"] > div,
        div[data-baseweb="input"],
        div[data-baseweb="base-input"],
        div[data-baseweb="textarea"],
        div[data-baseweb="input"] > div,
        div[data-baseweb="base-input"] > div,
        div[data-baseweb="textarea"] > div {{
            background-color: {COLORES_FORMULARIO['fondo']} !important;
            color: {COLORES_FORMULARIO['texto']} !important;
            border: 1px solid {COLORES_FORMULARIO['borde']} !important;
            border-radius: 14px !important;
            outline: none !important;
            box-shadow: none !important;
        }}

        input:focus,
        input:focus-visible,
        textarea:focus,
        textarea:focus-visible,
        div[data-baseweb="select"] > div:focus-within,
        div[data-baseweb="input"]:focus-within,
        div[data-baseweb="base-input"]:focus-within,
        div[data-baseweb="textarea"]:focus-within {{
            background-color: {COLORES_FORMULARIO['fondo_focus']} !important;
            border-color: {COLORES_FORMULARIO['borde_focus']} !important;
            box-shadow: 0 0 0 3px {COLORES_FORMULARIO['borde_focus']}33 !important;
        }}

        input::placeholder,
        textarea::placeholder {{
            color: {COLORES_FORMULARIO['placeholder']} !important;
            opacity: 1 !important;
        }}

        div[data-baseweb="select"] span,
        div[data-baseweb="select"] svg,
        div[data-baseweb="select"] * {{
            color: {COLORES_FORMULARIO['texto']} !important;
            fill: {COLORES_FORMULARIO['texto']} !important;
        }}

        div[data-baseweb="popover"],
        div[data-baseweb="menu"],
        ul[role="listbox"] {{
            background: {COLORES_FORMULARIO['dropdown_fondo']} !important;
            color: {COLORES_FORMULARIO['dropdown_texto']} !important;
            border: 1px solid {COLORES_FORMULARIO['borde']} !important;
            border-radius: 14px !important;
        }}

        li[role="option"],
        div[role="option"] {{
            background: {COLORES_FORMULARIO['dropdown_fondo']} !important;
            color: {COLORES_FORMULARIO['dropdown_texto']} !important;
        }}

        li[role="option"]:hover,
        div[role="option"]:hover {{
            background: {COLORES_FORMULARIO['dropdown_hover']} !important;
        }}

        li[aria-selected="true"],
        div[aria-selected="true"] {{
            background: {COLORES_FORMULARIO['dropdown_seleccionado']} !important;
        }}

        .quantity-label {{
            font-size: 14px;
            margin: 10px 0 6px 0;
        }}

        div[class*="st-key-qty_minus_"] button,
        div[class*="st-key-qty_plus_"] button,
        div[class*="st-key-cart_menos_"] button,
        div[class*="st-key-cart_mas_"] button {{
            background: {COLORES_FORMULARIO['stepper_fondo']} !important;
            color: {COLORES_FORMULARIO['stepper_texto']} !important;
            border: 1px solid {COLORES_FORMULARIO['stepper_borde']} !important;
            box-shadow: 0 8px 18px rgba(2, 8, 23, .18) !important;
        }}

        div[class*="st-key-qty_minus_"] button:hover,
        div[class*="st-key-qty_plus_"] button:hover,
        div[class*="st-key-cart_menos_"] button:hover,
        div[class*="st-key-cart_mas_"] button:hover {{
            background: {COLORES_FORMULARIO['stepper_hover']} !important;
            border-color: {COLORES['principal']} !important;
        }}

        div[class*="st-key-qty_manual_"] input,
        div[class*="st-key-cart_qty_"] input {{
            text-align: center !important;
            font-weight: 950 !important;
            color: {COLORES_FORMULARIO['texto']} !important;
            background: transparent !important;
        }}

        /* CARRITO FIJO DE ARRIBA / POPOVER */
        div[data-testid="stPopover"] button {{
            min-height: 44px !important;
            border-radius: 999px !important;
            background: linear-gradient(135deg, {COLORES['principal']}, {COLORES['secundario']}) !important;
            color: white !important;
            border: 0 !important;
            font-weight: 950 !important;
            box-shadow: 0 16px 34px rgba(124, 58, 237, .38) !important;
        }}

        div[data-testid="stPopover"] button * {{
            color: white !important;
        }}

        div[data-testid="stPopover"] button:hover {{
            filter: brightness(1.08);
            transform: translateY(-1px);
        }}

        /* CARRITO FLOTANTE PRO */
        .floating-cart {{
            position: fixed;
            right: 24px;
            bottom: 24px;
            z-index: 999999;
            width: min(390px, calc(100vw - 48px));
            font-family: inherit;
        }}

        .floating-cart summary {{
            list-style: none;
            cursor: pointer;
            user-select: none;
            padding: 0;
            border: 0;
            background: transparent;
        }}

        .floating-cart summary::-webkit-details-marker {{
            display: none;
        }}

        .floating-cart-button {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            padding: 14px 16px;
            border-radius: 999px;
            background:
                radial-gradient(circle at 85% 0%, rgba(255,255,255,.22), transparent 30%),
                linear-gradient(135deg, {COLORES['principal']}, {COLORES['secundario']});
            color: white !important;
            box-shadow: 0 20px 48px rgba(124, 58, 237, .46);
            border: 1px solid rgba(255,255,255,.18);
        }}

        .floating-cart-left {{
            display: flex;
            align-items: center;
            gap: 11px;
            min-width: 0;
        }}

        .floating-cart-icon {{
            width: 42px;
            height: 42px;
            border-radius: 999px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: rgba(255,255,255,.16);
            border: 1px solid rgba(255,255,255,.18);
            font-size: 20px;
            color: white !important;
            flex: 0 0 auto;
        }}

        .floating-cart-title {{
            color: white !important;
            font-size: 15px;
            font-weight: 950;
            line-height: 1.05;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        .floating-cart-subtitle {{
            color: rgba(255,255,255,.78) !important;
            font-size: 11px;
            font-weight: 800;
            margin-top: 3px;
        }}

        .floating-cart-badge {{
            min-width: 34px;
            height: 34px;
            padding: 0 10px;
            border-radius: 999px;
            background: rgba(0,0,0,.22);
            border: 1px solid rgba(255,255,255,.18);
            display: flex;
            align-items: center;
            justify-content: center;
            color: white !important;
            font-size: 13px;
            font-weight: 950;
            flex: 0 0 auto;
        }}

        .floating-cart[open] .floating-cart-button {{
            border-radius: 24px 24px 0 0;
        }}

        .floating-cart-panel {{
            padding: 16px;
            border-radius: 0 0 24px 24px;
            background:
                radial-gradient(circle at top right, rgba(124,58,237,.16), transparent 34%),
                rgba(11, 18, 32, .98);
            border: 1px solid {COLORES['carrito_borde']};
            border-top: 0;
            box-shadow: 0 30px 86px rgba(0,0,0,.52);
            max-height: min(640px, calc(100vh - 120px));
            overflow-y: auto;
            backdrop-filter: blur(18px);
        }}

        .floating-cart-note {{
            padding: 10px 12px;
            border-radius: 16px;
            background: rgba(34,211,238,.09);
            border: 1px solid rgba(34,211,238,.18);
            color: var(--texto-suave) !important;
            font-size: 12px;
            font-weight: 750;
            line-height: 1.35;
            margin-bottom: 10px;
        }}

        .cart-drawer-title {{
            color: white !important;
            font-size: 24px;
            font-weight: 950;
            letter-spacing: -0.04em;
            line-height: 1;
            margin-bottom: 5px;
        }}

        .cart-drawer-subtitle {{
            color: var(--texto-muted) !important;
            font-size: 12px;
            font-weight: 800;
            margin-bottom: 14px;
        }}

        .cart-empty-box {{
            padding: 18px;
            border-radius: 18px;
            border: 1px dashed {COLORES['carrito_borde']};
            background: {COLORES['tarjeta_2']};
            text-align: center;
            color: var(--texto-suave) !important;
            font-weight: 800;
        }}

        .cart-mini-item {{
            padding: 14px !important;
            border-radius: 20px !important;
            border: 1px solid {COLORES['carrito_borde']} !important;
            background: linear-gradient(135deg, #0F172A, #111C31) !important;
            margin: 12px 0 10px 0 !important;
            box-shadow: 0 12px 26px rgba(2, 8, 23, .24) !important;
        }}

        .cart-mini-title,
        .cart-mini-price {{
            color: white !important;
            font-weight: 950 !important;
        }}

        .cart-mini-meta {{
            color: var(--texto-muted) !important;
            font-size: 12px !important;
            font-weight: 800 !important;
        }}

        .cart-total-box {{
            margin-top: 12px;
            padding: 14px 16px;
            border-radius: 18px;
            background: {COLORES['tarjeta_2']};
            border: 1px solid {COLORES['carrito_borde']};
            color: white !important;
            font-size: 20px;
            font-weight: 950;
        }}

        .whatsapp-link,
        .email-link {{
            display: block;
            width: 100%;
            text-align: center;
            padding: 13px 16px;
            border-radius: {int(ESTILO['radio_boton'])}px;
            font-weight: 950;
            text-decoration: none !important;
            color: white !important;
            margin: 8px 0;
            box-shadow: 0 12px 28px rgba(0,0,0,.28);
        }}

        .whatsapp-link {{
            background: linear-gradient(135deg, {COLORES['whatsapp']}, #15803D);
        }}

        .floating-whatsapp-link {{
            display: block;
            width: 100%;
            text-align: center;
            padding: 14px 16px;
            border-radius: 18px;
            font-weight: 950;
            text-decoration: none !important;
            color: white !important;
            margin-top: 12px;
            background:
                radial-gradient(circle at 85% 0%, rgba(255,255,255,.20), transparent 28%),
                linear-gradient(135deg, {COLORES['whatsapp']}, #16A34A);
            border: 1px solid rgba(255,255,255,.14);
            box-shadow: 0 16px 36px rgba(34, 197, 94, .28);
        }}

        .floating-whatsapp-link:hover {{
            filter: brightness(1.08);
            transform: translateY(-1px);
        }}

        .email-link {{
            background: linear-gradient(135deg, {COLORES['principal']}, {COLORES['secundario']});
        }}

        div[data-testid="stPopoverBody"] {{
            background: rgba(11, 18, 32, .98) !important;
            border: 1px solid {COLORES['carrito_borde']} !important;
            border-radius: 24px !important;
            box-shadow: 0 28px 80px rgba(0, 0, 0, .48) !important;
            backdrop-filter: blur(18px) !important;
            max-height: min(720px, calc(100vh - 120px)) !important;
            overflow-y: auto !important;
        }}

        div[data-testid="stPopoverBody"] * {{
            color: white !important;
        }}

        div[class*="st-key-cart_del_"] button,
        div[class*="st-key-vaciar_carrito"] button {{
            background: linear-gradient(135deg, #EF4444, #B91C1C) !important;
            color: white !important;
            border: 0 !important;
        }}

        .final-cta {{
            margin-top: 24px;
            padding: clamp(24px, 5vw, 42px);
            border-radius: var(--radio-grande);
            background:
                radial-gradient(circle at right, rgba(34,211,238,.16), transparent 36%),
                linear-gradient(135deg, rgba(124,58,237,.24), rgba(37,99,235,.18));
        }}


        /* CARRITO FLOTANTE STREAMLIT REAL */
        .st-key-carrito_flotante_streamlit {{
            position: fixed !important;
            right: 24px !important;
            bottom: 24px !important;
            z-index: 1000002 !important;
            width: min(370px, calc(100vw - 48px)) !important;
        }}

        .st-key-carrito_flotante_streamlit div[data-testid="stPopover"] button {{
            width: 100% !important;
            min-height: 58px !important;
            border-radius: 999px !important;
            background:
                radial-gradient(circle at 85% 0%, rgba(255,255,255,.22), transparent 30%),
                linear-gradient(135deg, {COLORES['principal']}, {COLORES['secundario']}) !important;
            color: white !important;
            border: 1px solid rgba(255,255,255,.18) !important;
            font-weight: 950 !important;
            box-shadow: 0 20px 48px rgba(124, 58, 237, .46) !important;
        }}

        .st-key-carrito_flotante_streamlit div[data-testid="stPopover"] button * {{
            color: white !important;
        }}

        .st-key-carrito_flotante_streamlit div[data-testid="stPopover"] button:hover {{
            filter: brightness(1.08);
            transform: translateY(-2px);
        }}

        div[data-testid="stPopoverBody"] .whatsapp-link {{
            background:
                radial-gradient(circle at 85% 0%, rgba(255,255,255,.20), transparent 28%),
                linear-gradient(135deg, {COLORES['whatsapp']}, #16A34A) !important;
            border: 1px solid rgba(255,255,255,.14) !important;
            box-shadow: 0 16px 36px rgba(34, 197, 94, .28) !important;
            border-radius: 18px !important;
            padding: 14px 16px !important;
        }}

        @media (max-width: 700px) {{
            .st-key-carrito_flotante_streamlit {{
                right: 14px !important;
                bottom: 14px !important;
                width: calc(100vw - 28px) !important;
            }}
        }}


        /* ============================================================
           AJUSTE FINAL STREAMLIT
           Esto controla colores internos que Streamlit suele dejar feos.
           Modifica COLORES_STREAMLIT y COLORES_FORMULARIO arriba.
           ============================================================ */

        /* Fondo y raíz de Streamlit */
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stDecoration"] {{
            background: transparent !important;
        }}

        header[data-testid="stHeader"] {{
            background: rgba(5, 8, 22, 0.72) !important;
            backdrop-filter: blur(14px) !important;
        }}

        [data-testid="stToolbar"] * {{
            color: {COLORES['texto_suave']} !important;
        }}

        /* Sidebar por si después se usa */
        [data-testid="stSidebar"] {{
            background: {COLORES['tarjeta_2']} !important;
            border-right: 1px solid {COLORES_STREAMLIT['contenedor_borde']} !important;
        }}

        [data-testid="stSidebar"] * {{
            color: {COLORES['texto']} !important;
        }}

        /* Textos secundarios de Streamlit */
        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] *,
        .stCaptionContainer,
        small {{
            color: {COLORES_STREAMLIT['caption']} !important;
        }}

        a {{
            color: {COLORES_STREAMLIT['link']} !important;
        }}

        hr,
        [data-testid="stDivider"] {{
            border-color: {COLORES_STREAMLIT['divider']} !important;
            background-color: {COLORES_STREAMLIT['divider']} !important;
        }}

        /* Alertas: warning, success, info, error */
        div[data-testid="stAlert"] {{
            background: {COLORES_STREAMLIT['alerta_fondo']} !important;
            color: {COLORES_STREAMLIT['alerta_texto']} !important;
            border: 1px solid {COLORES_STREAMLIT['alerta_borde']} !important;
            border-radius: 18px !important;
            box-shadow: 0 14px 34px rgba(2, 8, 23, .28) !important;
        }}

        div[data-testid="stAlert"] * {{
            color: {COLORES_STREAMLIT['alerta_texto']} !important;
        }}

        div[data-testid="stAlert"] svg {{
            fill: {COLORES_STREAMLIT['alerta_texto']} !important;
            stroke: {COLORES_STREAMLIT['alerta_texto']} !important;
        }}

        div[data-testid="stAlert"]:has([data-testid="stMarkdownContainer"] p) {{
            background: {COLORES_STREAMLIT['alerta_fondo']} !important;
        }}

        /* st.success */
        div[data-testid="stAlert"][kind="success"],
        div[data-testid="stAlert"]:has(svg[viewBox]) {{
            border-color: {COLORES_STREAMLIT['success_borde']} !important;
        }}

        /* Code blocks */
        code,
        pre,
        div[data-testid="stCodeBlock"] {{
            background: {COLORES_STREAMLIT['contenedor_fondo_2']} !important;
            color: {COLORES['texto']} !important;
            border: 1px solid {COLORES_STREAMLIT['contenedor_borde']} !important;
            border-radius: 16px !important;
        }}

        /* Popover / menús / overlays */
        div[data-baseweb="popover"],
        div[data-testid="stPopoverBody"],
        div[data-baseweb="menu"],
        ul[role="listbox"] {{
            background:
                radial-gradient(circle at top right, rgba(124,58,237,.12), transparent 34%),
                {COLORES_STREAMLIT['tooltip_fondo']} !important;
            border: 1px solid {COLORES_STREAMLIT['contenedor_borde']} !important;
            color: {COLORES_STREAMLIT['tooltip_texto']} !important;
            border-radius: 18px !important;
            box-shadow: 0 28px 80px rgba(0,0,0,.48) !important;
        }}

        div[data-baseweb="popover"] *,
        div[data-testid="stPopoverBody"] *,
        div[data-baseweb="menu"] *,
        ul[role="listbox"] * {{
            color: {COLORES_STREAMLIT['tooltip_texto']} !important;
        }}

        /* Selectbox más completo */
        div[data-baseweb="select"] > div {{
            background: {COLORES_FORMULARIO['fondo']} !important;
            border-color: {COLORES_FORMULARIO['borde']} !important;
            box-shadow: none !important;
        }}

        div[data-baseweb="select"] > div:hover {{
            border-color: {COLORES_FORMULARIO['borde_focus']} !important;
        }}

        div[data-baseweb="select"] div,
        div[data-baseweb="select"] span {{
            color: {COLORES_FORMULARIO['texto']} !important;
        }}

        li[role="option"],
        div[role="option"] {{
            background: {COLORES_FORMULARIO['dropdown_fondo']} !important;
            color: {COLORES_FORMULARIO['dropdown_texto']} !important;
        }}

        li[role="option"]:hover,
        div[role="option"]:hover {{
            background: {COLORES_FORMULARIO['dropdown_hover']} !important;
            color: {COLORES_FORMULARIO['dropdown_texto']} !important;
        }}

        li[aria-selected="true"],
        div[aria-selected="true"] {{
            background: {COLORES_FORMULARIO['dropdown_seleccionado']} !important;
            color: {COLORES_FORMULARIO['dropdown_texto']} !important;
        }}

        /* Inputs más agresivo */
        input,
        textarea,
        input[type="text"],
        input[type="number"],
        input[type="email"],
        input[type="password"] {{
            background: {COLORES_FORMULARIO['fondo']} !important;
            color: {COLORES_FORMULARIO['texto']} !important;
            caret-color: {COLORES_FORMULARIO['texto']} !important;
            border-color: {COLORES_FORMULARIO['borde']} !important;
        }}

        input:disabled,
        textarea:disabled,
        button:disabled {{
            opacity: .55 !important;
            background: {COLORES_STREAMLIT['contenedor_fondo_3']} !important;
            color: {COLORES_STREAMLIT['caption']} !important;
            border-color: {COLORES_STREAMLIT['contenedor_borde']} !important;
        }}

        /* Number input */
        div[data-testid="stNumberInput"] button {{
            background: {COLORES_FORMULARIO['stepper_fondo']} !important;
            color: {COLORES_FORMULARIO['stepper_texto']} !important;
            border-color: {COLORES_FORMULARIO['stepper_borde']} !important;
        }}

        div[data-testid="stNumberInput"] button svg {{
            fill: {COLORES_FORMULARIO['stepper_texto']} !important;
            stroke: {COLORES_FORMULARIO['stepper_texto']} !important;
        }}

        /* Checkbox / Radio */
        div[data-testid="stCheckbox"],
        div[data-testid="stRadio"] {{
            color: {COLORES['texto']} !important;
        }}

        div[data-testid="stCheckbox"] label,
        div[data-testid="stRadio"] label {{
            color: {COLORES['texto']} !important;
        }}

        div[data-testid="stCheckbox"] span,
        div[data-testid="stRadio"] span {{
            color: {COLORES['texto_suave']} !important;
        }}

        input[type="checkbox"],
        input[type="radio"] {{
            accent-color: {COLORES_STREAMLIT['control_activo']} !important;
        }}

        /* Slider */
        div[data-testid="stSlider"] * {{
            color: {COLORES['texto_suave']} !important;
        }}

        div[data-testid="stSlider"] [role="slider"] {{
            background: {COLORES_STREAMLIT['control_activo']} !important;
            border-color: {COLORES_STREAMLIT['control_activo_2']} !important;
            box-shadow: 0 0 0 4px rgba(124,58,237,.20) !important;
        }}

        /* Expander */
        div[data-testid="stExpander"] {{
            background: {COLORES_STREAMLIT['contenedor_fondo']} !important;
            border: 1px solid {COLORES_STREAMLIT['contenedor_borde']} !important;
            border-radius: 18px !important;
            overflow: hidden !important;
            box-shadow: 0 14px 34px rgba(2,8,23,.24) !important;
        }}

        div[data-testid="stExpander"] summary {{
            background: {COLORES_STREAMLIT['contenedor_fondo_2']} !important;
            color: {COLORES['texto']} !important;
        }}

        div[data-testid="stExpander"] * {{
            color: {COLORES['texto_suave']} !important;
        }}

        /* Tabs */
        div[data-testid="stTabs"] [role="tablist"] {{
            gap: 8px !important;
            border-bottom: 1px solid {COLORES_STREAMLIT['divider']} !important;
        }}

        div[data-testid="stTabs"] button[role="tab"] {{
            background: {COLORES_STREAMLIT['tab_fondo']} !important;
            color: {COLORES_STREAMLIT['tab_texto']} !important;
            border: 1px solid {COLORES['chip_borde']} !important;
            border-radius: 999px !important;
            padding: 8px 16px !important;
            font-weight: 900 !important;
        }}

        div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
            background: {COLORES_STREAMLIT['tab_fondo_activo']} !important;
            color: white !important;
            border-color: transparent !important;
        }}

        div[data-testid="stTabs"] button[role="tab"] * {{
            color: inherit !important;
        }}

        /* File uploader por si se usa después */
        div[data-testid="stFileUploader"] section {{
            background: {COLORES_STREAMLIT['uploader_fondo']} !important;
            border: 1px dashed {COLORES_STREAMLIT['uploader_borde']} !important;
            border-radius: 20px !important;
        }}

        div[data-testid="stFileUploader"] * {{
            color: {COLORES['texto_suave']} !important;
        }}

        /* Dataframes / tablas por si se agregan */
        div[data-testid="stDataFrame"],
        div[data-testid="stTable"] {{
            background: {COLORES_STREAMLIT['contenedor_fondo']} !important;
            border: 1px solid {COLORES_STREAMLIT['contenedor_borde']} !important;
            border-radius: 18px !important;
            overflow: hidden !important;
        }}

        table,
        th,
        td {{
            background: {COLORES_STREAMLIT['contenedor_fondo']} !important;
            color: {COLORES['texto']} !important;
            border-color: {COLORES_STREAMLIT['contenedor_borde']} !important;
        }}

        /* Download button / form submit / popover button */
        div[data-testid="stDownloadButton"] button,
        div[data-testid="stFormSubmitButton"] button,
        div[data-testid="stPopover"] button {{
            border-radius: {int(ESTILO['radio_boton'])}px !important;
            background: linear-gradient(135deg, {COLORES['principal']}, {COLORES['secundario']}) !important;
            color: white !important;
            border: 0 !important;
            font-weight: 950 !important;
            box-shadow: 0 14px 34px rgba(124,58,237,.30) !important;
        }}

        div[data-testid="stDownloadButton"] button *,
        div[data-testid="stFormSubmitButton"] button *,
        div[data-testid="stPopover"] button * {{
            color: white !important;
        }}

        /* Multiselect tags */
        div[data-baseweb="tag"] {{
            background: {COLORES['chip_fondo']} !important;
            border: 1px solid {COLORES['chip_borde']} !important;
            color: {COLORES['chip_texto']} !important;
            border-radius: 999px !important;
        }}

        div[data-baseweb="tag"] * {{
            color: {COLORES['chip_texto']} !important;
        }}

        /* Scrollbar */
        ::-webkit-scrollbar {{
            width: 10px;
            height: 10px;
        }}

        ::-webkit-scrollbar-track {{
            background: {COLORES['fondo_solido']};
        }}

        ::-webkit-scrollbar-thumb {{
            background: linear-gradient(135deg, {COLORES['principal']}, {COLORES['secundario']});
            border-radius: 999px;
            border: 2px solid {COLORES['fondo_solido']};
        }}

        ::selection {{
            background: {COLORES['principal']}88;
            color: white;
        }}


        /* ============================================================
           AJUSTE VISUAL FINAL DEL CARRITO
           Esto arregla el fondo negro feo del carrito y lo deja
           con los colores premium de la página.
           ============================================================ */

        div[data-testid="stPopoverBody"]:has(.cart-drawer-title) {{
            background:
                radial-gradient(circle at top right, rgba(124, 58, 237, .26), transparent 34%),
                radial-gradient(circle at bottom left, rgba(34, 211, 238, .18), transparent 38%),
                linear-gradient(135deg, rgba(15, 23, 42, .98), rgba(17, 28, 49, .98)) !important;
            border: 1px solid rgba(34, 211, 238, .26) !important;
            border-radius: 26px !important;
            box-shadow:
                0 30px 86px rgba(2, 8, 23, .58),
                0 0 0 1px rgba(124, 58, 237, .10) inset !important;
            backdrop-filter: blur(18px) !important;
            padding: 18px !important;
        }}

        div[data-testid="stPopoverBody"]:has(.cart-drawer-title) > div {{
            background: transparent !important;
        }}

        div[data-testid="stPopoverBody"] .cart-drawer-title {{
            color: #FFFFFF !important;
            font-size: 25px !important;
            font-weight: 950 !important;
            letter-spacing: -0.04em !important;
            text-shadow: 0 10px 28px rgba(0,0,0,.26);
        }}

        div[data-testid="stPopoverBody"] .cart-drawer-subtitle {{
            color: #D6E4FF !important;
            font-size: 12px !important;
            font-weight: 850 !important;
            margin-bottom: 14px !important;
        }}

        div[data-testid="stPopoverBody"] .cart-empty-box {{
            background:
                radial-gradient(circle at top right, rgba(34, 211, 238, .14), transparent 35%),
                linear-gradient(135deg, rgba(29, 78, 216, .22), rgba(124, 58, 237, .18)) !important;
            border: 1px dashed rgba(34, 211, 238, .42) !important;
            border-radius: 22px !important;
            color: #F8FAFC !important;
            box-shadow:
                0 16px 38px rgba(2, 8, 23, .28),
                inset 0 1px 0 rgba(255,255,255,.06) !important;
        }}

        div[data-testid="stPopoverBody"] .cart-empty-box * {{
            color: #F8FAFC !important;
        }}

        div[data-testid="stPopoverBody"] .cart-mini-item {{
            background:
                radial-gradient(circle at top right, rgba(124, 58, 237, .14), transparent 32%),
                linear-gradient(135deg, rgba(17, 28, 49, .96), rgba(23, 35, 58, .96)) !important;
            border: 1px solid rgba(148, 163, 184, .22) !important;
            border-radius: 22px !important;
            box-shadow: 0 16px 40px rgba(2, 8, 23, .32) !important;
        }}

        div[data-testid="stPopoverBody"] .cart-mini-title {{
            color: #FFFFFF !important;
        }}

        div[data-testid="stPopoverBody"] .cart-mini-meta {{
            color: #BFD3F7 !important;
        }}

        div[data-testid="stPopoverBody"] .cart-mini-price {{
            color: #E0F2FE !important;
        }}

        div[data-testid="stPopoverBody"] .cart-total-box {{
            background:
                radial-gradient(circle at right, rgba(34, 211, 238, .13), transparent 36%),
                linear-gradient(135deg, rgba(124, 58, 237, .20), rgba(37, 99, 235, .16)) !important;
            border: 1px solid rgba(34, 211, 238, .30) !important;
            border-radius: 20px !important;
            color: #FFFFFF !important;
            box-shadow: 0 16px 38px rgba(2, 8, 23, .28) !important;
        }}

        div[data-testid="stPopoverBody"] div[class*="st-key-cart_menos_"] button,
        div[data-testid="stPopoverBody"] div[class*="st-key-cart_mas_"] button {{
            background: linear-gradient(135deg, rgba(15,23,42,.92), rgba(23,35,58,.92)) !important;
            color: #F8FAFC !important;
            border: 1px solid rgba(34, 211, 238, .22) !important;
            box-shadow: 0 10px 24px rgba(2, 8, 23, .24) !important;
        }}

        div[data-testid="stPopoverBody"] div[class*="st-key-cart_menos_"] button:hover,
        div[data-testid="stPopoverBody"] div[class*="st-key-cart_mas_"] button:hover {{
            background: linear-gradient(135deg, rgba(124,58,237,.80), rgba(34,211,238,.62)) !important;
            border-color: transparent !important;
        }}

        div[data-testid="stPopoverBody"] div[class*="st-key-cart_qty_"] div[data-baseweb="input"],
        div[data-testid="stPopoverBody"] div[class*="st-key-cart_qty_"] div[data-baseweb="base-input"] {{
            background: rgba(15, 23, 42, .84) !important;
            border: 1px solid rgba(34, 211, 238, .24) !important;
            border-radius: 14px !important;
        }}

        div[data-testid="stPopoverBody"] div[class*="st-key-cart_qty_"] input {{
            color: #FFFFFF !important;
            background: transparent !important;
        }}

        div[data-testid="stPopoverBody"] .whatsapp-link {{
            background:
                radial-gradient(circle at 85% 0%, rgba(255,255,255,.20), transparent 28%),
                linear-gradient(135deg, #22C55E, #16A34A) !important;
            color: white !important;
            border: 1px solid rgba(255,255,255,.16) !important;
            border-radius: 18px !important;
            box-shadow: 0 16px 36px rgba(34, 197, 94, .30) !important;
        }}

        div[data-testid="stPopoverBody"] div[class*="st-key-vaciar_carrito"] button {{
            background: linear-gradient(135deg, #EF4444, #B91C1C) !important;
            color: #FFFFFF !important;
            border: 0 !important;
            box-shadow: 0 14px 30px rgba(239, 68, 68, .24) !important;
        }}

        /* Si se usa el carrito flotante antiguo por navegador, también queda con estos colores */
        .floating-cart-panel {{
            background:
                radial-gradient(circle at top right, rgba(124, 58, 237, .24), transparent 34%),
                radial-gradient(circle at bottom left, rgba(34, 211, 238, .16), transparent 38%),
                linear-gradient(135deg, rgba(15, 23, 42, .98), rgba(17, 28, 49, .98)) !important;
            border: 1px solid rgba(34, 211, 238, .26) !important;
        }}


        /* ============================================================
           PANEL ADMIN PRIVADO
           Corrige colores y superposición de elementos Streamlit.
           ============================================================ */

        .admin-page-marker {{
            display: none;
        }}

        .admin-shell {{
            padding: clamp(18px, 3vw, 30px);
            border-radius: var(--radio-grande);
            background:
                radial-gradient(circle at top right, rgba(124, 58, 237, .20), transparent 35%),
                radial-gradient(circle at bottom left, rgba(34, 211, 238, .13), transparent 36%),
                linear-gradient(135deg, rgba(15, 23, 42, .94), rgba(17, 28, 49, .94));
            border: 1px solid rgba(34, 211, 238, .20);
            box-shadow: 0 30px 90px rgba(2, 8, 23, .48);
            margin-bottom: 20px;
        }}

        .admin-notice {{
            padding: 14px 16px;
            border-radius: 20px;
            background:
                radial-gradient(circle at right, rgba(34, 211, 238, .12), transparent 34%),
                rgba(15, 23, 42, .78);
            border: 1px solid rgba(34, 211, 238, .22);
            color: var(--texto-suave) !important;
            font-weight: 800;
            line-height: 1.45;
            margin: 14px 0;
        }}

        .admin-danger-note {{
            padding: 14px 16px;
            border-radius: 20px;
            background: rgba(239, 68, 68, .12);
            border: 1px solid rgba(239, 68, 68, .32);
            color: #FCA5A5 !important;
            font-weight: 850;
            margin: 14px 0;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) {{
            isolation: isolate !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stVerticalBlockBorderWrapper"] {{
            background:
                radial-gradient(circle at top right, rgba(34, 211, 238, .06), transparent 34%),
                rgba(15, 23, 42, .88) !important;
            border: 1px solid rgba(148, 163, 184, .18) !important;
            border-radius: 24px !important;
            box-shadow: 0 18px 46px rgba(2, 8, 23, .32) !important;
            overflow: visible !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) [data-testid="stMetric"] {{
            background:
                linear-gradient(135deg, rgba(124,58,237,.16), rgba(34,211,238,.10)) !important;
            border: 1px solid rgba(34, 211, 238, .20) !important;
            border-radius: 20px !important;
            padding: 16px !important;
            box-shadow: 0 16px 36px rgba(2, 8, 23, .26) !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) [data-testid="stMetric"] * {{
            color: var(--texto) !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stTabs"] {{
            background: transparent !important;
            overflow: visible !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stTabs"] [role="tablist"] {{
            position: relative !important;
            z-index: 3 !important;
            display: flex !important;
            flex-wrap: wrap !important;
            gap: 10px !important;
            padding: 10px !important;
            border-radius: 22px !important;
            background: rgba(15, 23, 42, .72) !important;
            border: 1px solid rgba(148, 163, 184, .16) !important;
            margin-bottom: 16px !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stTabs"] button[role="tab"] {{
            position: relative !important;
            z-index: 4 !important;
            background: rgba(17, 28, 49, .92) !important;
            color: #E2E8F0 !important;
            border: 1px solid rgba(148, 163, 184, .18) !important;
            border-radius: 999px !important;
            padding: 10px 18px !important;
            font-weight: 950 !important;
            box-shadow: none !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
            background: linear-gradient(135deg, {COLORES['principal']}, {COLORES['secundario']}) !important;
            color: white !important;
            border-color: transparent !important;
            box-shadow: 0 14px 32px rgba(124,58,237,.30) !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stTabs"] button[role="tab"] * {{
            color: inherit !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stTabContent"] {{
            position: relative !important;
            z-index: 1 !important;
            padding-top: 4px !important;
            overflow: visible !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) form {{
            background:
                radial-gradient(circle at top right, rgba(124,58,237,.12), transparent 34%),
                rgba(15, 23, 42, .78) !important;
            border: 1px solid rgba(148, 163, 184, .18) !important;
            border-radius: 24px !important;
            padding: 18px !important;
            box-shadow: 0 18px 46px rgba(2, 8, 23, .30) !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) input,
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) textarea,
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-baseweb="select"] > div,
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-baseweb="input"],
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-baseweb="base-input"],
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-baseweb="textarea"] {{
            background: rgba(15, 23, 42, .95) !important;
            color: #F8FAFC !important;
            border: 1px solid rgba(34, 211, 238, .22) !important;
            border-radius: 15px !important;
            box-shadow: none !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) input:focus,
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) textarea:focus,
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-baseweb="select"] > div:focus-within,
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-baseweb="input"]:focus-within,
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-baseweb="base-input"]:focus-within,
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-baseweb="textarea"]:focus-within {{
            border-color: {COLORES['secundario']} !important;
            box-shadow: 0 0 0 3px rgba(34, 211, 238, .18) !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) label,
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stWidgetLabel"] p {{
            color: #E2E8F0 !important;
            font-weight: 900 !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) .stButton > button,
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stFormSubmitButton"] button {{
            min-height: 44px !important;
            border-radius: 999px !important;
            font-weight: 950 !important;
            border: 1px solid rgba(34, 211, 238, .20) !important;
            background:
                linear-gradient(135deg, rgba(15,23,42,.92), rgba(17,28,49,.92)) padding-box,
                linear-gradient(135deg, rgba(124,58,237,.58), rgba(34,211,238,.38)) border-box !important;
            color: #F8FAFC !important;
            box-shadow: 0 12px 26px rgba(2, 8, 23, .24) !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) .stButton > button:hover,
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stFormSubmitButton"] button:hover {{
            background: linear-gradient(135deg, {COLORES['principal']}, {COLORES['secundario']}) !important;
            border-color: transparent !important;
            color: white !important;
            transform: translateY(-1px);
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[class*="st-key-admin_delete_"] button {{
            background: linear-gradient(135deg, #EF4444, #B91C1C) !important;
            color: white !important;
            border: 0 !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[class*="st-key-admin_destacado_"] button {{
            background: linear-gradient(135deg, #F59E0B, #7C3AED) !important;
            color: white !important;
            border: 0 !important;
            box-shadow: 0 14px 32px rgba(245, 158, 11, .22) !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[class*="st-key-admin_toggle_"] button {{
            background: linear-gradient(135deg, #2563EB, #22D3EE) !important;
            color: white !important;
            border: 0 !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stAlert"] {{
            border-radius: 18px !important;
            background: rgba(15, 23, 42, .92) !important;
            border: 1px solid rgba(34, 211, 238, .22) !important;
            color: #E2E8F0 !important;
            box-shadow: 0 14px 34px rgba(2, 8, 23, .26) !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stAlert"] * {{
            color: #E2E8F0 !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-baseweb="popover"],
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) ul[role="listbox"] {{
            z-index: 1000005 !important;
            background: #0F172A !important;
            border: 1px solid rgba(34, 211, 238, .22) !important;
            border-radius: 18px !important;
            box-shadow: 0 26px 70px rgba(0,0,0,.44) !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) li[role="option"],
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[role="option"] {{
            background: #0F172A !important;
            color: #F8FAFC !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) li[role="option"]:hover,
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[role="option"]:hover {{
            background: #1E293B !important;
        }}

        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stMarkdownContainer"] p,
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) small,
        div[data-testid="stVerticalBlock"]:has(.admin-page-marker) [data-testid="stCaptionContainer"] * {{
            color: #CBD5E1 !important;
        }}

        @media (max-width: 850px) {{
            .hero {{
                grid-template-columns: 1fr;
            }}

            .stat-row {{
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }}
        }}

        @media (max-width: 700px) {{
            .nav-shell {{
                position: relative;
                top: auto;
            }}

            .brand-wrap {{
                margin-bottom: 8px;
            }}

            .hero {{
                padding: 26px;
                min-height: 320px;
            }}

            .floating-cart {{
                right: 14px;
                bottom: 14px;
                width: calc(100vw - 28px);
            }}
        }}

        /* ============================================================
           MEJORA RESPONSIVE SOLO CELULAR
           No cambia la vista de computador. Solo aplica bajo 760px.
           ============================================================ */

        @media (max-width: 760px) {{
            html, body {{
                overflow-x: hidden !important;
            }}

            .main .block-container {{
                max-width: 100% !important;
                padding-left: 14px !important;
                padding-right: 14px !important;
                padding-top: .65rem !important;
                padding-bottom: 8.5rem !important;
            }}

            .section-title {{
                font-size: clamp(28px, 9vw, 38px) !important;
                line-height: .98 !important;
                letter-spacing: -0.055em !important;
                margin-top: 8px !important;
            }}

            .section-subtitle {{
                font-size: 14px !important;
                line-height: 1.5 !important;
                max-width: 100% !important;
            }}

            .nav-shell {{
                position: relative !important;
                top: auto !important;
                margin-bottom: 14px !important;
                padding: 12px !important;
                border-radius: 22px !important;
                box-shadow: 0 14px 34px rgba(2, 8, 23, .34) !important;
            }}

            .brand-wrap {{
                gap: 10px !important;
                min-height: 42px !important;
                margin-bottom: 10px !important;
            }}

            .logo-box {{
                width: 44px !important;
                height: 44px !important;
                min-width: 44px !important;
                border-radius: 15px !important;
                font-size: 19px !important;
            }}

            .brand-name {{
                font-size: 19px !important;
                letter-spacing: -0.045em !important;
            }}

            .brand-slogan {{
                font-size: 11px !important;
                line-height: 1.25 !important;
            }}

            div[class*="st-key-nav_"] button,
            div[class*="st-key-carrito_top"] button {{
                min-height: 40px !important;
                font-size: 12px !important;
                padding: 8px 8px !important;
            }}

            .hero {{
                min-height: unset !important;
                grid-template-columns: 1fr !important;
                gap: 18px !important;
                padding: 22px !important;
                border-radius: 26px !important;
            }}

            .hero-title {{
                font-size: clamp(38px, 13vw, 54px) !important;
                line-height: .92 !important;
                letter-spacing: -0.075em !important;
                margin-bottom: 14px !important;
            }}

            .hero-text {{
                font-size: 15px !important;
                line-height: 1.5 !important;
            }}

            .badge {{
                font-size: 11px !important;
                padding: 7px 11px !important;
                margin-bottom: 14px !important;
            }}

            .hero-preview {{
                padding: 12px !important;
                border-radius: 24px !important;
            }}

            .preview-body {{
                padding: 16px !important;
                min-height: 190px !important;
            }}

            .preview-card {{
                padding: 14px !important;
                border-radius: 18px !important;
            }}

            .preview-bar {{
                height: 34px !important;
            }}

            .preview-btn {{
                height: 36px !important;
            }}

            .stat-row {{
                grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
                gap: 10px !important;
                margin-top: 12px !important;
            }}

            .stat-card {{
                padding: 14px !important;
                border-radius: 18px !important;
            }}

            .stat-number {{
                font-size: 23px !important;
            }}

            .stat-label {{
                font-size: 10.5px !important;
                line-height: 1.25 !important;
            }}

            .info-card,
            .feature-card,
            .category-card,
            .process-card,
            .faq-card {{
                padding: 17px !important;
                border-radius: 21px !important;
                margin-bottom: 8px !important;
            }}

            .info-card h3,
            .feature-card h3,
            .category-card h3,
            .process-card h3 {{
                font-size: 18px !important;
                line-height: 1.12 !important;
            }}

            .info-card p,
            .feature-card p,
            .category-card p,
            .process-card p,
            .faq-card p {{
                font-size: 13px !important;
                line-height: 1.45 !important;
            }}

            .final-cta {{
                padding: 22px !important;
                border-radius: 26px !important;
            }}

            div[data-testid="stVerticalBlockBorderWrapper"]:has(.product-card-hover-target) {{
                padding: 6px !important;
                border-radius: 22px !important;
                margin-bottom: 14px !important;
            }}

            div[data-testid="stVerticalBlockBorderWrapper"]:has(.product-card-hover-target):hover {{
                transform: translateY(-4px) scale(1.004) !important;
            }}

            .product-title {{
                font-size: 20px !important;
                line-height: 1.08 !important;
                margin-bottom: 7px !important;
            }}

            .product-category {{
                font-size: 10px !important;
                padding: 5px 9px !important;
                margin-bottom: 10px !important;
            }}

            .product-description {{
                font-size: 13px !important;
                line-height: 1.42 !important;
                min-height: unset !important;
            }}

            .product-image-placeholder,
            .product-image-link img {{
                height: 205px !important;
                border-radius: 20px !important;
                margin: 12px 0 !important;
            }}

            .price {{
                font-size: 25px !important;
                margin: 9px 0 !important;
            }}

            .stock-pill {{
                font-size: 11px !important;
                padding: 6px 9px !important;
                margin: 8px 0 !important;
            }}

            .color-dot {{
                width: 15px !important;
                height: 15px !important;
            }}

            .category-strip {{
                padding: 12px !important;
                border-radius: 21px !important;
                overflow: hidden !important;
            }}

            div[class*="st-key-cat_"] button {{
                min-height: 38px !important;
                font-size: 11px !important;
                padding: 7px 8px !important;
            }}

            .category-select-card {{
                padding: 12px !important;
                border-radius: 18px !important;
            }}

            div[data-testid="stWidgetLabel"] p,
            label,
            .quantity-label,
            .cart-qty-label {{
                font-size: 12px !important;
            }}

            input,
            textarea,
            div[data-baseweb="select"] > div,
            div[data-baseweb="input"],
            div[data-baseweb="base-input"],
            div[data-baseweb="textarea"] {{
                min-height: 40px !important;
                font-size: 13px !important;
                border-radius: 13px !important;
            }}

            .stButton > button {{
                min-height: 40px !important;
                font-size: 12px !important;
                padding: 8px 10px !important;
            }}

            .detail-shell {{
                padding: 16px !important;
                border-radius: 26px !important;
                margin-bottom: 16px !important;
            }}

            .detail-image-placeholder {{
                min-height: 255px !important;
                border-radius: 22px !important;
                padding: 18px !important;
            }}

            .detail-title {{
                font-size: clamp(34px, 12vw, 46px) !important;
                line-height: .96 !important;
                letter-spacing: -0.065em !important;
                margin-top: 8px !important;
            }}

            .detail-description {{
                font-size: 14px !important;
                line-height: 1.52 !important;
            }}

            .detail-meta-grid {{
                grid-template-columns: 1fr !important;
                gap: 9px !important;
            }}

            .detail-meta-card {{
                padding: 12px !important;
                border-radius: 16px !important;
            }}

            .detail-price {{
                font-size: 30px !important;
                margin: 10px 0 !important;
            }}

            .suggestion-title {{
                font-size: 26px !important;
                line-height: 1 !important;
            }}

            .st-key-carrito_flotante_streamlit {{
                right: 12px !important;
                bottom: 12px !important;
                width: calc(100vw - 24px) !important;
                max-width: none !important;
                z-index: 1000002 !important;
            }}

            .st-key-carrito_flotante_streamlit div[data-testid="stPopover"] button {{
                min-height: 54px !important;
                font-size: 12px !important;
                border-radius: 22px !important;
            }}

            div[data-testid="stPopoverBody"]:has(.cart-drawer-title) {{
                width: calc(100vw - 24px) !important;
                max-width: calc(100vw - 24px) !important;
                max-height: calc(100vh - 94px) !important;
                border-radius: 22px !important;
                padding: 14px !important;
                transform: translateX(0) !important;
            }}

            div[data-testid="stPopoverBody"] .cart-drawer-title {{
                font-size: 22px !important;
            }}

            div[data-testid="stPopoverBody"] .cart-drawer-subtitle {{
                font-size: 11px !important;
            }}

            div[data-testid="stPopoverBody"] .cart-mini-item {{
                padding: 12px !important;
                border-radius: 18px !important;
            }}

            div[data-testid="stPopoverBody"] .cart-mini-title {{
                font-size: 14px !important;
            }}

            div[data-testid="stPopoverBody"] .cart-mini-meta {{
                font-size: 11px !important;
            }}

            div[data-testid="stPopoverBody"] .cart-mini-price {{
                font-size: 15px !important;
            }}

            div[data-testid="stPopoverBody"] .cart-total-box {{
                font-size: 18px !important;
                padding: 12px 14px !important;
                border-radius: 17px !important;
            }}

            .whatsapp-link,
            .email-link {{
                padding: 12px 14px !important;
                font-size: 13px !important;
            }}

            .cart-empty-box {{
                padding: 15px !important;
                font-size: 13px !important;
                border-radius: 18px !important;
            }}

            .admin-shell {{
                padding: 18px !important;
                border-radius: 25px !important;
            }}

            .admin-notice {{
                font-size: 12px !important;
                padding: 12px !important;
                border-radius: 18px !important;
                overflow-wrap: anywhere !important;
            }}

            div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stTabs"] [role="tablist"] {{
                gap: 8px !important;
                padding: 8px !important;
                overflow-x: auto !important;
                flex-wrap: nowrap !important;
                white-space: nowrap !important;
            }}

            div[data-testid="stVerticalBlock"]:has(.admin-page-marker) div[data-testid="stTabs"] button[role="tab"] {{
                min-width: max-content !important;
                padding: 8px 13px !important;
                font-size: 12px !important;
            }}

            div[data-testid="stVerticalBlock"]:has(.admin-page-marker) form {{
                padding: 14px !important;
                border-radius: 20px !important;
            }}

            div[data-testid="stVerticalBlock"]:has(.admin-page-marker) [data-testid="stMetric"] {{
                padding: 12px !important;
                border-radius: 17px !important;
            }}

            div[data-testid="stVerticalBlock"]:has(.admin-page-marker) [data-testid="stMetric"] label {{
                font-size: 11px !important;
            }}

            div[data-testid="stVerticalBlock"]:has(.admin-page-marker) [data-testid="stMetricValue"] {{
                font-size: 22px !important;
            }}
        }}

        @media (max-width: 430px) {{
            .main .block-container {{
                padding-left: 10px !important;
                padding-right: 10px !important;
            }}

            .hero {{
                padding: 18px !important;
                border-radius: 22px !important;
            }}

            .hero-title {{
                font-size: clamp(34px, 14vw, 46px) !important;
            }}

            .hero-text {{
                font-size: 14px !important;
            }}

            .stat-row {{
                grid-template-columns: 1fr 1fr !important;
                gap: 8px !important;
            }}

            .product-image-placeholder,
            .product-image-link img {{
                height: 190px !important;
            }}

            .detail-title {{
                font-size: clamp(31px, 13vw, 42px) !important;
            }}

            div[class*="st-key-nav_"] button,
            div[class*="st-key-carrito_top"] button,
            .stButton > button {{
                font-size: 11px !important;
            }}

            .brand-name {{
                font-size: 17px !important;
            }}

            .brand-slogan {{
                font-size: 10.5px !important;
            }}
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# COMPONENTES
# ============================================================

def logo_html():
    logo_imagen = EMPRESA.get("logo_imagen", "").strip()
    logo_texto = EMPRESA.get("logo_texto", EMPRESA["nombre"][:1]).strip() or EMPRESA["nombre"][:1]

    if logo_imagen:
        contenido = f'<img src="{escape(logo_imagen)}" alt="Logo">'
    else:
        contenido = escape(logo_texto[:3])

    return f"""
    <div class="brand-wrap">
        <div class="logo-box">{contenido}</div>
        <div>
            <div class="brand-name">{escape(EMPRESA['nombre'])}</div>
            <div class="brand-slogan">{escape(EMPRESA['slogan'])}</div>
        </div>
    </div>
    """


def nav():
    cantidad = cantidad_carrito()
    texto_carrito = f"🧾 Cotización ({cantidad})" if cantidad else "🧾 Cotización"

    st.markdown('<div class="nav-shell">', unsafe_allow_html=True)
    logo_col, links_col = st.columns([2.5, 3.5])

    with logo_col:
        st.markdown(logo_html(), unsafe_allow_html=True)

    with links_col:
        c1, c2, c3, c4 = st.columns(4)

        c1.button(
            "🏠 Inicio",
            use_container_width=True,
            key="nav_inicio",
            on_click=ir_a_pagina,
            args=("Inicio",),
        )

        c2.button(
            "🛍️ Productos",
            use_container_width=True,
            key="nav_productos",
            on_click=ir_a_pagina,
            args=("Productos",),
        )

        c3.button(
            "📩 Contacto",
            use_container_width=True,
            key="nav_contacto",
            on_click=ir_a_pagina,
            args=("Contacto",),
        )

        with c4:
            if hasattr(st, "popover"):
                with st.popover(texto_carrito, use_container_width=True):
                    contenido_carrito(origen="top")
            else:
                st.button(texto_carrito, use_container_width=True, key="carrito_top_no_popover")

    st.markdown('</div>', unsafe_allow_html=True)


def mostrar_imagen_producto(producto):
    imagen = producto.get("imagen", "").strip()
    producto_id = producto.get("id", "")
    link = f"?producto={quote(producto_id)}"

    if imagen:
        if imagen.startswith("http://") or imagen.startswith("https://"):
            st.markdown(
                f"""
                <a class="product-image-link" href="{link}" target="_self">
                    <img src="{escape(imagen)}" alt="{escape(producto.get('nombre', 'Producto'))}">
                </a>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.image(imagen, use_container_width=True)
            st.button(
                "Abrir detalle",
                use_container_width=True,
                key=f"abrir_foto_{key_segura(producto_id)}",
                on_click=seleccionar_producto,
                args=(producto_id,),
            )
    else:
        st.markdown(
            f"""
            <a class="product-image-link" href="{link}" target="_self">
                <div class="product-image-placeholder">
                    Imagen de producto<br>
                    <small>Haz clic para ver el detalle</small>
                </div>
            </a>
            """,
            unsafe_allow_html=True,
        )


def selector_cantidad(key_base, maximo=99):
    safe_key = key_segura(key_base)
    qty_key = f"qty_{safe_key}"
    input_key = f"qty_manual_{safe_key}"

    maximo = max(0, int(maximo or 0))

    if maximo <= 0:
        st.markdown('<div class="stock-pill stock-out">No disponible para agregar</div>', unsafe_allow_html=True)
        return 0

    st.session_state.setdefault(qty_key, 1)
    st.session_state.setdefault(input_key, str(st.session_state[qty_key]))

    st.session_state[qty_key] = max(1, min(maximo, int(st.session_state.get(qty_key, 1))))
    st.session_state[input_key] = str(st.session_state[qty_key])

    st.markdown(f'<div class="quantity-label">Cantidad · máximo {maximo}</div>', unsafe_allow_html=True)

    menos, numero, mas = st.columns([0.7, 1.6, 0.7])

    menos.button(
        "−",
        key=f"qty_minus_{safe_key}",
        use_container_width=True,
        on_click=cambiar_cantidad_producto,
        args=(qty_key, input_key, -1),
    )

    numero.text_input(
        "Cantidad manual",
        key=input_key,
        label_visibility="collapsed",
        on_change=actualizar_cantidad_producto_manual,
        args=(input_key, qty_key),
    )

    mas.button(
        "+",
        key=f"qty_plus_{safe_key}",
        use_container_width=True,
        on_click=cambiar_cantidad_producto,
        args=(qty_key, input_key, 1),
    )

    return int(st.session_state[qty_key])


def tarjeta_producto(producto, contexto="productos"):
    key_base = f"{contexto}_{producto['id']}"
    colores = producto.get("colores") or [{"nombre": "Único", "hex": COLORES["principal"]}]
    with st.container(border=True):
        st.markdown(
            f"""
            <div class="product-card-hover-target"></div>
            <div class="product-title">{escape(producto['nombre'])}</div>
            <div class="product-category">{escape(producto['categoria'])}</div>
            <div class="product-description">{escape(producto['descripcion'])}</div>
            {stock_badge_html(producto)}
            """,
            unsafe_allow_html=True,
        )

        mostrar_imagen_producto(producto)

        st.button(
            "Ver detalle",
            use_container_width=True,
            key=f"detalle_{key_segura(key_base)}",
            on_click=seleccionar_producto,
            args=(producto["id"],),
        )

        opciones_colores = [color["nombre"] for color in colores]
        color_nombre = st.selectbox(
            "Color",
            opciones_colores,
            key=f"color_{key_segura(key_base)}",
        )

        color = next((c for c in colores if c["nombre"] == color_nombre), colores[0])

        st.markdown(
            f"""
            <span class="color-dot" style="background:{color['hex']};"></span>
            <strong>{escape(color['nombre'])}</strong>
            <p><strong>Medidas:</strong> {escape(producto.get('medidas', 'A definir'))}</p>
            <p><strong>Material:</strong> {escape(producto.get('material', 'A definir'))}</p>
            <div class="price">{precio(producto['precio'])}</div>
            """,
            unsafe_allow_html=True,
        )

        stock = stock_producto(producto)
        cantidad = selector_cantidad(key_base, maximo=stock)
        item_id = f"{producto['id']}_{color['nombre']}"

        if stock <= 0:
            st.button(
                "Sin stock",
                use_container_width=True,
                key=f"agregar_{key_segura(key_base)}",
                disabled=True,
            )
        else:
            st.button(
                "Agregar a cotización",
                use_container_width=True,
                key=f"agregar_{key_segura(key_base)}",
                on_click=agregar_carrito,
                args=(producto, color, cantidad),
            )

        if st.session_state.ultimo_agregado == item_id:
            st.markdown('<div class="success-box">Producto agregado a la cotización.</div>', unsafe_allow_html=True)


def grid_productos(productos, contexto):
    if not productos:
        st.markdown(
            """
            <div class="cart-empty-box">
                No se encontraron productos para esta búsqueda o categoría.
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    for bloque in range(0, len(productos), 3):
        columnas = st.columns(3)
        for indice, (columna, producto) in enumerate(zip(columnas, productos[bloque:bloque + 3])):
            with columna:
                tarjeta_producto(producto, contexto=f"{contexto}_{bloque}_{indice}")


def mostrar_galeria_producto(producto):
    imagenes = imagenes_producto(producto)

    if imagenes:
        st.image(imagenes[0], use_container_width=True)

        if len(imagenes) > 1:
            st.write("")
            columnas = st.columns(min(4, len(imagenes) - 1))
            for columna, imagen in zip(columnas, imagenes[1:5]):
                with columna:
                    st.image(imagen, use_container_width=True)
    else:
        st.markdown(
            """
            <div class="detail-image-placeholder">
                Foto grande del producto<br>
                <small>Agrega una URL en imagen o una lista en imagenes dentro de PRODUCTOS</small>
            </div>
            """,
            unsafe_allow_html=True,
        )


def pagina_producto_detalle():
    producto = obtener_producto(st.session_state.get("producto_activo"))

    if not producto:
        st.warning("No hay productos disponibles.")
        return

    colores = producto.get("colores") or [{"nombre": "Único", "hex": COLORES["principal"]}]

    st.button(
        "← Volver a productos",
        key="volver_productos_detalle",
        on_click=volver_a_productos,
    )

    st.markdown('<div class="detail-shell">', unsafe_allow_html=True)
    imagen_col, info_col = st.columns([1.08, .92])

    with imagen_col:
        mostrar_galeria_producto(producto)

    with info_col:
        st.markdown(
            f"""
            <div class="product-category">{escape(producto.get('categoria', 'Producto'))}</div>
            <div class="detail-title">{escape(producto.get('nombre', 'Producto'))}</div>
            <div class="detail-description">{escape(producto.get('descripcion', ''))}</div>
            <div class="detail-meta-grid">
                <div class="detail-meta-card">
                    <div class="detail-meta-label">Medidas</div>
                    <div class="detail-meta-value">{escape(producto.get('medidas', 'A definir'))}</div>
                </div>
                <div class="detail-meta-card">
                    <div class="detail-meta-label">Material</div>
                    <div class="detail-meta-value">{escape(producto.get('material', 'A definir'))}</div>
                </div>
            </div>
            <div class="detail-price">{precio(producto.get('precio', 0))}</div>
            {stock_badge_html(producto)}
            """,
            unsafe_allow_html=True,
        )

        opciones_colores = [color["nombre"] for color in colores]
        color_nombre = st.selectbox(
            "Color",
            opciones_colores,
            key=f"detalle_color_{key_segura(producto['id'])}",
        )

        color = next((c for c in colores if c["nombre"] == color_nombre), colores[0])

        st.markdown(
            f"""
            <span class="color-dot" style="background:{color['hex']};"></span>
            <strong>{escape(color['nombre'])}</strong>
            """,
            unsafe_allow_html=True,
        )

        stock = stock_producto(producto)
        cantidad = selector_cantidad(f"detalle_{producto['id']}", maximo=stock)
        item_id = f"{producto['id']}_{color['nombre']}"

        if stock <= 0:
            st.button(
                "Sin stock",
                use_container_width=True,
                key=f"detalle_agregar_{key_segura(producto['id'])}",
                disabled=True,
            )
        else:
            st.button(
                "Agregar a cotización",
                use_container_width=True,
                key=f"detalle_agregar_{key_segura(producto['id'])}",
                on_click=agregar_carrito,
                args=(producto, color, cantidad),
            )

        if st.session_state.ultimo_agregado == item_id:
            st.markdown('<div class="success-box">Producto agregado a la cotización.</div>', unsafe_allow_html=True)

        boton_whatsapp(f"Consultar por {producto['nombre']}", f"Hola, quiero consultar por {producto['nombre']} de {EMPRESA['nombre']}.")

    st.markdown('</div>', unsafe_allow_html=True)

    sugeridos = productos_sugeridos(producto, maximo=3)

    if sugeridos:
        st.markdown('<div class="suggestion-title">También te puede interesar</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-subtitle">Productos relacionados para seguir explorando el catálogo.</div>',
            unsafe_allow_html=True,
        )
        st.write("")
        grid_productos(sugeridos, f"sugeridos_{key_segura(producto['id'])}")


def contenido_carrito(origen="carrito"):
    st.markdown(
        """
        <div class="cart-drawer-title">Cotización</div>
        <div class="cart-drawer-subtitle">Edita cantidades y envía por WhatsApp</div>
        """,
        unsafe_allow_html=True,
    )

    if not st.session_state.carrito:
        st.markdown(
            """
            <div class="cart-empty-box">
                Tu cotización está vacía.<br>
                Agrega productos desde el catálogo.
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    for item in list(st.session_state.carrito):
        safe_item_key = key_segura(f"{origen}_{item['item_id']}")
        input_key = f"cart_qty_{safe_item_key}"

        st.session_state.setdefault(input_key, str(int(item["cantidad"])))

        st.markdown(
            f"""
            <div class="cart-mini-item">
                <div class="cart-mini-title">{escape(item['nombre'])}</div>
                <div class="cart-mini-meta">Color: {escape(item['color'])}</div>
                <div class="cart-mini-price">{precio(item['precio'] * item['cantidad'])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="cart-qty-label">Cantidad</div>', unsafe_allow_html=True)

        menos, campo, mas, eliminar = st.columns([0.75, 1.55, 0.75, 0.85])

        menos.button(
            "−",
            key=f"cart_menos_{safe_item_key}",
            use_container_width=True,
            on_click=cambiar_cantidad_item,
            args=(item["item_id"], -1),
        )

        campo.text_input(
            "Cantidad",
            key=input_key,
            label_visibility="collapsed",
            on_change=actualizar_cantidad_item_manual,
            args=(item["item_id"], input_key),
        )

        mas.button(
            "+",
            key=f"cart_mas_{safe_item_key}",
            use_container_width=True,
            on_click=cambiar_cantidad_item,
            args=(item["item_id"], 1),
        )

        eliminar.button(
            "🗑",
            key=f"cart_del_{safe_item_key}",
            use_container_width=True,
            on_click=eliminar_item_carrito,
            args=(item["item_id"],),
        )

    st.markdown(
        f'<div class="cart-total-box">Total: {precio(total_carrito())}</div>',
        unsafe_allow_html=True,
    )

    boton_whatsapp("Enviar cotización por WhatsApp")

    st.button(
        "Vaciar carrito",
        key=f"vaciar_carrito_{origen}",
        use_container_width=True,
        on_click=vaciar_carrito,
    )


def contenedor_streamlit(nombre_key):
    """Usa key cuando la versión de Streamlit lo permite; evita errores en versiones antiguas."""
    try:
        return st.container(key=nombre_key)
    except TypeError:
        return st.container()


def carrito_flotante_html():
    """Carrito flotante sin HTML crudo visible.

    Usa st.popover para abrir/cerrar sin recargar la página.
    Si el navegador/versión soporta el key del container, queda fijo abajo a la derecha.
    """
    cantidad = cantidad_carrito()
    total = precio(total_carrito())
    texto = f"🛒 Cotización ({cantidad}) · {total}" if cantidad else "🛒 Cotización"

    with contenedor_streamlit("carrito_flotante_streamlit"):
        if hasattr(st, "popover"):
            with st.popover(texto, use_container_width=True):
                contenido_carrito(origen="flotante")
        else:
            st.markdown(
                """
                <div class="cart-empty-box">
                    Actualiza Streamlit para usar el carrito flotante instantáneo.
                </div>
                """,
                unsafe_allow_html=True,
            )


# ============================================================
# SECCIONES
# ============================================================

def hero_inicio():
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-content">
                <div class="badge">Página de muestra personalizable</div>
                <div class="hero-title">{escape(EMPRESA['nombre'])}</div>
                <p class="hero-text">{escape(EMPRESA['descripcion'])}</p>
            </div>
            <div class="hero-preview">
                <div class="preview-window">
                    <div class="preview-bar">
                        <div class="preview-dot"></div>
                        <div class="preview-dot"></div>
                        <div class="preview-dot"></div>
                    </div>
                    <div class="preview-body">
                        <div class="preview-card">
                            <strong>Catálogo online</strong>
                            <div class="preview-line" style="width:80%;"></div>
                            <div class="preview-line" style="width:62%;"></div>
                            <div class="preview-btn"></div>
                        </div>
                        <div class="preview-card">
                            <strong>Carrito de cotización</strong>
                            <div class="preview-line" style="width:70%;"></div>
                            <div class="preview-line" style="width:45%;"></div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metricas_inicio():
    total_productos = len(PRODUCTOS)
    total_categorias = len(categorias_disponibles())

    st.markdown(
        f"""
        <div class="stat-row">
            <div class="stat-card">
                <div class="stat-number">{total_productos}</div>
                <div class="stat-label">Productos de muestra</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{total_categorias}</div>
                <div class="stat-label">Categorías disponibles</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">100%</div>
                <div class="stat-label">Responsive</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">WSP</div>
                <div class="stat-label">Cotización directa</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def seccion_beneficios():
    st.markdown('<div class="section-title">Qué incluye esta demo</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Una estructura lista para mostrar productos, ordenar categorías y convertir visitas en consultas por WhatsApp.</div>',
        unsafe_allow_html=True,
    )

    st.write("")
    columnas = st.columns(4)
    bloques = [
        ("Catálogo por categorías", "Los productos se organizan para que el cliente encuentre rápido lo que busca."),
        ("Carrito de cotización", "El cliente agrega productos, cambia cantidades y envía el pedido por WhatsApp."),
        ("Diseño adaptable", "Colores, textos, productos, botones y tarjetas se modifican desde el código."),
        ("Vista profesional", "Barra superior, logo, CTA, tarjetas y secciones pensadas para vender mejor."),
    ]

    for col, (titulo, texto) in zip(columnas, bloques):
        col.markdown(
            f'<div class="feature-card"><h3>{escape(titulo)}</h3><p>{escape(texto)}</p></div>',
            unsafe_allow_html=True,
        )


def seccion_categorias_inicio():
    st.markdown('<div class="section-title">Vista por categoría</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Muestra los grupos principales para que el catálogo se vea más ordenado y fácil de navegar.</div>',
        unsafe_allow_html=True,
    )

    st.write("")
    categorias = categorias_disponibles()
    columnas = st.columns(min(3, max(1, len(categorias))))

    for col, categoria in zip(columnas, categorias[:3]):
        cantidad = len([p for p in PRODUCTOS if p["categoria"] == categoria])
        col.markdown(
            f"""
            <div class="category-card">
                <h3>{escape(categoria)}</h3>
                <p>{cantidad} productos disponibles en esta categoría.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def seccion_como_funciona():
    st.markdown('<div class="section-title">Cómo funciona</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">La experiencia está pensada para que el cliente revise, agregue productos y consulte sin complicaciones.</div>',
        unsafe_allow_html=True,
    )

    st.write("")
    pasos = [
        ("1", "Elige productos", "El cliente revisa el catálogo y filtra por categoría."),
        ("2", "Agrega al carrito", "Selecciona color, cantidad y arma su cotización."),
        ("3", "Envía por WhatsApp", "El pedido llega ordenado con productos, cantidades y total."),
    ]

    columnas = st.columns(3)
    for col, (numero, titulo, texto) in zip(columnas, pasos):
        col.markdown(
            f"""
            <div class="process-card">
                <div class="badge">Paso {escape(numero)}</div>
                <h3>{escape(titulo)}</h3>
                <p>{escape(texto)}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def seccion_faq():
    st.markdown('<div class="section-title">Preguntas rápidas</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Resuelve dudas dentro de la misma página de muestra.</div>',
        unsafe_allow_html=True,
    )

    st.write("")
    faqs = [
        ("¿Se puede cambiar el estilo?", "Sí. Colores, textos, botones, secciones y productos se pueden adaptar al negocio."),
        ("¿Funciona en celular?", "Sí. La página está preparada para verse bien en computador y celular."),
        ("¿El carrito compra directo?", "Es un carrito de cotización. El cliente envía el pedido por WhatsApp."),
        ("¿Puedo poner mis imágenes?", "Sí. Solo debes agregar la URL o ruta de imagen dentro de cada producto."),
    ]

    columnas = st.columns(2)
    for indice, (pregunta, respuesta) in enumerate(faqs):
        with columnas[indice % 2]:
            st.markdown(
                f'<div class="faq-card"><h4>{escape(pregunta)}</h4><p>{escape(respuesta)}</p></div>',
                unsafe_allow_html=True,
            )


def cta_final():
    mensaje = f"Hola, quiero una página web como esta demo de {EMPRESA['nombre']}."
    st.markdown(
        """
        <div class="final-cta">
            <div class="section-title">¿Quieres una página como esta?</div>
            <div class="section-subtitle">
                Esta demo se puede adaptar a distintos rubros, colores, productos y estilos de marca.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    boton_whatsapp("Solicitar demo por WhatsApp", mensaje)


def selector_categorias_visual():
    categorias = ["Todas"] + categorias_disponibles()

    if st.session_state.get("categoria_activa") not in categorias:
        st.session_state.categoria_activa = "Todas"

    if st.session_state.get("categoria_lista") not in categorias:
        st.session_state.categoria_lista = st.session_state.categoria_activa

    st.markdown('<div class="category-strip">', unsafe_allow_html=True)
    columnas = st.columns(len(categorias))

    for col, categoria in zip(columnas, categorias):
        activa = st.session_state.categoria_activa == categoria
        etiqueta = f"● {categoria}" if activa else categoria
        col.button(
            etiqueta,
            use_container_width=True,
            key=f"cat_{key_segura(categoria)}",
            on_click=seleccionar_categoria,
            args=(categoria,),
        )

    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(
        """
        <div class="category-select-card">
            <div class="category-select-title">Lista de categorías</div>
            <div class="category-select-subtitle">También puedes elegir la categoría desde esta lista desplegable.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    indice_categoria = categorias.index(st.session_state.categoria_activa)
    st.selectbox(
        "Seleccionar categoría",
        categorias,
        index=indice_categoria,
        key="categoria_lista",
        on_change=seleccionar_categoria_desde_lista,
    )


# ============================================================
# PÁGINAS
# ============================================================

def pagina_inicio():
    hero_inicio()
    metricas_inicio()

    st.write("")
    cta1, cta2, cta3 = st.columns([1, 1, 2])
    cta1.button("Ver productos", use_container_width=True, key="home_productos", on_click=ir_a_pagina, args=("Productos",))
    cta2.button("Contacto", use_container_width=True, key="home_contacto", on_click=ir_a_pagina, args=("Contacto",))

    st.divider()
    seccion_beneficios()

    st.divider()
    seccion_categorias_inicio()

    st.divider()
    st.markdown('<div class="section-title">Productos destacados</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Una muestra rápida de productos principales para que la portada tenga más movimiento comercial.</div>',
        unsafe_allow_html=True,
    )
    st.write("")
    destacados = [producto for producto in PRODUCTOS if producto.get("destacado")]
    grid_productos(destacados[:3], "inicio_destacados")

    st.divider()
    seccion_como_funciona()

    st.divider()
    seccion_faq()

    cta_final()


def pagina_productos():
    st.markdown('<div class="section-title">Catálogo de productos</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Busca productos o selecciona una categoría. Esto deja el catálogo más ordenado y profesional.</div>',
        unsafe_allow_html=True,
    )

    st.write("")
    busqueda = st.text_input(
        "Buscar producto",
        placeholder="Nombre, categoría o material...",
        key="busqueda_productos",
    )

    selector_categorias_visual()

    categoria = st.session_state.categoria_activa
    lista = filtrar_productos(busqueda, categoria)

    st.caption(f"{len(lista)} producto(s) encontrados · Categoría: {categoria}")
    st.write("")
    grid_productos(lista, f"productos_{key_segura(categoria)}")


def pagina_contacto():
    st.markdown('<div class="section-title">Contacto</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Deja un mensaje preparado para WhatsApp o usa los datos de contacto de la empresa.</div>',
        unsafe_allow_html=True,
    )

    st.write("")
    c1, c2 = st.columns(2)

    with c1:
        st.markdown(
            f"""
            <div class="info-card">
                <h3>Datos de contacto</h3>
                <p><strong>Teléfono:</strong> {escape(EMPRESA['telefono_visible'])}</p>
                <p><strong>Correo:</strong> {escape(EMPRESA['correo'])}</p>
                <p><strong>Ubicación:</strong> {escape(EMPRESA['direccion'])}</p>
                <p><strong>Envíos:</strong> {escape(EMPRESA['envios'])}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        boton_whatsapp("Hablar por WhatsApp")
        boton_correo("Enviar correo")

    with c2:
        st.markdown(
            """
            <div class="info-card">
                <h3>Mensaje rápido</h3>
                <p>Completa los datos y se generará un enlace listo para WhatsApp.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        nombre = st.text_input("Nombre", key="contacto_nombre")
        contacto = st.text_input("Correo o teléfono", key="contacto_dato")
        mensaje = st.text_area("Mensaje", key="contacto_mensaje")

        texto = f"Hola, soy {nombre}.\nMi contacto es: {contacto}\n\n{mensaje}".strip()
        boton_whatsapp("Enviar mensaje preparado", texto)


# ============================================================
# APP
# ============================================================

iniciar_estado()

# Carga productos desde PostgreSQL si DATABASE_URL existe.
# Si la DB está vacía o falla, usa PRODUCTOS_DEMO para que la página no se caiga.
PRODUCTOS = cargar_productos_app()

aplicar_estilos()

if es_admin_desde_url():
    forzar_scroll_arriba("Admin")
    pagina_admin()
    st.stop()

leer_producto_desde_url()
nav()
carrito_flotante_html()

objetivo_scroll = st.session_state.pagina
if st.session_state.pagina == "Detalle":
    objetivo_scroll = f"Detalle_{st.session_state.get('producto_activo', '')}"

forzar_scroll_arriba(objetivo_scroll)

if st.session_state.pagina == "Productos":
    pagina_productos()
elif st.session_state.pagina == "Detalle":
    pagina_producto_detalle()
elif st.session_state.pagina == "Contacto":
    pagina_contacto()
else:
    pagina_inicio()
