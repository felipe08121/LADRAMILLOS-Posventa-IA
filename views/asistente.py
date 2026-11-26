import os
import streamlit as st

# Chat alojado por n8n, en el workflow existente "06 - Agente Posventa D".
# Al mostrarse dentro de una pagina HTTPS, tambien debe usarse la URL HTTPS.
CHAT_URL = os.getenv("CHAT_ADMIN_WEBHOOK_URL", "").strip()
if not CHAT_URL:
    st.warning("Configura CHAT_ADMIN_WEBHOOK_URL con la URL del chat publicado del workflow 06 D.")
    st.stop()

st.markdown("""
<style>
.assistant-kicker { color:#651B2B; font-size:12px; font-weight:700;
    letter-spacing:1.6px; text-transform:uppercase; margin-bottom:5px; }
.assistant-subtitle { color:#7A7376; font-size:15px;
    margin-top:-9px; margin-bottom:28px; }
.assistant-info { display:grid; grid-template-columns:1fr auto; align-items:center;
    background:#FFFFFF; border:1px solid #E6E1DE; padding:17px 20px;
    margin-bottom:16px; }
.assistant-info-left { display:flex; align-items:center; gap:12px; }
.assistant-icon { width:38px; height:38px; display:flex; align-items:center;
    justify-content:center; background:#F4ECEE; color:#651B2B; font-size:19px; }
.assistant-info-title { color:#282326; font-size:14px;
    font-weight:700; margin-bottom:2px; }
.assistant-info-text { color:#7A7376; font-size:12px; }
.assistant-status { display:flex; align-items:center; gap:7px;
    color:#5E665F; font-size:12px; font-weight:600; }
.assistant-status-dot { width:8px; height:8px; background:#66B47B;
    border-radius:50%; box-shadow:0 0 0 3px rgba(102,180,123,0.13); }
.assistant-chat-label { color:#7A7376; font-size:11px; font-weight:700;
    text-transform:uppercase; letter-spacing:1.2px; margin-bottom:8px; }
iframe { border:1px solid #E6E1DE !important;
    border-radius:0 !important; background:white !important; }
.assistant-note { display:flex; align-items:flex-start; gap:9px;
    margin-top:14px; padding:13px 16px; background:#F5F1F2;
    border-left:3px solid #651B2B; color:#655D60;
    font-size:12px; line-height:1.5; }
@media(max-width:800px) {
    .assistant-info { grid-template-columns:1fr; gap:14px; }
}
</style>
""", unsafe_allow_html=True)

st.html('<div class="assistant-kicker">Asistente inteligente</div>')
st.title("Asistente IA de Posventa")
st.html(
    '<div class="assistant-subtitle">'
    'Consulta solicitudes, revisa su historial y gestiona '
    'acciones de Posventa mediante el agente inteligente.'
    '</div>'
)

st.html("""
<div class="assistant-info">
    <div class="assistant-info-left">
        <div class="assistant-icon">✦</div>
        <div>
            <div class="assistant-info-title">Asistente operativo de Posventa</div>
            <div class="assistant-info-text">
                Conectado al sistema de solicitudes y al historial de casos
            </div>
        </div>
    </div>
    <div class="assistant-status">
        <span class="assistant-status-dot"></span>
        Agente disponible
    </div>
</div>
""")

st.html('<div class="assistant-chat-label">Conversación</div>')
st.iframe(
    CHAT_URL,
    width="stretch",
    height=720,
    alt="Chat del Asistente Inteligente de Posventa",
)

st.html("""
<div class="assistant-note">
    <div>◆</div>
    <div>
        El asistente puede consultar solicitudes y su historial.
        Las modificaciones que afecten información del caso
        requieren aprobación antes de ejecutarse.
    </div>
</div>
""")
