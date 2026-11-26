"""Chat cliente de demostración. UI inspirada en mensajería; reutiliza n8n y Ollama.

No modifica el backend ni las Data Tables. El webhook se consulta del lado de Python.
"""

from __future__ import annotations

import base64
import html
import hmac
import io
import os
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

import qrcode
import streamlit as st

from demo_backend import ErrorChat, enviar_a_n8n
from persistencia_chat import (
    agregar_mensaje,
    cargar_o_crear_conversacion,
    id_nuevo,
    id_valido,
)


st.set_page_config(
    page_title="Asistente de Posventa | Demo de clientes",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

WEBHOOK = os.getenv("CHAT_DEMO_WEBHOOK_URL", "").strip()
URL_PUBLICA = os.getenv("CHAT_DEMO_PUBLIC_URL", "").strip().rstrip("/")
CODIGO_ACCESO = os.getenv("CHAT_DEMO_ACCESS_CODE", "").strip()
LIMITE_MENSAJES = 120
ASSET_FONDO = Path(__file__).resolve().parent / "assets" / "fondo_chat.webp"
ASSET_AVATAR = Path(__file__).resolve().parent / "assets" / "avatar_asistente.png"
ASSET_ENVIAR = Path(__file__).resolve().parent / "assets" / "icono_enviar.png"
ESTADO_CORTO = "Demo disponible" if WEBHOOK else "Falta configuración"
ESTADO_PASTILLA = "● Demo activa" if WEBHOOK else "○ Sin conexión"


def hora_actual() -> str:
    return datetime.now().strftime("%I:%M %p").lstrip("0").lower()


def convertir_texto(texto: str) -> str:
    """Convierte texto plano seguro en HTML simple y formato de énfasis WhatsApp."""
    salida = html.escape(str(texto), quote=True)
    salida = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", salida, flags=re.S)
    salida = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<strong>\1</strong>", salida)
    return salida.replace("\n", "<br>")


# Mini tarjeta de seguimiento: únicamente muestra lo que la respuesta ya afirma.
# No consulta ni modifica la base de datos y no fabrica radicados ni estados.
ESTADOS_VISIBLES = ("Reportado", "En proceso", "Inspección", "Ejecución", "Cerrado")
PATRON_ESTADO = re.compile(
    r"(?:estado\s+inicial\s+es|se\s+encuentra\s+en\s+estado|"
    r"tiene\s+el\s+estado|estado\s+actual\s+(?:es|:)|estado\s*:)\s*"
    r"(Reportado|En\s+proceso|En\s+gestión|Inspección|Ejecución|Cerrado|Generado)\b",
    re.IGNORECASE,
)


def detectar_tarjeta(texto: str) -> dict[str, str] | None:
    """Reconoce confirmaciones explícitas de registro/consulta en la salida del agente."""
    limpio = re.sub(r"[*_`]", "", str(texto))
    radicado = re.search(r"\bJM-\d{3,8}\b", limpio, re.IGNORECASE)
    estado = PATRON_ESTADO.search(limpio)
    if not radicado or not estado:
        return None
    if re.search(r"no\s+se\s+(?:encontró|encontro)|no\s+fue\s+posible|error\s+al\s+registrar", limpio, re.IGNORECASE):
        return None
    registro = bool(re.search(r"(?:\bsolicitud\s+(?:(?:fue|ha\s+sido|quedó)\s+)?registrad[ao]\b|\bsolicitud\s+quedó\s+radicad[ao]\b|\bse\s+registró\s+(?:tu|la)\s+solicitud\b)", limpio, re.IGNORECASE))
    consulta = bool(re.search(r"\b(?:se\s+encuentra\s+en\s+estado|tiene\s+el\s+estado|estado\s+actual)\b", limpio, re.IGNORECASE))
    if not (registro or consulta):
        return None
    estado_encontrado = estado.group(1)
    estado_visible = next((x for x in ESTADOS_VISIBLES if x.casefold() == estado_encontrado.casefold()), estado_encontrado.capitalize())
    return {"tipo": "registro" if registro else "consulta", "radicado": radicado.group().upper(), "estado": estado_visible}


def html_tarjeta(texto: str) -> str:
    datos = detectar_tarjeta(texto)
    if not datos:
        return ""
    titulo = "Solicitud registrada" if datos["tipo"] == "registro" else "Estado de la solicitud"
    icono = "✓" if datos["tipo"] == "registro" else "◷"
    # El avance corresponde solo al estado devuelto por la respuesta, no predice plazos.
    escalones = {"Reportado": 1, "En proceso": 2, "Inspección": 3, "Ejecución": 4, "Cerrado": 5}
    etapa = escalones.get(datos["estado"], 0)
    indicador = "".join(f'<span class="{"on" if i <= etapa else ""}"></span>' for i in range(1, 6)) if etapa else ""
    return (
        '<div class="wa-case-card" role="group" aria-label="Resumen de solicitud de prueba">'
        f'<div class="wa-case-caption"><span class="wa-case-icon">{icono}</span>{titulo}</div>'
        f'<div class="wa-case-id">{html.escape(datos["radicado"])}</div>'
        '<div class="wa-case-status"><span>Estado del caso</span>'
        f'<strong>{html.escape(datos["estado"])}</strong></div>'
        + (f'<div class="wa-case-track" aria-hidden="true">{indicador}</div>' if indicador else '')
        + '<div class="wa-case-note">Información del sistema académico de prueba.</div>'
        '</div>'
    )


SALUDO_INICIAL = (
    "¡Hola! Soy el asistente virtual de prueba para la atención de posventa. "
    "Puedo ayudarte a reportar un problema o consultar una solicitud existente. "
    "¿En qué puedo ayudarte?"
)


def activar_sesion(session_id: str) -> None:
    """Recupera el historial existente sin generar un ID nuevo al recargar."""
    st.session_state["demo_session_id"] = session_id
    st.session_state["demo_pendiente"] = None
    st.session_state["demo_mensajes"] = cargar_o_crear_conversacion(
        session_id, SALUDO_INICIAL, hora_actual()
    )


def iniciar_chat() -> None:
    """Crea una sesión nueva cuando el usuario pulsa Nueva conversación."""
    nuevo_id = id_nuevo()
    st.query_params["sesion"] = nuevo_id
    activar_sesion(nuevo_id)


# El ID aleatorio queda en la URL del navegador y sobrevive a F5/recargas.
# El QR público sigue utilizando URL_PUBLICA (sin parámetro de sesión).
sesion_url = st.query_params.get("sesion", "")
if not isinstance(sesion_url, str) or not id_valido(sesion_url):
    sesion_url = id_nuevo()
    st.query_params["sesion"] = sesion_url
if st.session_state.get("demo_session_id") != sesion_url or "demo_mensajes" not in st.session_state:
    activar_sesion(sesion_url)

if ASSET_FONDO.exists():
    fondo_css = "data:image/webp;base64," + base64.b64encode(ASSET_FONDO.read_bytes()).decode("ascii")
else:
    fondo_css = "none"

if ASSET_ENVIAR.exists():
    icono_enviar_css = "data:image/png;base64," + base64.b64encode(ASSET_ENVIAR.read_bytes()).decode("ascii")
else:
    icono_enviar_css = "none"

# Los widgets Streamlit se ubican dentro de columnas y contenedores con clave:
# el input no queda en una franja fija y separada del chat.
st.html("""
<style>
:root {
  --wa-green: #008069;
  --wa-accent: #00a884;
  --wa-deep: #005c4b;
  --wa-mint: #d9fdd3;
  --wa-ink: #111b21;
  --wa-sub: #667781;
  --wa-chrome: #f0f2f5;
  --wa-bg: #efeae2;
}
html, body, .stApp {color-scheme: light !important;}
.stApp, [data-testid="stAppViewContainer"] {
  background: linear-gradient(to bottom, #00a884 0 108px, #e5e9eb 108px 100%) !important;
  color: var(--wa-ink) !important;
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif !important;
}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stHeader"], [data-testid="stSidebar"], .stDeployButton {display:none!important;}
[data-testid="stMainBlockContainer"] {
  max-width: 1420px !important;
  padding: 13px 22px 18px !important;
}
[data-testid="stMain"] {overflow-y: auto !important;}
[data-testid="stMainBlockContainer"] > div {gap: .5rem !important;}
.wa-topmark {font-size:12px; font-weight:650; letter-spacing:.09em; color:white;
  padding-top:7px; line-height:2.15;}
.wa-topmark span {font-weight:400; opacity:.88; letter-spacing:0; margin-left:9px;}
.st-key-wa_topcontrols {padding: 0;}
.st-key-wa_topcontrols [data-testid="stButton"] button,
.st-key-wa_topcontrols [data-testid="stPopover"] button {
  min-height: 35px !important; background:#fff !important;
  border:1px solid #dce8e3 !important; box-shadow:0 1px 6px #003a2f16 !important;
  color:#005c4b !important; border-radius:9px !important;
  font-size:13px !important; font-weight:600 !important;
}
.st-key-wa_topcontrols [data-testid="stButton"] button:hover,
.st-key-wa_topcontrols [data-testid="stPopover"] button:hover {background:#e9fff5!important;}
.st-key-wa_layout {background:white; border-radius:11px; overflow:hidden;
  box-shadow:0 9px 35px #183a3240; border:1px solid #d6dedc;}
.st-key-wa_layout > div [data-testid="stHorizontalBlock"] {gap:0!important; align-items:stretch!important;}
.st-key-wa_layout [data-testid="stColumn"] {padding:0!important;}
.st-key-wa_sidebar {border-right:1px solid #d6dce0;background:#fff;}
.st-key-wa_chat_pane {background:var(--wa-bg)!important;}
.st-key-wa_chat_pane > div [data-testid="stVerticalBlock"] {gap:0!important;}
.wa-aside {height:calc(100dvh - 117px); min-height:480px; background:white;
  display:flex; flex-direction:column; overflow:hidden;}
.wa-aside-bar {height:70px; flex-shrink:0; padding:0 20px; background:var(--wa-chrome);
  display:flex; align-items:center; justify-content:space-between; border-bottom:1px solid #e5e8eb;}
.wa-aside-title {font-size:20px; font-weight:700; letter-spacing:-.035em;}
.wa-aside-status {font-size:11px; color:#628078; display:flex; align-items:center; gap:5px;}
.wa-status-dot {width:8px; height:8px; background:#3aba78; border-radius:100%; display:inline-block;}
.wa-aside-search {margin:14px 12px 12px; background:#f0f2f5; border-radius:9px;
  padding:12px 14px; color:#68777e;font-size:13px; display:flex;align-items:center;gap:10px;}
.wa-side-row {background:#e9f5f1; border-left:4px solid #00a884; display:flex;
  gap:12px;align-items:center;padding:14px 16px;}
.wa-aside-bot {margin-top:auto; border-top:1px solid #eef0f2;padding:20px 18px;
  color:#667781;font-size:12px;line-height:1.55;}
.wa-aside-bot strong {color:#334f48;display:block;margin-bottom:7px;}
.wa-avatar {width:45px;height:45px;border-radius:50%; display:grid;place-items:center;
  flex-shrink:0;background:#d8f0e5;color:#006653;overflow:hidden;}
.wa-avatar img {display:block;width:100%;height:100%;object-fit:cover;border-radius:50%;}
.wa-avatar svg {width:24px;height:24px;}
.wa-side-name {font-size:14px;color:#182a28;font-weight:670;}
.wa-side-last {font-size:12px;color:#68787c;margin-top:3px;}
.wa-side-time {color:#7f9090;font-size:11px;margin-left:auto;white-space:nowrap;align-self:flex-start;}
.wa-window-head {height:70px; display:flex;gap:11px;align-items:center;
  padding:0 21px; background:#f0f2f5;border-bottom:1px solid #d7dfdf;}
.wa-window-head .wa-title {font-weight:700;font-size:16px;letter-spacing:-.02em;color:#111b21;}
.wa-window-head .wa-subtitle {font-size:12px;color:#68777c;margin-top:3px;}
.wa-head-pill {margin-left:auto;color:#006a56;background:#d8f3e9;
  border:1px solid #bee5d3; padding:6px 10px; border-radius:17px;
  font-size:11px;font-weight:700;white-space:nowrap;}
.wa-chatnotice {padding:9px 18px; color:#6c6252; background:#fff3cc;
  font-size:11.5px; text-align:center; border-bottom:1px solid #ede4ca;}
.wa-thread {height:calc(100dvh - 276px); min-height:320px; overflow-y:auto;
  padding:21px 38px 22px; display:flex;flex-direction:column-reverse;gap:9px;
  background:#efeae2; background-image:linear-gradient(#efeae217,#efeae217),url("__FONDO__");
  background-size:auto, 380px auto; background-repeat:repeat; scrollbar-color:#a6b1ad7f transparent;}
.wa-day {align-self:center; padding:5px 11px;border-radius:8px;
  background:#fffdf7db;color:#78827e;font-size:11px;box-shadow:0 1px 2px #00000013;}
.wa-row {width:100%;display:flex;}
.wa-row.user {justify-content:flex-end;}
.wa-row.assistant {justify-content:flex-start;}
.wa-bubble {position:relative;display:inline-block;max-width:min(75%, 650px); min-width:115px;
  background:white;color:#203038;border-radius:8px;
  box-shadow:0 1px 2px #0000001a; padding:8px 11px 6px;
  overflow-wrap:anywhere;font-size:14px;line-height:1.55;}
.wa-row.user .wa-bubble {background:#d9fdd3;border-top-right-radius:2px;}
.wa-row.assistant .wa-bubble {border-top-left-radius:2px;}
.wa-row.user .wa-bubble::before, .wa-row.assistant .wa-bubble::before {
  content:"";position:absolute;top:0;width:0;height:0;border-top:10px solid;
}
.wa-row.user .wa-bubble::before {right:-7px;border-top-color:#d9fdd3;border-right:8px solid transparent;}
.wa-row.assistant .wa-bubble::before {left:-7px;border-top-color:white;border-left:8px solid transparent;}
.wa-meta {text-align:right; font-size:10px;color:#86948c;margin-top:4px;line-height:1.15;white-space:nowrap;}
.wa-ticks {color:#53a7bf;letter-spacing:-.14em;font-weight:700;margin-left:5px;font-size:13px;}
.st-key-wa_chat_pane [data-testid="stChatInput"] {
  margin:0 !important; border-radius:0!important; background:#f0f2f5!important;
  border:0!important; border-top:1px solid #dfe4e5!important; padding:12px 19px!important;
  box-shadow:none!important; min-height:75px!important;
}
.st-key-wa_chat_pane [data-testid="stChatInput"] > div,
.st-key-wa_chat_pane [data-testid="stChatInput"] [data-baseweb="textarea"] {
  background:white!important;border:1px solid #d9e1e1!important;
  border-radius:10px!important;box-shadow:none!important;color:#23342e!important;
}
.st-key-wa_chat_pane [data-testid="stChatInput"] textarea {
  color:#1f2930!important; background:white!important;caret-color:#008069!important;
  font-size:14px!important;}
/* Mientras haya texto, el botón original sigue haciendo el envío.
   Solo se modifica su aspecto; no se coloca encima ningún botón decorativo. */
.st-key-wa_chat_pane [data-testid="stChatInput"] button:not(:disabled),
.st-key-wa_chat_pane [data-testid="stChatInputSubmitButton"]:not(:disabled) {
  background-color:transparent!important;
  background-image:url("__ENVIAR__")!important;
  background-size:40px 40px!important;
  background-position:center!important;
  background-repeat:no-repeat!important;
  border:0!important; border-radius:50%!important;
  width:44px!important; height:44px!important;
  padding:2px!important;
  color:transparent!important;
  box-shadow:none!important;
  cursor:pointer!important;
}
.st-key-wa_chat_pane [data-testid="stChatInput"] button:not(:disabled) svg,
.st-key-wa_chat_pane [data-testid="stChatInputSubmitButton"]:not(:disabled) svg {
  visibility:hidden!important;
}
.st-key-wa_chat_pane [data-testid="stChatInput"] button:disabled {
  color:#008069!important; /* Sin texto: mantener el icono original atenuado */
}
/* Tarjeta resumida para respuestas de registro y consulta de radicados */
.wa-case-card {
  margin:10px 1px 5px; padding:12px 13px; max-width:345px;
  border:1px solid #cbdcd5; border-left:3px solid #008069;
  border-radius:10px; background:#f6fffa; color:#1a3430;
}
.wa-case-caption {display:flex;align-items:center;gap:8px;font-size:11px;
  color:#446d61;font-weight:680;letter-spacing:.018em;}
.wa-case-icon {width:24px;height:24px;background:#d6f0e4;color:#00735d;
  display:inline-grid;place-items:center;border-radius:50%;font-size:14px;font-weight:750;}
.wa-case-id {font-size:21px;letter-spacing:.025em;font-weight:750;margin:7px 0 9px;
  color:#123c32;line-height:1.2;}
.wa-case-status {display:flex;gap:8px;align-items:center;justify-content:space-between;
  font-size:11px;color:#6b7f78;}
.wa-case-status strong {background:#ddf2e6;color:#075c47;border-radius:7px;
  padding:4px 7px;font-size:11px;white-space:nowrap;}
.wa-case-track {display:grid;grid-template-columns:repeat(5,1fr);gap:5px;margin-top:11px;}
.wa-case-track span {height:5px;border-radius:8px;background:#d9e5df;}
.wa-case-track span.on {background:#008069;}
.wa-case-note {font-size:10px;color:#738780;margin-top:8px;}
@media (max-width:850px) {
  .wa-case-card {max-width:100%;padding:10px;}
  .wa-case-id {font-size:19px;}
}
.wa-typing-row .wa-bubble {color:#62766e; padding:10px 14px;}
.wa-typing-dot {display:inline-block;width:6px;height:6px;border-radius:50%;
  background:#6d887e;margin-left:4px;animation:wa-bounce 1.1s ease-in-out infinite;}
.wa-typing-dot:nth-child(2){animation-delay:.15s;}
.wa-typing-dot:nth-child(3){animation-delay:.3s;}
@keyframes wa-bounce {0%,60%,100%{opacity:.35;transform:translateY(0)}
  30%{opacity:1;transform:translateY(-3px)}}
.wa-disabled-caption {text-align:center;font-size:11px;color:#667781;padding:4px 0;}
@media (max-width: 850px) {
  [data-testid="stMainBlockContainer"]{padding:0!important;}
  .wa-topmark {display:none;}
  .st-key-wa_topcontrols {padding:5px 8px; background:#e7efeb;}
  .st-key-wa_layout{border:0;border-radius:0;box-shadow:none;}
  .st-key-wa_layout [data-testid="stHorizontalBlock"]{gap:0!important;}
  .st-key-wa_layout [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child{display:none!important;}
  .st-key-wa_layout [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child{
    flex:1 1 100%!important;min-width:100%!important;width:100%!important;}
  .wa-window-head{height:62px;padding:0 12px;}
  .wa-window-head .wa-title{font-size:14px;}
  .wa-window-head .wa-subtitle{font-size:11px;}
  .wa-avatar {width:39px;height:39px;}
  .wa-head-pill{font-size:10px;padding:5px 7px;}
  .wa-chatnotice{font-size:10px;padding:8px 11px;}
  .wa-thread{height:calc(100dvh - 233px);min-height:300px;padding:18px 16px 14px;}
  .wa-bubble{max-width:89%;font-size:14px;}
  .st-key-wa_chat_pane [data-testid="stChatInput"]{padding:9px 10px!important;min-height:63px!important;}
}
</style>
""".replace("__FONDO__", fondo_css).replace("__ENVIAR__", icono_enviar_css))

# Un código puede proteger la entrada del prototipo para sesiones públicas.
if CODIGO_ACCESO and not st.session_state.get("demo_autorizado", False):
    st.title("Acceso a la demostración")
    st.caption("Prototipo académico. No es un canal oficial de la constructora.")
    with st.form("entrada_demo"):
        clave = st.text_input("Código de acceso", type="password")
        autorizado = st.form_submit_button("Entrar", use_container_width=True)
    if autorizado:
        if hmac.compare_digest(clave, CODIGO_ACCESO):
            st.session_state["demo_autorizado"] = True
            st.rerun()
        else:
            st.error("Código incorrecto.")
    st.stop()


# Acciones de cabecera. El botón QR se mantiene funcional y no expone el webhook.
barra_izquierda, barra_derecha = st.columns([2.7, 2], vertical_alignment="center")
with barra_izquierda:
    st.html('<div class="wa-topmark">POSVENTA IA <span>· Experiencia de clientes · Demostración</span></div>')
with barra_derecha:
    with st.container(key="wa_topcontrols"):
        c1, c2 = st.columns([1, 1])
        with c1:
            with st.popover("Compartir QR", use_container_width=True):
                parsed = urlsplit(URL_PUBLICA)
                if (parsed.scheme in ("http", "https") and parsed.hostname
                    and parsed.hostname not in ("localhost", "127.0.0.1", "0.0.0.0")
                    and "REEMPLAZA" not in URL_PUBLICA.upper()):
                    qr = qrcode.QRCode(box_size=7, border=3, error_correction=qrcode.constants.ERROR_CORRECT_M)
                    qr.add_data(URL_PUBLICA)
                    qr.make(fit=True)
                    imagen = qr.make_image(fill_color="#008069", back_color="white")
                    salida = io.BytesIO()
                    imagen.save(salida, format="PNG")
                    st.image(salida.getvalue(), width=210)
                    st.code(URL_PUBLICA, language=None)
                    st.caption("En Wi-Fi local o a través de un dominio publicado para la demo.")
                else:
                    st.info("Configura CHAT_DEMO_PUBLIC_URL con una dirección accesible desde el teléfono. Usa tu IP de red local o un enlace HTTPS público.")
        with c2:
            if st.button("Nueva conversación", use_container_width=True):
                iniciar_chat()
                st.rerun()


ICONO_CASA = """<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"
 stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
 <path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/><path d="M9 21v-8h6v8"/></svg>"""

if ASSET_AVATAR.is_file():
    avatar_base64 = base64.b64encode(ASSET_AVATAR.read_bytes()).decode("ascii")
    asistente_avatar = (
        '<div class="wa-avatar">'
        f'<img src="data:image/png;base64,{avatar_base64}" '
        'alt="Foto de perfil del Asistente de Posventa">'
        '</div>'
    )
else:
    # Si falta el archivo, se conserva el icono anterior sin interrumpir el chat.
    asistente_avatar = '<div class="wa-avatar">' + ICONO_CASA + '</div>'

with st.container(key="wa_layout"):
    lateral, chat = st.columns([0.33, 0.67], gap="small")
    with lateral:
        with st.container(key="wa_sidebar"):
            st.html(f"""
            <aside class="wa-aside" aria-label="Conversaciones">
              <div class="wa-aside-bar">
                <span class="wa-aside-title">Chats</span>
                <span class="wa-aside-status"><span class="wa-status-dot"></span>{ESTADO_CORTO}</span>
              </div>
              <div class="wa-aside-search">
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#64747c"
                  stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/>
                  <path d="m16 16 5 5"/></svg>
                Una conversación de prueba
              </div>
              <div class="wa-side-row">
                {asistente_avatar}
                <div><div class="wa-side-name">Asistente de Posventa</div>
                  <div class="wa-side-last">Chat de atención al cliente</div></div>
                <span class="wa-side-time">Demo</span>
              </div>
              <div class="wa-aside-bot">
                <strong>Prueba de atención al cliente</strong>
                Puedes registrar una solicitud ficticia o consultar su radicado.
                Esta conversación es independiente de las de otros participantes.
                <p style="font-size:11px;margin:13px 0 0;color:#8a979a">Prototipo académico · Sin conexión a SAP.</p>
              </div>
            </aside>
            """)

    with chat:
        with st.container(key="wa_chat_pane"):
            burbujas = []
            # Con flex-direction: column-reverse, el primer elemento queda abajo.
            if st.session_state.get("demo_pendiente"):
                burbujas.append(
                    '<div class="wa-row assistant wa-typing-row"><div class="wa-bubble">'
                    'El asistente está escribiendo'
                    '<span class="wa-typing-dot"></span><span class="wa-typing-dot"></span>'
                    '<span class="wa-typing-dot"></span></div></div>'
                )
            # El orden invertido y column-reverse permiten mostrar la última respuesta abajo.
            for msg in reversed(st.session_state["demo_mensajes"][-LIMITE_MENSAJES:]):
                rol = "user" if msg["role"] == "user" else "assistant"
                ticks = '<span class="wa-ticks" aria-label="Enviado">✓✓</span>' if rol == "user" else ""
                contenido = convertir_texto(msg["texto"])
                if rol == "assistant":
                    contenido += html_tarjeta(msg["texto"])
                hora = html.escape(msg.get("hora", ""), quote=True)
                burbujas.append(
                    f'<div class="wa-row {rol}"><div class="wa-bubble">'
                    f'{contenido}<div class="wa-meta">{hora}{ticks}</div></div></div>'
                )
            burbujas.append('<div class="wa-day">Hoy · Conversación de prueba</div>')
            st.html(f"""
            <section class="wa-window" aria-label="Chat con el asistente">
              <header class="wa-window-head">
                {asistente_avatar}
                <div><div class="wa-title">Asistente de Posventa</div>
                  <div class="wa-subtitle">Atención inicial · Prototipo académico</div></div>
                <span class="wa-head-pill">{ESTADO_PASTILLA}</span>
              </header>
              <div class="wa-chatnotice">Tus solicitudes se guardan únicamente en el sistema académico de prueba. No es un canal oficial.</div>
              <div class="wa-thread" role="log" aria-live="polite">{''.join(burbujas)}</div>
            </section>
            """)
            # st.chat_input DENTRO del contenedor: queda integrado al pie del chat, no a la ventana global.
            mensaje = st.chat_input(
                "Escribe un mensaje...", max_chars=1500,
                disabled=not bool(WEBHOOK) or bool(st.session_state.get("demo_pendiente")),
                key="entrada_cliente_demo"
            )

if not WEBHOOK:
    st.warning("Falta configurar CHAT_DEMO_WEBHOOK_URL en config_demo.ps1. Consulta README_INSTALACION.md.")

# Etapa 1: registrar el mensaje y redibujar inmediatamente la conversación.
# La petición a n8n solo comienza en la SIGUIENTE ejecución de Streamlit.
# Así el usuario no espera a Ollama para ver su propia burbuja verde.
if mensaje and mensaje.strip() and not st.session_state.get("demo_pendiente"):
    texto_usuario = mensaje.strip()
    hora_envio = hora_actual()
    agregar_mensaje(st.session_state["demo_session_id"], "user", texto_usuario, hora_envio)
    st.session_state["demo_mensajes"].append({
        "role": "user", "texto": texto_usuario, "hora": hora_envio
    })
    st.session_state["demo_pendiente"] = {
        "texto": texto_usuario,
        "session_id": st.session_state["demo_session_id"],
    }
    st.rerun()

# Etapa 2: mostrar mensaje y aviso de escritura mientras esperamos al agente.
pendiente = st.session_state.get("demo_pendiente")
if pendiente:
    try:
        respuesta = enviar_a_n8n(WEBHOOK, pendiente["session_id"], pendiente["texto"])
    except ErrorChat as exc:
        respuesta = (
            "⚠️ No se pudo confirmar la respuesta del asistente. "
            + str(exc)
            + " Si estabas registrando una solicitud, comprueba primero si apareció "
              "en Tickets antes de volver a enviarla."
        )
    except Exception:
        # El detalle técnico queda en el registro de Streamlit, no se comparte al cliente.
        import logging
        logging.exception("Error inesperado en demo de posventa")
        respuesta = (
            "⚠️ Ocurrió un problema al consultar al asistente. "
            "Si estabas registrando una solicitud, comprueba primero en Tickets "
            "si la operación se completó."
        )
    # Guardar siempre la respuesta en la conversación que la originó.
    # Si el usuario abrió otra conversación, no mezclar los historiales.
    hora_respuesta = hora_actual()
    agregar_mensaje(pendiente["session_id"], "assistant", respuesta, hora_respuesta)
    if st.session_state.get("demo_session_id") == pendiente["session_id"]:
        st.session_state["demo_mensajes"].append({
            "role": "assistant", "texto": respuesta, "hora": hora_respuesta
        })
        st.session_state["demo_pendiente"] = None
    st.rerun()
