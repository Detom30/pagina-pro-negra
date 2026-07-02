from html import escape
from urllib.parse import quote

import streamlit as st


# ============================================================
# CONFIGURACIÓN RÁPIDA
# Todo se cambia desde aquí, directo en el código.
# No hay admin, no hay base de datos y no hay archivos JSON.
# ============================================================

EMPRESA = {
    "nombre": "Ejemplos",
    "slogan": "Catálogo demo profesional listo para adaptar a cualquier negocio.",
    "descripcion": (
        "Página de muestra para presentar productos, recibir cotizaciones y enviar consultas "
        "por WhatsApp. Todo el contenido se cambia directamente en el archivo app.py."
    ),
    "telefono_visible": "+56 9 1234 5678",
    "whatsapp_numero": "56912345678",  # Sin +, sin espacios.
    "correo": "contacto@ejemplo.cl",
    "direccion": "Santiago, Chile",
    "envios": "Despachos y entregas coordinadas según disponibilidad.",
}

# Activa o desactiva el degradado general de la página.
USAR_DEGRADADO = True

# Colores principales del sitio.
COLORES = {
    # Fondo de la página. Estilo profesional suave, similar al anterior.
    "fondo_solido": "#F6FBF8",
    "fondo_degradado": "linear-gradient(135deg, #F6FBF8 0%, #EAF7EF 45%, #EAF3FF 100%)",

    # Textos
    "texto": "#0F172A",
    "texto_suave": "#475569",
    "texto_invertido": "#FFFFFF",

    # Marca y botones
    "principal": "#16A34A",
    "principal_hover": "#15803D",
    "secundario": "#0EA5E9",
    "whatsapp": "#22C55E",
    "danger": "#EF4444",

    # Tarjetas
    "tarjeta": "#FFFFFF",
    "tarjeta_suave": "#F8FAFC",
    "borde": "#D9E2EC",
    "sombra": "rgba(15, 23, 42, 0.12)",

    # Hero / portada
    "hero_degradado": "linear-gradient(135deg, #0F766E 0%, #16A34A 52%, #0EA5E9 100%)",
    "hero_texto": "#FFFFFF",
    "hero_texto_suave": "#ECFDF5",

    # Carrito flotante
    "carrito_fondo": "#FFFFFF",
    "carrito_texto": "#0F172A",
    "carrito_borde": "#BBF7D0",
}

# Colores de inputs, selectbox, number_input, textarea y dropdowns.
# Esta es la parte que debes tocar para cambiar lo que aparece oscuro en tu captura.
COLORES_FORMULARIO = {
    # Textos de los formularios
    "label": "#0F172A",
    "fondo": "#FFFFFF",
    "texto": "#0F172A",
    "placeholder": "#64748B",

    # Bordes y foco
    "borde": "#CBD5E1",
    "borde_focus": "#16A34A",
    "fondo_focus": "#FFFFFF",

    # Selectbox desplegable
    "dropdown_fondo": "#FFFFFF",
    "dropdown_texto": "#0F172A",
    "dropdown_hover": "#ECFDF5",
    "dropdown_seleccionado": "#BBF7D0",

    # Botones internos del number_input: los del - y +.
    # Cambia estos si quieres otro estilo para cantidad.
    "stepper_fondo": "#FFFFFF",
    "stepper_texto": "#0F172A",
    "stepper_borde": "#CBD5E1",
    "stepper_hover": "#ECFDF5",
}

# Configuración visual rápida.
ESTILO = {
    "radio": 26,
    "radio_boton": 999,
    "ancho_maximo": 1220,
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
        "imagen": "",  # Puedes poner una URL o ruta local, por ejemplo: imagenes/producto1.jpg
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
]

PAGINAS = ["Inicio", "Productos", "Contacto"]


# ============================================================
# CONFIGURACIÓN STREAMLIT
# ============================================================

st.set_page_config(
    page_title=EMPRESA["nombre"],
    page_icon="🛒",
    layout="wide",
)

try:
    st.set_option("client.toolbarMode", "minimal")
except Exception:
    pass


# ============================================================
# FUNCIONES BASE
# ============================================================

def precio(valor):
    return f"${int(valor):,.0f}".replace(",", ".")


def normalizar_texto(texto):
    return str(texto).lower().strip()


def key_segura(texto):
    """Convierte cualquier texto en una key segura para widgets de Streamlit."""
    return "".join(
        caracter if caracter.isalnum() else "_"
        for caracter in str(texto)
    )


def leer_cantidad_manual(valor, cantidad_actual=1):
    """Lee cantidades escritas manualmente y las limita entre 1 y 99."""
    try:
        numero = int(str(valor).strip())
        return max(1, min(99, numero))
    except Exception:
        return max(1, min(99, int(cantidad_actual)))


def iniciar_estado():
    st.session_state.setdefault("pagina", "Inicio")
    st.session_state.setdefault("carrito", [])
    st.session_state.setdefault("carrito_abierto", False)
    st.session_state.setdefault("ultimo_agregado", None)


def ir_a_pagina(pagina):
    """Cambia de página sin forzar un segundo rerun."""
    if pagina in PAGINAS:
        st.session_state.pagina = pagina



def cantidad_carrito():
    return sum(int(item["cantidad"]) for item in st.session_state.carrito)


def total_carrito():
    return sum(int(item["precio"]) * int(item["cantidad"]) for item in st.session_state.carrito)


def vaciar_carrito():
    st.session_state.carrito = []
    st.session_state.ultimo_agregado = None


def toggle_carrito():
    st.session_state.carrito_abierto = not st.session_state.carrito_abierto


def cerrar_carrito():
    st.session_state.carrito_abierto = False


def cambiar_cantidad_producto(qty_key, sync_key, delta):
    actual = int(st.session_state.get(qty_key, 1))
    st.session_state[qty_key] = max(1, min(99, actual + int(delta)))
    st.session_state[sync_key] = None


def actualizar_cantidad_producto_manual(input_key, qty_key, sync_key):
    actual = int(st.session_state.get(qty_key, 1))
    nueva = leer_cantidad_manual(st.session_state.get(input_key, actual), actual)
    st.session_state[qty_key] = nueva
    st.session_state[sync_key] = None


def buscar_item_carrito(item_id):
    for item in st.session_state.carrito:
        if item.get("item_id") == item_id:
            return item
    return None


def cambiar_cantidad_item(item_id, delta):
    item = buscar_item_carrito(item_id)

    if not item:
        return

    item["cantidad"] = int(item["cantidad"]) + int(delta)

    if item["cantidad"] <= 0:
        st.session_state.carrito.remove(item)
    else:
        safe_item_key = key_segura(item_id)
        st.session_state[f"cart_qty_sync_{safe_item_key}"] = None


def eliminar_item_carrito(item_id):
    item = buscar_item_carrito(item_id)

    if item:
        st.session_state.carrito.remove(item)


def actualizar_cantidad_item_manual(item_id, input_key, sync_key):
    item = buscar_item_carrito(item_id)

    if not item:
        return

    actual = int(item.get("cantidad", 1))
    item["cantidad"] = leer_cantidad_manual(st.session_state.get(input_key, actual), actual)
    st.session_state[sync_key] = None


def agregar_carrito(producto, color, cantidad):
    item_id = f"{producto['id']}_{color['nombre']}"
    cantidad = max(1, int(cantidad))

    for item in st.session_state.carrito:
        if item["item_id"] == item_id:
            item["cantidad"] += cantidad
            st.session_state.ultimo_agregado = item_id
            st.session_state.carrito_abierto = True
            return

    st.session_state.carrito.append(
        {
            "item_id": item_id,
            "nombre": producto["nombre"],
            "color": color["nombre"],
            "precio": int(producto["precio"]),
            "cantidad": cantidad,
        }
    )

    st.session_state.ultimo_agregado = item_id
    st.session_state.carrito_abierto = True


def link_whatsapp():
    if not st.session_state.carrito:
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


def boton_whatsapp(texto):
    st.markdown(
        f'<a class="whatsapp-link" href="{link_whatsapp()}" target="_blank">{escape(texto)}</a>',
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
            --principal: {COLORES['principal']};
            --principal-hover: {COLORES['principal_hover']};
            --tarjeta: {COLORES['tarjeta']};
            --borde: {COLORES['borde']};
            --radio: {int(ESTILO['radio'])}px;
        }}

        html {{
            scroll-behavior: smooth;
        }}

        .stApp {{
            background: var(--fondo);
            color: var(--texto);
        }}

        .main .block-container {{
            max-width: {int(ESTILO['ancho_maximo'])}px;
            padding-top: 1.4rem;
            padding-bottom: 7rem;
        }}

        h1, h2, h3, h4, h5, h6, p, span, div, label {{
            color: var(--texto);
        }}

        .topbar {{
            position: sticky;
            top: 0;
            z-index: 1000;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 18px;
            padding: 16px 18px;
            margin-bottom: 18px;
            border-radius: var(--radio);
            background: rgba(255, 255, 255, 0.76);
            border: 1px solid rgba(255, 255, 255, 0.85);
            box-shadow: 0 18px 45px {COLORES['sombra']};
            backdrop-filter: blur(18px);
        }}

        .brand-title {{
            font-size: 23px;
            font-weight: 950;
            letter-spacing: -0.04em;
            line-height: 1.05;
        }}

        .brand-subtitle {{
            color: var(--texto-suave);
            font-size: 12px;
            font-weight: 750;
            margin-top: 4px;
        }}

        .nav-buttons {{
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
            justify-content: flex-end;
        }}

        .hero {{
            min-height: 360px;
            padding: 38px;
            border-radius: 34px;
            background: {COLORES['hero_degradado']};
            border: 1px solid rgba(255,255,255,.5);
            box-shadow: 0 24px 70px rgba(124, 58, 237, .20);
            display: flex;
            align-items: center;
            overflow: hidden;
            position: relative;
        }}

        .hero::after {{
            content: "";
            position: absolute;
            width: 260px;
            height: 260px;
            right: -80px;
            top: -80px;
            border-radius: 999px;
            background: rgba(255,255,255,.22);
        }}

        .badge {{
            display: inline-flex;
            padding: 8px 14px;
            border-radius: 999px;
            background: rgba(255,255,255,.18);
            color: {COLORES['hero_texto']};
            font-size: 13px;
            font-weight: 950;
            margin-bottom: 18px;
            border: 1px solid rgba(255,255,255,.25);
        }}

        .hero-title {{
            color: {COLORES['hero_texto']};
            font-size: clamp(40px, 7vw, 74px);
            font-weight: 950;
            line-height: .92;
            letter-spacing: -0.07em;
            margin-bottom: 16px;
            max-width: 850px;
        }}

        .hero-text {{
            color: {COLORES['hero_texto_suave']};
            font-size: 18px;
            line-height: 1.65;
            max-width: 780px;
        }}

        .info-card, .product-card, .cart-panel-card {{
            background: rgba(255,255,255,.80);
            border: 1px solid rgba(255,255,255,.84);
            border-radius: var(--radio);
            box-shadow: 0 18px 45px {COLORES['sombra']};
        }}

        .info-card {{
            padding: 20px;
            height: 100%;
        }}

        .info-card p {{
            color: var(--texto-suave) !important;
            font-weight: 700;
        }}

        .product-card {{
            padding: 18px;
            height: 100%;
        }}

        .product-title {{
            font-size: 22px;
            font-weight: 950;
            line-height: 1.12;
            margin-bottom: 10px;
        }}

        .product-category {{
            color: {COLORES['principal']};
            font-size: 13px;
            font-weight: 950;
            margin-bottom: 12px;
        }}

        .product-description {{
            color: var(--texto-suave);
            line-height: 1.45;
            font-weight: 750;
            min-height: 66px;
        }}

        .product-image-placeholder {{
            height: {int(ESTILO['altura_imagen'])}px;
            border-radius: 22px;
            background:
                radial-gradient(circle at top right, rgba(124,58,237,.20), transparent 30%),
                radial-gradient(circle at bottom left, rgba(6,182,212,.20), transparent 30%),
                #F8FAFC;
            border: 1px dashed #CBD5E1;
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
            padding: 18px;
            color: var(--texto-suave);
            font-weight: 950;
            margin: 14px 0;
        }}

        .color-dot {{
            width: 17px;
            height: 17px;
            display: inline-block;
            border-radius: 999px;
            border: 1px solid rgba(17,24,39,.25);
            margin-right: 8px;
            vertical-align: middle;
        }}

        .price {{
            font-size: 27px;
            font-weight: 950;
            margin: 12px 0;
        }}

        .cart-mini-item {{
            padding: 12px;
            border-radius: 18px;
            border: 1px solid {COLORES['carrito_borde']};
            background: {COLORES['tarjeta_suave']};
            margin-bottom: 10px;
        }}

        .cart-mini-title {{
            font-weight: 950;
            font-size: 14px;
        }}

        .cart-mini-meta {{
            color: var(--texto-suave);
            font-size: 12px;
            font-weight: 760;
            margin-top: 3px;
        }}

        .cart-mini-price {{
            font-size: 15px;
            font-weight: 950;
            margin-top: 6px;
        }}

        .cart-empty-box {{
            padding: 18px;
            border-radius: 18px;
            border: 1px dashed {COLORES['carrito_borde']};
            background: {COLORES['tarjeta_suave']};
            text-align: center;
            color: var(--texto-suave);
            font-weight: 800;
        }}

        .whatsapp-link, .email-link {{
            display: block;
            width: 100%;
            text-align: center;
            padding: 13px 16px;
            border-radius: {int(ESTILO['radio_boton'])}px;
            font-weight: 950;
            text-decoration: none !important;
            color: white !important;
            margin: 8px 0;
            box-shadow: 0 12px 28px rgba(0,0,0,.16);
        }}

        .whatsapp-link {{
            background: linear-gradient(135deg, {COLORES['whatsapp']}, #16A34A);
        }}

        .email-link {{
            background: linear-gradient(135deg, {COLORES['principal']}, {COLORES['secundario']});
        }}

        /* BOTONES STREAMLIT */
        .stButton > button {{
            border: 0 !important;
            border-radius: {int(ESTILO['radio_boton'])}px !important;
            background: linear-gradient(135deg, {COLORES['principal']}, {COLORES['principal_hover']}) !important;
            color: {COLORES['texto_invertido']} !important;
            font-weight: 950 !important;
            box-shadow: 0 10px 24px rgba(22,163,74,.25) !important;
        }}

        .stButton > button * {{
            color: {COLORES['texto_invertido']} !important;
        }}

        .stButton > button:hover {{
            filter: brightness(1.07);
            transform: translateY(-1px);
        }}

        /* ============================================================
           INPUTS / SELECTBOX / TEXTAREA / NUMBER INPUT
           Cambia los colores en COLORES_FORMULARIO arriba.
           ============================================================ */

        div[data-testid="stWidgetLabel"] p,
        label,
        .stSelectbox label,
        .stTextInput label,
        .stTextArea label,
        .stNumberInput label {{
            color: {COLORES_FORMULARIO['label']} !important;
            font-weight: 850 !important;
        }}

        /* Inputs limpios: quita bordes negros/outline de navegador y BaseWeb */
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
        div[data-baseweb="textarea"]:focus-within,
        div[data-baseweb="input"] > div:focus-within,
        div[data-baseweb="base-input"] > div:focus-within,
        div[data-baseweb="textarea"] > div:focus-within {{
            background-color: {COLORES_FORMULARIO['fondo_focus']} !important;
            border: 1px solid {COLORES_FORMULARIO['borde_focus']} !important;
            outline: none !important;
            box-shadow: 0 0 0 3px {COLORES_FORMULARIO['borde_focus']}22 !important;
        }}

        input::placeholder,
        textarea::placeholder {{
            color: {COLORES_FORMULARIO['placeholder']} !important;
            opacity: 1 !important;
        }}

        /* TextInput y TextArea: fuerza borde suave sin negro */
        div[data-testid="stTextInput"] *,
        div[data-testid="stTextArea"] * {{
            outline-color: transparent !important;
        }}

        div[data-testid="stTextInput"] div[data-baseweb="input"],
        div[data-testid="stTextInput"] div[data-baseweb="base-input"],
        div[data-testid="stTextInput"] div[data-baseweb="input"] > div,
        div[data-testid="stTextInput"] div[data-baseweb="base-input"] > div,
        div[data-testid="stTextArea"] div[data-baseweb="textarea"],
        div[data-testid="stTextArea"] div[data-baseweb="base-input"],
        div[data-testid="stTextArea"] div[data-baseweb="textarea"] > div,
        div[data-testid="stTextArea"] div[data-baseweb="base-input"] > div {{
            border: 1px solid {COLORES_FORMULARIO['borde']} !important;
            outline: none !important;
            box-shadow: none !important;
            border-radius: 14px !important;
            background: {COLORES_FORMULARIO['fondo']} !important;
        }}

        div[data-testid="stTextInput"] input,
        div[data-testid="stTextArea"] textarea {{
            border: 0 !important;
            outline: 0 !important;
            box-shadow: none !important;
            background: transparent !important;
            color: {COLORES_FORMULARIO['texto']} !important;
        }}

        div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within,
        div[data-testid="stTextInput"] div[data-baseweb="base-input"]:focus-within,
        div[data-testid="stTextArea"] div[data-baseweb="textarea"]:focus-within,
        div[data-testid="stTextArea"] div[data-baseweb="base-input"]:focus-within {{
            border: 1px solid {COLORES_FORMULARIO['borde_focus']} !important;
            box-shadow: 0 0 0 3px {COLORES_FORMULARIO['borde_focus']}22 !important;
        }}


        /* NUMBER INPUT LIMPIO
           Esto elimina el fondo negro de los botones - y + de Cantidad. */
        div[data-testid="stNumberInput"] div[data-baseweb="input"] {{
            background: {COLORES_FORMULARIO['fondo']} !important;
            border: 1px solid {COLORES_FORMULARIO['borde']} !important;
            border-radius: 16px !important;
            overflow: hidden !important;
            box-shadow: none !important;
        }}

        div[data-testid="stNumberInput"] input {{
            background: {COLORES_FORMULARIO['fondo']} !important;
            color: {COLORES_FORMULARIO['texto']} !important;
            border: 0 !important;
            border-radius: 0 !important;
            box-shadow: none !important;
        }}

        div[data-testid="stNumberInput"] button,
        div[data-testid="stNumberInput"] button[kind],
        div[data-testid="stNumberInput"] div[role="button"] {{
            background: {COLORES_FORMULARIO['stepper_fondo']} !important;
            color: {COLORES_FORMULARIO['stepper_texto']} !important;
            border: 0 !important;
            border-left: 1px solid {COLORES_FORMULARIO['stepper_borde']} !important;
            border-radius: 0 !important;
            box-shadow: none !important;
        }}

        div[data-testid="stNumberInput"] button:hover,
        div[data-testid="stNumberInput"] div[role="button"]:hover {{
            background: {COLORES_FORMULARIO['stepper_hover']} !important;
        }}

        div[data-testid="stNumberInput"] button *,
        div[data-testid="stNumberInput"] button svg,
        div[data-testid="stNumberInput"] div[role="button"] *,
        div[data-testid="stNumberInput"] div[role="button"] svg {{
            color: {COLORES_FORMULARIO['stepper_texto']} !important;
            fill: {COLORES_FORMULARIO['stepper_texto']} !important;
            stroke: {COLORES_FORMULARIO['stepper_texto']} !important;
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
            color: {COLORES_FORMULARIO['dropdown_texto']} !important;
        }}

        li[aria-selected="true"],
        div[aria-selected="true"] {{
            background: {COLORES_FORMULARIO['dropdown_seleccionado']} !important;
            color: {COLORES_FORMULARIO['dropdown_texto']} !important;
        }}



        /* SELECTOR DE CANTIDAD PERSONALIZADO
           Reemplaza el number_input de Streamlit para eliminar el borde negro. */
        .quantity-label {{
            color: #0F172A !important;
            font-size: 14px;
            font-weight: 850;
            margin: 10px 0 6px 0;
        }}

        .quantity-display {{
            height: 42px;
            display: flex;
            align-items: center;
            justify-content: center;
            border: 1px solid #D9E2EC;
            border-radius: 14px;
            background: #FFFFFF;
            color: #0F172A !important;
            font-size: 15px;
            font-weight: 900;
            box-shadow: 0 8px 18px rgba(15, 23, 42, 0.06);
        }}

        div[class*="st-key-qty_minus_"] button,
        div[class*="st-key-qty_plus_"] button {{
            height: 42px !important;
            min-height: 42px !important;
            padding: 0 !important;
            border: 1px solid #D9E2EC !important;
            border-radius: 14px !important;
            background: #FFFFFF !important;
            color: #0F172A !important;
            box-shadow: 0 8px 18px rgba(15, 23, 42, 0.06) !important;
            font-size: 18px !important;
            font-weight: 950 !important;
        }}

        div[class*="st-key-qty_minus_"] button:hover,
        div[class*="st-key-qty_plus_"] button:hover {{
            background: #ECFDF5 !important;
            border-color: #16A34A !important;
            color: #14532D !important;
            transform: translateY(-1px);
        }}

        div[class*="st-key-qty_minus_"] button *,
        div[class*="st-key-qty_plus_"] button * {{
            color: inherit !important;
        }}

        /* BOTONES DEL CARRITO FLOTANTE */
        div[class*="st-key-menos_"] button,
        div[class*="st-key-mas_"] button,
        div[class*="st-key-eliminar_"] button {{
            height: 38px !important;
            min-height: 38px !important;
            padding: 0 !important;
            border-radius: 12px !important;
            box-shadow: none !important;
            font-size: 16px !important;
            font-weight: 950 !important;
        }}

        div[class*="st-key-menos_"] button,
        div[class*="st-key-mas_"] button {{
            background: #F0FDF4 !important;
            color: #14532D !important;
            border: 1px solid #BBF7D0 !important;
        }}

        div[class*="st-key-eliminar_"] button {{
            background: #FEF2F2 !important;
            color: #991B1B !important;
            border: 1px solid #FECACA !important;
        }}

        div[class*="st-key-vaciar_carrito"] button {{
            background: linear-gradient(135deg, #EF4444, #B91C1C) !important;
            color: #FFFFFF !important;
            box-shadow: 0 10px 24px rgba(239, 68, 68, .22) !important;
        }}



        /* AJUSTE FINAL DEL CARRITO: texto e inputs alineados */
        .cart-drawer-title {{
            font-size: 24px;
            font-weight: 950;
            line-height: 1.05;
            letter-spacing: -0.03em;
            margin-bottom: 4px;
        }}

        .cart-drawer-subtitle {{
            color: #475569 !important;
            font-size: 12px;
            font-weight: 800;
            margin-bottom: 12px;
        }}

        .cart-qty-label {{
            color: #0F172A !important;
            font-size: 12px;
            font-weight: 900;
            margin: 8px 0 5px 0;
        }}

        div[class*="st-key-cart_qty_"] div[data-baseweb="input"],
        div[class*="st-key-cart_qty_"] div[data-baseweb="base-input"] {{
            height: 38px !important;
            min-height: 38px !important;
            border: 1px solid #BBF7D0 !important;
            border-radius: 12px !important;
            background: #FFFFFF !important;
            box-shadow: none !important;
            overflow: hidden !important;
        }}

        div[class*="st-key-cart_qty_"] input {{
            height: 38px !important;
            min-height: 38px !important;
            text-align: center !important;
            font-weight: 950 !important;
            color: #0F172A !important;
            background: #FFFFFF !important;
            border: 0 !important;
            outline: none !important;
            box-shadow: none !important;
        }}

        div[class*="st-key-cart_qty_"] div[data-baseweb="input"]:focus-within,
        div[class*="st-key-cart_qty_"] div[data-baseweb="base-input"]:focus-within {{
            border-color: #16A34A !important;
            box-shadow: 0 0 0 3px rgba(22, 163, 74, 0.14) !important;
        }}

        .cart-total-box {{
            background: #F8FAFC;
            border: 1px solid #BBF7D0;
            border-radius: 18px;
            padding: 14px 16px;
            font-size: 22px;
            font-weight: 950;
            margin: 14px 0 10px 0;
            color: #0F172A !important;
        }}

        .st-key-cerrar_carrito_flotante button {{
            width: 42px !important;
            min-width: 42px !important;
            height: 42px !important;
            min-height: 42px !important;
            padding: 0 !important;
            border-radius: 999px !important;
            background: #16A34A !important;
            color: #FFFFFF !important;
            box-shadow: 0 10px 20px rgba(22, 163, 74, .24) !important;
        }}

        .st-key-cerrar_carrito_flotante button * {{
            color: #FFFFFF !important;
        }}

        /* CARRITO FLOTANTE */
        .st-key-abrir_carrito_flotante {{
            position: fixed;
            right: 24px;
            bottom: 24px;
            z-index: 1000002;
            width: 245px;
        }}

        .st-key-abrir_carrito_flotante button {{
            width: 100% !important;
            border-radius: 999px !important;
            padding: 14px 18px !important;
            font-size: 15px !important;
        }}

        .st-key-panel_carrito_flotante {{
            position: fixed;
            right: 24px;
            bottom: 92px;
            z-index: 1000001;
            width: min(410px, calc(100vw - 48px));
            max-height: min(680px, calc(100vh - 125px));
            overflow-y: auto;
        }}

        .st-key-panel_carrito_flotante > div {{
            background: {COLORES['carrito_fondo']}F5 !important;
            border: 1px solid {COLORES['carrito_borde']} !important;
            border-radius: 26px !important;
            box-shadow: 0 24px 70px rgba(0,0,0,.28) !important;
            backdrop-filter: blur(18px);
        }}

        @media (max-width: 700px) {{
            .topbar {{
                align-items: flex-start;
                flex-direction: column;
            }}

            .nav-buttons {{
                width: 100%;
                justify-content: flex-start;
            }}

            .hero {{
                padding: 26px;
                min-height: 320px;
            }}

            .st-key-abrir_carrito_flotante {{
                right: 14px;
                bottom: 14px;
                width: calc(100vw - 28px);
            }}

            .st-key-panel_carrito_flotante {{
                right: 14px;
                bottom: 82px;
                width: calc(100vw - 28px);
                max-height: calc(100vh - 108px);
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def aplicar_estilos_extra():
    """Ajustes finos del carrito y de los selectores de cantidad."""
    st.markdown(
        f"""
        <style>
        /* Selector de cantidad editable en productos */
        .quantity-label {{
            color: {COLORES_FORMULARIO['label']} !important;
            font-size: 14px;
            font-weight: 850;
            margin: 10px 0 6px 0;
        }}

        div[class*="st-key-qty_minus_"] button,
        div[class*="st-key-qty_plus_"] button {{
            height: 42px !important;
            min-height: 42px !important;
            padding: 0 !important;
            border: 1px solid #BBF7D0 !important;
            border-radius: 14px !important;
            background: #F0FDF4 !important;
            color: #14532D !important;
            box-shadow: 0 8px 18px rgba(15, 23, 42, 0.06) !important;
            font-size: 18px !important;
            font-weight: 950 !important;
        }}

        div[class*="st-key-qty_minus_"] button:hover,
        div[class*="st-key-qty_plus_"] button:hover {{
            background: #DCFCE7 !important;
            border-color: {COLORES['principal']} !important;
            transform: translateY(-1px);
        }}

        div[class*="st-key-qty_minus_"] button *,
        div[class*="st-key-qty_plus_"] button * {{
            color: #14532D !important;
        }}

        div[class*="st-key-qty_manual_"] div[data-baseweb="input"],
        div[class*="st-key-qty_manual_"] div[data-baseweb="base-input"] {{
            height: 42px !important;
            min-height: 42px !important;
            border: 1px solid #BBF7D0 !important;
            border-radius: 14px !important;
            background: #FFFFFF !important;
            box-shadow: 0 8px 18px rgba(15, 23, 42, 0.06) !important;
        }}

        div[class*="st-key-qty_manual_"] input {{
            text-align: center !important;
            font-size: 15px !important;
            font-weight: 950 !important;
            color: #0F172A !important;
            border: 0 !important;
            box-shadow: none !important;
            outline: none !important;
        }}

        div[class*="st-key-qty_manual_"] div[data-baseweb="input"]:focus-within,
        div[class*="st-key-qty_manual_"] div[data-baseweb="base-input"]:focus-within {{
            border-color: {COLORES['principal']} !important;
            box-shadow: 0 0 0 3px rgba(22, 163, 74, .16) !important;
        }}

        /* Carrito flotante profesional */
        .st-key-abrir_carrito_flotante {{
            position: fixed;
            right: 24px;
            bottom: 24px;
            z-index: 1000002;
            width: 245px;
        }}

        .st-key-abrir_carrito_flotante button {{
            width: 100% !important;
            border-radius: 999px !important;
            padding: 14px 18px !important;
            font-size: 15px !important;
        }}

        .st-key-panel_carrito_flotante {{
            position: fixed !important;
            right: 24px !important;
            bottom: 92px !important;
            z-index: 1000001 !important;
            width: min(420px, calc(100vw - 48px)) !important;
            max-height: min(720px, calc(100vh - 125px)) !important;
            overflow-y: auto !important;
            overflow-x: hidden !important;
            padding: 18px !important;
            border-radius: 28px !important;
            background: rgba(255, 255, 255, .98) !important;
            border: 1px solid {COLORES['carrito_borde']} !important;
            box-shadow: 0 28px 80px rgba(15, 23, 42, .34) !important;
            backdrop-filter: blur(18px) !important;
        }}

        .st-key-panel_carrito_flotante > div {{
            background: transparent !important;
            border: 0 !important;
            box-shadow: none !important;
            padding: 0 !important;
        }}

        .cart-drawer-title {{
            color: #0F172A !important;
            font-size: 25px;
            font-weight: 950;
            letter-spacing: -0.04em;
            line-height: 1;
            margin-bottom: 4px;
        }}

        .cart-drawer-subtitle {{
            color: #64748B !important;
            font-size: 12px;
            font-weight: 800;
            margin-bottom: 14px;
        }}

        .cart-mini-item {{
            padding: 14px !important;
            border-radius: 20px !important;
            border: 1px solid #BBF7D0 !important;
            background: linear-gradient(135deg, #FFFFFF, #F0FDF4) !important;
            margin: 12px 0 10px 0 !important;
            box-shadow: 0 12px 26px rgba(15, 23, 42, .08) !important;
        }}

        .cart-mini-title {{
            color: #0F172A !important;
            font-size: 15px !important;
            font-weight: 950 !important;
            line-height: 1.2 !important;
            margin-bottom: 5px !important;
        }}

        .cart-mini-meta {{
            color: #475569 !important;
            font-size: 12px !important;
            font-weight: 800 !important;
            margin-bottom: 7px !important;
        }}

        .cart-mini-price {{
            color: #0F172A !important;
            font-size: 17px !important;
            font-weight: 950 !important;
        }}

        .cart-qty-label {{
            color: #475569 !important;
            font-size: 12px;
            font-weight: 850;
            margin: 4px 0 6px 0;
        }}

        div[class*="st-key-cart_menos_"] button,
        div[class*="st-key-cart_mas_"] button,
        div[class*="st-key-cart_del_"] button,
        div[class*="st-key-cerrar_carrito_flotante"] button {{
            min-height: 38px !important;
            height: 38px !important;
            padding: 0 !important;
            border-radius: 12px !important;
            box-shadow: none !important;
            font-size: 16px !important;
            font-weight: 950 !important;
        }}

        div[class*="st-key-cart_menos_"] button,
        div[class*="st-key-cart_mas_"] button {{
            background: #F0FDF4 !important;
            color: #14532D !important;
            border: 1px solid #BBF7D0 !important;
        }}

        div[class*="st-key-cart_del_"] button {{
            background: #FEF2F2 !important;
            color: #991B1B !important;
            border: 1px solid #FECACA !important;
        }}

        div[class*="st-key-cerrar_carrito_flotante"] button {{
            background: #16A34A !important;
            color: #FFFFFF !important;
            border: 0 !important;
            border-radius: 999px !important;
        }}

        div[class*="st-key-cart_menos_"] button *,
        div[class*="st-key-cart_mas_"] button *,
        div[class*="st-key-cart_del_"] button *,
        div[class*="st-key-cerrar_carrito_flotante"] button * {{
            color: inherit !important;
        }}

        div[class*="st-key-cart_qty_"] div[data-baseweb="input"],
        div[class*="st-key-cart_qty_"] div[data-baseweb="base-input"] {{
            min-height: 38px !important;
            height: 38px !important;
            border: 1px solid #BBF7D0 !important;
            border-radius: 12px !important;
            background: #FFFFFF !important;
            box-shadow: none !important;
        }}

        div[class*="st-key-cart_qty_"] input {{
            text-align: center !important;
            color: #0F172A !important;
            font-size: 14px !important;
            font-weight: 950 !important;
            border: 0 !important;
            outline: none !important;
            box-shadow: none !important;
            background: transparent !important;
        }}

        div[class*="st-key-cart_qty_"] div[data-baseweb="input"]:focus-within,
        div[class*="st-key-cart_qty_"] div[data-baseweb="base-input"]:focus-within {{
            border-color: {COLORES['principal']} !important;
            box-shadow: 0 0 0 3px rgba(22, 163, 74, .16) !important;
        }}

        .cart-total-box {{
            margin-top: 12px;
            padding: 14px 16px;
            border-radius: 18px;
            background: #F0FDF4;
            border: 1px solid #BBF7D0;
            color: #0F172A !important;
            font-size: 20px;
            font-weight: 950;
        }}

        div[class*="st-key-vaciar_carrito"] button {{
            background: linear-gradient(135deg, #EF4444, #B91C1C) !important;
            color: #FFFFFF !important;
            box-shadow: 0 10px 24px rgba(239, 68, 68, .22) !important;
        }}

        @media (max-width: 700px) {{
            .st-key-abrir_carrito_flotante {{
                right: 14px;
                bottom: 14px;
                width: calc(100vw - 28px);
            }}

            .st-key-panel_carrito_flotante {{
                right: 14px !important;
                bottom: 82px !important;
                width: calc(100vw - 28px) !important;
                max-height: calc(100vh - 108px) !important;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# COMPONENTES VISUALES
# ============================================================

def nav():
    st.markdown(
        f"""
        <div class="topbar">
            <div>
                <div class="brand-title">{escape(EMPRESA['nombre'])}</div>
                <div class="brand-subtitle">{escape(EMPRESA['slogan'])}</div>
            </div>
            <div class="nav-buttons"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns([1, 1, 1, 3])

    c1.button(
        "Inicio",
        use_container_width=True,
        key="nav_inicio",
        on_click=ir_a_pagina,
        args=("Inicio",),
    )

    c2.button(
        "Productos",
        use_container_width=True,
        key="nav_productos",
        on_click=ir_a_pagina,
        args=("Productos",),
    )

    c3.button(
        "Contacto",
        use_container_width=True,
        key="nav_contacto",
        on_click=ir_a_pagina,
        args=("Contacto",),
    )


def mostrar_imagen_producto(producto):
    imagen = producto.get("imagen", "")

    if imagen:
        st.image(imagen, use_container_width=True)
    else:
        st.markdown(
            """
            <div class="product-image-placeholder">
                Imagen de producto<br>
                <small>Agrega una URL o ruta en PRODUCTOS</small>
            </div>
            """,
            unsafe_allow_html=True,
        )



def selector_cantidad(key_base):
    """Selector de cantidad rápido: usa callbacks para evitar reruns extra."""
    safe_key = key_segura(key_base)
    qty_key = f"qty_{safe_key}"
    input_key = f"qty_manual_{safe_key}"
    sync_key = f"qty_sync_{safe_key}"

    st.session_state.setdefault(qty_key, 1)

    if st.session_state.get(sync_key) != int(st.session_state[qty_key]):
        st.session_state[input_key] = str(int(st.session_state[qty_key]))
        st.session_state[sync_key] = int(st.session_state[qty_key])

    st.markdown('<div class="quantity-label">Cantidad</div>', unsafe_allow_html=True)

    menos, numero, mas = st.columns([0.7, 1.6, 0.7])

    menos.button(
        "−",
        key=f"qty_minus_{safe_key}",
        use_container_width=True,
        on_click=cambiar_cantidad_producto,
        args=(qty_key, sync_key, -1),
    )

    numero.text_input(
        "Cantidad manual",
        key=input_key,
        label_visibility="collapsed",
        on_change=actualizar_cantidad_producto_manual,
        args=(input_key, qty_key, sync_key),
    )

    mas.button(
        "+",
        key=f"qty_plus_{safe_key}",
        use_container_width=True,
        on_click=cambiar_cantidad_producto,
        args=(qty_key, sync_key, 1),
    )

    return int(st.session_state[qty_key])


def tarjeta_producto(producto, contexto="productos"):
    key_base = f"{contexto}_{producto['id']}"

    with st.container(border=False):
        st.markdown(
            f"""
            <div class="product-card">
                <div class="product-title">{escape(producto['nombre'])}</div>
                <div class="product-category">{escape(producto['categoria'])}</div>
                <div class="product-description">{escape(producto['descripcion'])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        opciones_colores = [color["nombre"] for color in producto.get("colores", [])]

        color_nombre = st.selectbox(
            "Color",
            opciones_colores,
            key=f"color_{key_base}",
        )

        color = next(
            (c for c in producto["colores"] if c["nombre"] == color_nombre),
            producto["colores"][0],
        )

        st.markdown(
            f"""
            <span class="color-dot" style="background:{color['hex']};"></span>
            <strong>{escape(color['nombre'])}</strong>
            """,
            unsafe_allow_html=True,
        )

        mostrar_imagen_producto(producto)

        st.markdown(
            f"""
            <p><strong>Medidas:</strong> {escape(producto['medidas'])}</p>
            <p><strong>Material:</strong> {escape(producto['material'])}</p>
            <div class="price">{precio(producto['precio'])}</div>
            """,
            unsafe_allow_html=True,
        )

        cantidad = selector_cantidad(key_base)

        item_id = f"{producto['id']}_{color['nombre']}"

        st.button(
            "Agregar a cotización",
            use_container_width=True,
            key=f"agregar_{key_base}",
            on_click=agregar_carrito,
            args=(producto, color, cantidad),
        )

        if st.session_state.ultimo_agregado == item_id:
            st.success("Producto agregado.")


def carrito_flotante():
    cantidad = cantidad_carrito()
    texto_boton = f"🛒 Cotización ({cantidad})" if cantidad else "🛒 Cotización"

    st.button(
        texto_boton,
        key="abrir_carrito_flotante",
        use_container_width=True,
        on_click=toggle_carrito,
    )

    if not st.session_state.carrito_abierto:
        return

    with st.container(border=False, key="panel_carrito_flotante"):
        encabezado, cerrar = st.columns([5, 1])

        encabezado.markdown(
            """
            <div class="cart-drawer-title">Cotización</div>
            <div class="cart-drawer-subtitle">Edita cantidades y envía por WhatsApp</div>
            """,
            unsafe_allow_html=True,
        )

        cerrar.button(
            "✕",
            key="cerrar_carrito_flotante",
            use_container_width=True,
            on_click=cerrar_carrito,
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
            safe_item_key = key_segura(item["item_id"])
            qty_key = f"cart_qty_{safe_item_key}"
            sync_key = f"cart_qty_sync_{safe_item_key}"

            if st.session_state.get(sync_key) != int(item["cantidad"]):
                st.session_state[qty_key] = str(int(item["cantidad"]))
                st.session_state[sync_key] = int(item["cantidad"])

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
                key=qty_key,
                label_visibility="collapsed",
                on_change=actualizar_cantidad_item_manual,
                args=(item["item_id"], qty_key, sync_key),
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
            key="vaciar_carrito",
            use_container_width=True,
            on_click=vaciar_carrito,
        )


# ============================================================
# PÁGINAS
# ============================================================

def pagina_inicio():
    st.markdown(
        f"""
        <div class="hero">
            <div>
                <div class="badge">Página de muestra</div>
                <div class="hero-title">{escape(EMPRESA['nombre'])}</div>
                <p class="hero-text">{escape(EMPRESA['descripcion'])}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    cta1, cta2, cta3 = st.columns([1, 1, 2])

    cta1.button(
        "Ver catálogo",
        use_container_width=True,
        key="home_catalogo",
        on_click=ir_a_pagina,
        args=("Productos",),
    )

    cta2.button(
        "Contacto",
        use_container_width=True,
        key="home_contacto",
        on_click=ir_a_pagina,
        args=("Contacto",),
    )

    st.divider()

    c1, c2, c3 = st.columns(3)
    bloques = [
        ("Diseño editable", "Colores, textos y productos se cambian directo en el código."),
        ("Cotización rápida", "El cliente agrega productos y envía el pedido por WhatsApp."),
        ("Sin base de datos", "Ideal para demos, catálogos simples y páginas rápidas."),
    ]

    for col, (titulo, texto) in zip([c1, c2, c3], bloques):
        col.markdown(
            f'<div class="info-card"><h3>{escape(titulo)}</h3><p>{escape(texto)}</p></div>',
            unsafe_allow_html=True,
        )

    st.divider()
    st.subheader("Productos destacados")

    destacados = [producto for producto in PRODUCTOS if producto.get("destacado")]

    for bloque in range(0, len(destacados), 3):
        columnas = st.columns(3)
        for indice, (columna, producto) in enumerate(zip(columnas, destacados[bloque:bloque + 3])):
            with columna:
                tarjeta_producto(producto, contexto=f"inicio_{bloque}_{indice}")


def pagina_productos():
    st.title("Catálogo de productos")

    categorias = sorted({producto["categoria"] for producto in PRODUCTOS})
    c1, c2 = st.columns([2, 1])

    busqueda = c1.text_input(
        "Buscar producto",
        placeholder="Nombre, categoría o material...",
        key="busqueda_productos",
    )

    categoria = c2.selectbox(
        "Categoría",
        ["Todas"] + categorias,
        key="categoria_productos",
    )

    lista = PRODUCTOS

    if busqueda.strip():
        texto = normalizar_texto(busqueda)
        lista = [
            producto for producto in lista
            if texto in normalizar_texto(
                f"{producto['nombre']} {producto['categoria']} {producto['descripcion']} {producto['material']}"
            )
        ]

    if categoria != "Todas":
        lista = [producto for producto in lista if producto["categoria"] == categoria]

    if not lista:
        st.warning("No se encontraron productos.")
        return

    for bloque in range(0, len(lista), 3):
        columnas = st.columns(3)
        for indice, (columna, producto) in enumerate(zip(columnas, lista[bloque:bloque + 3])):
            with columna:
                tarjeta_producto(producto, contexto=f"productos_{bloque}_{indice}")


def pagina_contacto():
    st.title("Contacto")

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
        st.subheader("Mensaje rápido")
        nombre = st.text_input("Nombre", key="contacto_nombre")
        contacto = st.text_input("Correo o teléfono", key="contacto_dato")
        mensaje = st.text_area("Mensaje", key="contacto_mensaje")

        if st.button("Preparar mensaje por WhatsApp", use_container_width=True):
            texto = f"Hola, soy {nombre}.\nMi contacto es: {contacto}\n\n{mensaje}"
            url = f"https://wa.me/{EMPRESA['whatsapp_numero']}?text={quote(texto)}"
            st.markdown(
                f'<a class="whatsapp-link" href="{url}" target="_blank">Enviar mensaje preparado</a>',
                unsafe_allow_html=True,
            )


# ============================================================
# APP
# ============================================================

iniciar_estado()
aplicar_estilos()
aplicar_estilos_extra()
nav()
carrito_flotante()

if st.session_state.pagina == "Productos":
    pagina_productos()
elif st.session_state.pagina == "Contacto":
    pagina_contacto()
else:
    pagina_inicio()
