import streamlit as st


# =========================================================
# CONFIGURACIÓN GENERAL
# =========================================================

st.set_page_config(
    page_title="Asistente Inteligente de Posventa",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# ESTILO GLOBAL
# =========================================================

st.markdown("""
<style>

/* =========================================================
   VARIABLES
========================================================= */

:root {
    --vino: #651B2B;
    --vino-oscuro: #4F1421;
    --vino-claro: #F4ECEE;

    --dorado: #C5A35B;

    --fondo: #F8F7F5;
    --sidebar: #FCFBFA;
    --blanco: #FFFFFF;

    --texto: #282326;
    --texto-secundario: #7A7376;

    --borde: #E6E1DE;
}


/* =========================================================
   FONDO GENERAL
========================================================= */

.stApp {
    background-color: var(--fondo);
    color: var(--texto);
}

[data-testid="stAppViewContainer"] {
    background-color: var(--fondo);
}


/* =========================================================
   BARRA SUPERIOR
========================================================= */

.jm-topbar {
    position: fixed;

    top: 0;
    left: 0;
    right: 0;

    height: 64px;

    background-color: var(--vino-oscuro);

    border-bottom: 2px solid var(--dorado);

    display: flex;
    align-items: center;
    justify-content: space-between;

    padding: 0 28px;

    z-index: 999999;

    color: white;
}


.jm-topbar-left {
    display: flex;
    align-items: center;
    gap: 12px;

    font-size: 17px;
    font-weight: 600;
}


.jm-logo {
    width: 34px;
    height: 34px;

    display: flex;
    align-items: center;
    justify-content: center;

    background-color: rgba(255,255,255,0.12);

    border-radius: 2px;

    font-size: 17px;
}


.jm-topbar-right {
    display: flex;
    align-items: center;
    gap: 24px;

    font-size: 13px;
}


.jm-agent-status {
    display: flex;
    align-items: center;
    gap: 7px;

    color: #F5EDEF;
}


.jm-agent-dot {
    width: 8px;
    height: 8px;

    border-radius: 50%;

    background-color: #66B47B;

    box-shadow: 0 0 0 3px rgba(102,180,123,0.15);
}


.jm-user {
    font-weight: 600;

    padding-left: 22px;

    border-left: 1px solid rgba(255,255,255,0.25);
}


/* =========================================================
   CONTENIDO PRINCIPAL
========================================================= */

[data-testid="stMainBlockContainer"] {
    max-width: 1450px;

    padding-top: 105px;
    padding-bottom: 4rem;

    padding-left: 3rem;
    padding-right: 3rem;
}


/* =========================================================
   SIDEBAR
========================================================= */

[data-testid="stSidebar"] {
    background-color: var(--sidebar);

    border-right: 1px solid var(--borde);

    top: 64px;

    height: calc(100vh - 64px);
}


[data-testid="stSidebar"] > div:first-child {
    padding-top: 28px;
}


[data-testid="stSidebar"] * {
    color: #514A4D;
}


/* =========================================================
   NAVEGACIÓN DEL SIDEBAR
========================================================= */

[data-testid="stSidebarNav"] {
    padding-top: 10px;
}


[data-testid="stSidebarNav"] ul {
    gap: 4px;
}


[data-testid="stSidebarNav"] a {
    color: #514A4D !important;

    border-radius: 2px;

    margin: 3px 10px;

    padding: 11px 14px;

    transition: 0.15s ease;

    border-left: 3px solid transparent;
}


[data-testid="stSidebarNav"] a:hover {
    background-color: #F5EFF0 !important;

    color: var(--vino) !important;
}


/* Página seleccionada */

[data-testid="stSidebarNav"] a[aria-current="page"] {
    background-color: #F4ECEE !important;

    color: var(--vino-oscuro) !important;

    font-weight: 600;

    border-left: 3px solid var(--vino);
}


[data-testid="stSidebarNav"] a[aria-current="page"] * {
    color: var(--vino-oscuro) !important;
}


/* =========================================================
   TÍTULOS
========================================================= */

h1 {
    color: var(--texto);

    font-weight: 720 !important;

    letter-spacing: -0.8px;
}


h2 {
    color: var(--texto);

    font-weight: 680 !important;
}


h3 {
    color: var(--texto);

    font-weight: 640 !important;
}


p {
    color: var(--texto);
}


/* =========================================================
   TEXTO SECUNDARIO
========================================================= */

[data-testid="stCaptionContainer"] {
    color: var(--texto-secundario);
}


/* =========================================================
   TARJETAS
========================================================= */

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: var(--blanco);

    border: 1px solid var(--borde);

    border-radius: 2px;

    box-shadow: none;
}


/* =========================================================
   MÉTRICAS
========================================================= */

[data-testid="stMetric"] {
    background-color: var(--blanco);

    padding: 20px 22px;

    border: 1px solid var(--borde);

    border-radius: 2px;

    min-height: 105px;
}


[data-testid="stMetricLabel"] {
    color: var(--texto-secundario);
}


[data-testid="stMetricValue"] {
    color: var(--texto);

    font-weight: 700;

    font-size: 31px;
}


/* =========================================================
   BOTONES
========================================================= */

.stButton > button {
    background-color: var(--vino);

    color: white;

    border: 1px solid var(--vino);

    border-radius: 2px;

    font-weight: 600;

    padding: 0.55rem 1.1rem;

    transition: 0.15s ease;
}


.stButton > button:hover {
    background-color: var(--vino-oscuro);

    color: white;

    border-color: var(--vino-oscuro);
}


/* =========================================================
   INPUTS Y SELECTBOX
========================================================= */

[data-baseweb="select"] > div {
    background-color: white;

    border-color: var(--borde);

    border-radius: 2px;
}


input {
    background-color: white !important;

    color: var(--texto) !important;
}


/* =========================================================
   TABLAS
========================================================= */

[data-testid="stDataFrame"] {
    background-color: white;

    border: 1px solid var(--borde);

    border-radius: 2px;

    overflow: hidden;
}


/* =========================================================
   CHAT
========================================================= */

[data-testid="stChatMessage"] {
    border-radius: 2px;
}


[data-testid="stChatInput"] {
    border-radius: 2px;
}


/* =========================================================
   SEPARADORES
========================================================= */

hr {
    border-color: var(--borde);

    opacity: 0.8;

    margin-top: 2rem;
    margin-bottom: 2rem;
}


/* =========================================================
   SCROLLBAR
========================================================= */

::-webkit-scrollbar {
    width: 9px;
    height: 9px;
}


::-webkit-scrollbar-track {
    background: transparent;
}


::-webkit-scrollbar-thumb {
    background: #CFC8C9;

    border-radius: 8px;
}


::-webkit-scrollbar-thumb:hover {
    background: #B8AFB1;
}


/* =========================================================
   ELEMENTOS NATIVOS DE STREAMLIT
========================================================= */

/*
El header sigue visualmente oculto, pero permitimos que
el botón para volver a abrir el sidebar pueda sobresalir.
*/
[data-testid="stHeader"] {
    background: transparent !important;
    height: 0 !important;
    overflow: visible !important;
    z-index: 999998 !important;
}


/* Ocultar toolbar normal */

[data-testid="stToolbar"] {
    visibility: hidden !important;
    height: 0 !important;
}


/* Quitar decoración de Streamlit */

[data-testid="stDecoration"] {
    display: none !important;
}


/* Quitar menú */

#MainMenu {
    visibility: hidden !important;
}


/* Quitar footer */

footer {
    visibility: hidden !important;
}


/* =========================================================
   BOTÓN PARA CERRAR SIDEBAR
========================================================= */

[data-testid="stSidebarCollapseButton"] {
    visibility: visible !important;
    opacity: 1 !important;
    pointer-events: auto !important;
}


/* =========================================================
   BOTÓN PARA VOLVER A ABRIR SIDEBAR
========================================================= */

/*
En Streamlit actual el botón de apertura usa
stExpandSidebarButton.
*/

[data-testid="stExpandSidebarButton"] {
    visibility: visible !important;
    opacity: 1 !important;
    display: block !important;

    position: fixed !important;

    top: 74px !important;
    left: 12px !important;

    z-index: 1000000 !important;

    pointer-events: auto !important;
}


/* Botón interno */

[data-testid="stExpandSidebarButton"] button {
    background: #FFFFFF !important;

    color: #651B2B !important;

    border: 1px solid #E6E1DE !important;

    border-radius: 2px !important;

    box-shadow: none !important;
}


/* Icono */

[data-testid="stExpandSidebarButton"] svg {
    color: #651B2B !important;
    fill: #651B2B !important;
}


/* Header interno del sidebar */

[data-testid="stSidebarHeader"] {
    position: relative !important;
    z-index: 1000000 !important;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# BARRA SUPERIOR
# =========================================================

st.markdown(
    '<div class="jm-topbar">'
    '<div class="jm-topbar-left">'
    '<div class="jm-logo">✦</div>'
    '<div>Asistente Inteligente de Posventa</div>'
    '</div>'
    '<div class="jm-topbar-right">'
    '<div class="jm-agent-status">'
    '<div class="jm-agent-dot"></div>'
    '<span>Agente activo</span>'
    '</div>'
    '<div class="jm-user">Equipo de Posventa</div>'
    '</div>'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# NAVEGACIÓN
# =========================================================

inicio = st.Page(
    "views/inicio.py",
    title="Inicio",
    icon=":material/home:",
    default=True,
)

tickets = st.Page(
    "views/tickets.py",
    title="Tickets",
    icon=":material/confirmation_number:",
)

asistente = st.Page(
    "views/asistente.py",
    title="Asistente IA",
    icon=":material/smart_toy:",
)

seguimiento = st.Page(
    "views/seguimiento.py",
    title="Seguimiento",
    icon=":material/timeline:",
)


demo_qr = st.Page(
    "views/demo_qr.py",
    title="Demo cliente · QR",
    icon=":material/qr_code_2:",
)

pagina = st.navigation([
    inicio,
    tickets,
    asistente,
    seguimiento,
    demo_qr,
])


pagina.run()