"""Vista opcional para mostrar el código QR del nuevo chat de clientes desde Streamlit administrativo."""

import io
from urllib.parse import urlsplit

import qrcode
import streamlit as st

st.markdown('<div style="font-size:12px;letter-spacing:1px;color:#651B2B;font-weight:700;">DEMOSTRACIÓN CON CLIENTES</div>', unsafe_allow_html=True)
st.title("Acceso al chat por QR")
st.write("Esta pantalla comparte el chat de prueba que corre **por separado** en el puerto 8502. No modifica los tickets ni los workflows.")

url = st.text_input(
    "Dirección del chat para compartir",
    placeholder="https://chat.example.com  o  http://192.168.x.x:8502",
    help="Usa una dirección accesible desde el celular. No uses localhost en el QR.",
    key="url_demo_qr_admin",
)
parsed = urlsplit(url.strip())
if url:
    if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.hostname in ("localhost", "127.0.0.1", "0.0.0.0"):
        st.error("Introduce una URL pública o la IP del equipo en la misma red Wi-Fi. localhost no sirve desde un celular.")
    else:
        qr = qrcode.QRCode(box_size=10, border=3, error_correction=qrcode.constants.ERROR_CORRECT_M)
        qr.add_data(url.strip())
        qr.make(fit=True)
        imagen = qr.make_image(fill_color="#651B2B", back_color="white")
        salida = io.BytesIO()
        imagen.save(salida, format="PNG")
        col_qr, col_info = st.columns([1, 2])
        with col_qr:
            st.image(salida.getvalue(), width=280)
            st.download_button("Descargar QR", salida.getvalue(), file_name="qr_chat_posventa.png", mime="image/png")
        with col_info:
            st.success("QR generado. Las personas pueden escanearlo y abrir el chat desde su dispositivo.")
            st.link_button("Abrir chat de clientes", url.strip())
            st.caption("Para funcionar, deben estar encendidos Streamlit Demo (8502), n8n (5678) y Ollama. "
                       "Si usas una IP local, el celular debe estar en la misma Wi-Fi.")
else:
    st.info("Inicia primero la demo y pega aquí su dirección accesible desde el móvil para obtener el QR.")
