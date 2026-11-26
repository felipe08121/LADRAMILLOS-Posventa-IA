> **Nota de desarrollo.** Corresponde a una etapa anterior del proyecto. Para instalar la versión vigente, consultar la [guía de instalación y pruebas](../GUIA_PRUEBAS_JARAMILLO.md). Los dominios `example.com` son ejemplos.

# Actualización del demo — QR, Cloudflare y tarjetas de radicado

## Qué cambia
- `chat_cliente.py`: mantiene el chat estilo WhatsApp, la sesión y las funciones existentes, y añade una mini tarjeta visual **solo** cuando la respuesta del agente contiene explícitamente un radicado `JM-XXXX` y un estado reconocible tras un registro o consulta.
- `demo_backend.py`: corrige la variable no definida `espera` en la versión anterior y deja el tiempo de lectura de Python sin límite (`timeout=(10, None)`). **No elimina límites del servidor n8n ni Cloudflare.**
- No se modifica `app.py`, Data Tables, Ollama, Docker ni ninguno de los workflows.

## Instalación sin perder la configuración local
1. En la consola donde corre la demo: `Ctrl+C`.
2. Respalda `C:\ProyectoPosventaIA\Chat_Cliente_Posventa_Demo`.
3. Copia únicamente `chat_cliente.py` y `demo_backend.py` de esa versión a esa carpeta, reemplazando los existentes.
4. Conserva `config_demo.ps1`, `assets` y `iniciar_demo.ps1` originales.
5. Inicia desde cualquier PowerShell:

```powershell
& "C:\ProyectoPosventaIA\Chat_Cliente_Posventa_Demo\iniciar_demo.ps1"
```

## 1. Publicar el chat de clientes en Cloudflare
Si el túnel existente que ya atiende `n8n.example.com` se administra en Cloudflare, edita ese túnel (no crees uno nuevo innecesariamente): `Cloudflare > Networking > Tunnels > [túnel] > Routes > Add route > Published application`.

- Hostname nuevo, **ejemplo no configurado todavía**: `clientes.example.com`.
- Service URL: `http://localhost:8502` **solo si cloudflared corre en el mismo Windows que Streamlit**.
- No modifiques la ruta existente de `n8n.example.com`.
- En `config_demo.ps1` define:

```powershell
$env:CHAT_DEMO_PUBLIC_URL = "https://clientes.example.com"
```

Reinicia Streamlit. El botón **Compartir QR** ya existe: apuntará a esta URL pública. Verifica desde datos móviles, no solo Wi-Fi local.

Asegúrate de que `CHAT_DEMO_WEBHOOK_URL` siga apuntando a n8n directamente por `http://127.0.0.1:5678/webhook/ID_REAL/chat` (si n8n expone ese puerto en el mismo Windows). Así el backend Streamlit evita la espera máxima del proxy de Cloudflare entre Streamlit y n8n. Nunca pongas esa URL interna en el QR.

## 2. Personal de posventa
Puedes añadir una segunda aplicación publicada en el mismo túnel:
- Hostname, ejemplo: `equipo.example.com`
- Service URL: `http://localhost:8501` si la app de administración está en ese puerto y cloudflared comparte Windows.

**No publiques el panel administrativo sin control de acceso.** Una URL conocida solo por invitación no es restricción de seguridad. La alternativa sin contraseña fija es Cloudflare Access con correos autorizados y código de un solo uso (OTP): `Zero Trust > Access controls > Applications > Create new > Self-hosted` y una política `Allow > Emails` para una lista cerrada. No uses `Everyone` en el panel.

## 3. Qué ocurre al apagar o encender
El dominio y el QR permanecen estables mientras mantengas el túnel nominal y el hostname. Cuando el PC, el túnel o Streamlit estén apagados, la página no estará disponible. Al volver a arrancar se restablece el acceso. Si `cloudflared` está configurado como servicio de Windows, debe quedar activo al encender el equipo; si no, arráncalo manualmente usando la configuración local existente. No mezcles un Quick Tunnel temporal con el túnel nominal.

## 4. Consideraciones para la prueba
- El QR **solo comparte la página**, no la conversación: cada sesión de Streamlit tiene su propio `sessionId` en memoria.
- Una recarga completa de la pestaña o pérdida de WebSocket puede reiniciar la conversación en la interfaz actual; las Data Tables no se borran.
- La tarjeta visual **interpreta el texto de respuesta del agente**, no constituye verificación independiente del registro. La confirmación real está en las Data Tables y la ejecución correcta de los workflows `01` y `02`.
- La página pública es una demostración: usa datos ficticios y radicados ficticios. La consulta por simple radicado sin verificar titularidad NO es apropiada para expedientes reales.
- No expongas el editor de n8n ni el webhook de agente administrativo. Las funciones de cambio de estado siguen reservadas al personal.
- Concurrencia: cada usuario que llama al modelo local comparte recursos del mismo PC; ensaya con varios teléfonos antes de la presentación.

Referencias:
- https://developers.cloudflare.com/tunnel/get-started/
- https://developers.cloudflare.com/tunnel/concepts/routing/
- https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/
- https://developers.cloudflare.com/cloudflare-one/access-controls/policies/common-policies/
- https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state
