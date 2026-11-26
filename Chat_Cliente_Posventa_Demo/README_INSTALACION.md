> **Nota de desarrollo.** Corresponde a una etapa anterior del proyecto. Para instalar la versión vigente, consultar la [guía de instalación y pruebas](../GUIA_PRUEBAS_JARAMILLO.md). Los dominios `example.com` son ejemplos.

# Chat de clientes Posventa IA — Guía de integración

## Objetivo

**Nueva página de demostración**, adaptable a móvil y computador, con apariencia inspirada en WhatsApp (colores, burbujas, encabezado). Funciona **sin WhatsApp Business ni token de Meta**. Se apoya en el mismo backend de n8n + Ollama + Data Tables, **sin duplicar tablas**.

No modifica el sistema administrativo del puerto **8501**. La demo utiliza el puerto **8502**. Es un prototipo académico y **no es un canal oficial** de la constructora.

## 1. Preparación en n8n (paso imprescindible)

En el workflow **`00 - Prueba IA Local`**:

1. Abrir `When chat message received` (Chat Trigger).
2. Configurar `Make Chat Publicly Available = ON` (solo durante la demo) y **Mode = Embedded Chat**. Este modo admite una interfaz propia; la aplicación Python se comunicará directamente con el webhook.
3. En `Response Mode` seleccionar **When Last Node Finishes** (no `Streaming response`). El último nodo debe devolver `output` o `text` como ya lo hace AI Agent.
4. Conservar el `AI Agent`, `Ollama Chat Model`, `Simple Memory`, y las herramientas `registrar_solicitud`/`consultar_solicitud` existentes. **No agregar Send message de WhatsApp.**
5. Confirmar que el AI Agent usa el contenido de `chatInput` y que Simple Memory emplea el **`sessionId` entrante**, no un identificador fijo.
6. Publicar el workflow y copiar la **Production Chat URL** que aparece en Chat Trigger (termina en `/webhook/.../chat`). Es la del workflow **00**, **NO** la del agente administrativo 06, **NO** la de 08 WhatsApp.
7. Al usar el sistema para demostraciones, limitarse a **solicitudes ficticias**, porque la consulta por radicado aún no autentica la identidad del propietario. `01` y `02` deben estar accesibles desde el AI Agent.

Documentación oficial de n8n: <https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-langchain.chattrigger/>

## 2. Instalar los archivos

1. Extraer **esta carpeta completa** en `C:\ProyectoPosventaIA\Chat_Cliente_Posventa_Demo`.
2. Abrir PowerShell en la carpeta del proyecto y activar el entorno existente:

```powershell
cd C:\ProyectoPosventaIA
.\.venv\Scripts\Activate.ps1
python -m pip install -r .\Chat_Cliente_Posventa_Demo\requirements_demo.txt
```

Si no tienes `.venv`, usar `python -m pip install -r .\Chat_Cliente_Posventa_Demo\requirements_demo.txt` desde un entorno Python con Streamlit instalado.

3. Copiar `config_demo.ejemplo.ps1` y renombrar la copia a `config_demo.ps1` **dentro de esta misma carpeta**.
4. En esa copia editar `CHAT_DEMO_WEBHOOK_URL`: tomar la URL de producción de Chat Trigger del workflow 00. Si n8n está en el mismo computador, es preferible `http://127.0.0.1:5678/webhook/ID_REAL/chat`, **conservando el ID real de la URL copiada**. Esta llamada se hace desde el servidor Python, de modo que no depende del navegador ni requiere configurar CORS.
5. En `CHAT_DEMO_PUBLIC_URL` poner una dirección **accesible desde el celular**, o dejarla sin definir hasta tenerla. Nunca usar `localhost` como dirección del QR para teléfonos ajenos.
6. Opcional: establecer `CHAT_DEMO_ACCESS_CODE` para que el visitante deba ingresar un código antes de usar el chat. Recomendado al exponer la página por Internet. Es un control básico para pruebas, no una autenticación robusta.

## 3. Ejecutar por separado

Con Docker/n8n y Ollama ya iniciados, en PowerShell:

```powershell
cd C:\ProyectoPosventaIA\Chat_Cliente_Posventa_Demo
.\iniciar_demo.ps1
```

Abrir en el **computador**: <http://localhost:8502>.

Para cerrar únicamente la demo, pulsar `Ctrl+C` en la terminal donde corre Streamlit. Esto **no detiene** el administrativo en 8501, n8n ni Ollama; tampoco borra los tickets.

## 4. QR para pruebas presenciales

### Opción A: misma red Wi-Fi, sin dominio público

1. En PowerShell ejecutar `ipconfig`, localizar la dirección IPv4 del adaptador Wi-Fi, por ejemplo `192.168.1.50` (es un ejemplo, **no la dirección IP del equipo**).
2. Configurar en `config_demo.ps1`:

```powershell
$env:CHAT_DEMO_PUBLIC_URL = "http://192.168.1.50:8502"
```

3. Reiniciar la demo. En el computador abrir `localhost:8502` y seleccionar **Compartir QR**. Escanear desde un teléfono conectado a **la misma Wi-Fi**.
4. Si no abre, comprobar el Firewall de Windows, que Streamlit esté escuchando en `0.0.0.0:8502`, que la red no aísle clientes y que Windows no esté utilizando una VPN que bloquee tráfico local.

### Opción B: mediante Cloudflare y una URL HTTPS

Con el **mismo túnel nominal** que ya publica `n8n.example.com`, agregar un **segundo hostname** (ejemplo, `chat.example.com`) apuntando a **`http://localhost:8502`**. No hay que reemplazar el hostname existente de n8n ni crear otro token de WhatsApp. Este ejemplo de hostname **no está configurado aún**.

Pasos en Cloudflare Zero Trust: Networks -> Tunnels -> selecciona el túnel existente -> Published applications / Public hostnames -> Add -> hostname `chat.example.com` -> Service `http://localhost:8502` -> guardar. La ruta del menú puede variar según la versión.

Luego cambiar la variable:

```powershell
$env:CHAT_DEMO_PUBLIC_URL = "https://chat.example.com"
```

Reiniciar la demo y probar HTTPS **desde los datos móviles del teléfono**, no solo la red del computador.

**Importante:** el Chat Trigger de n8n sigue utilizando su webhook propio de backend (127.0.0.1:5678). El visitante solo debe conocer el enlace de Streamlit 8502. Para despliegues públicos, añadir controles de acceso (por ejemplo Cloudflare Access o el código de la demo), límites de tráfico y evitar datos reales.

Documentación: <https://developers.cloudflare.com/tunnel/concepts/routing/>

## 5. Mostrar QR desde el sistema administrativo (opcional)

Incluimos archivos dentro de `Integracion_Admin_Opcional`:

- `views/demo_qr.py` muestra un generador de QR y un botón para abrir el chat.
- `app_con_demo.py` contiene una copia de nuestro `app.py` de esa fecha, cambiando **únicamente la navegación** para añadir `Demo cliente · QR`.

Para instalarlo:

1. Realiza copia de seguridad del **`app.py` ACTUAL** de la instalación local antes de editarlo.
2. Copia `Integracion_Admin_Opcional/views/demo_qr.py` a `C:\ProyectoPosventaIA\views\demo_qr.py`.
3. En el **app.py actual**, añade el siguiente bloque antes de `st.navigation`:

```python
demo_qr = st.Page(
    "views/demo_qr.py",
    title="Demo cliente · QR",
    icon=":material/qr_code_2:",
)
```

4. Dentro de `st.navigation([ ... ])`, añade `demo_qr,` después de `seguimiento,`.
5. Guarda y recarga Streamlit. En la nueva vista pega la dirección local/de Cloudflare; genera y comparte QR.

Si el `app.py` local coincide con la versión anterior, también puedes copiar `app_con_demo.py` como `app.py` (haciendo respaldo antes). La recomendación es realizar **solo** las dos ediciones manuales, para no sobreescribir cambios recientes.

## 6. Prueba funcional recomendada

1. En computador abrir chat por `localhost:8502`, saludar y pedir **registrar** un caso ficticio.
2. Completar los datos, comprobar que el agente pide **confirmación**, confirmar y verificar que devuelve un `JM-XXXX` verdadero, generado por workflow 01.
3. Desde el navegador administrativo, comprobar que aparece en Tickets.
4. Desde celular abrir por QR, consultar **ese mismo radicado**: debe devolver su estado visible al cliente.
5. En el administrativo, cambiar el estado **con el agente de posventa**, verificar `historial_posventa`, y volver a consultar desde celular.
6. Abrir otro teléfono/navegador: debe comenzar una sesión nueva, sin ver la conversación del primer participante.
7. Si falla el envío, revisar `Executions` del workflow 00 y la terminal de Streamlit Demo. El backend muestra un error técnico distinguible: **no inventa radicados**.

## 7. Sobre el reinicio del chat administrativo

La vista `views/asistente.py` utiliza `st.iframe(CHAT_URL, ...)`. Al ir a Tickets, Streamlit desmonta el iframe y lo vuelve a crear al regresar; **el historial visual del chat alojado puede reiniciarse**. Aunque n8n tenga Simple Memory, eso no garantiza que el nuevo iframe reutilice exactamente el mismo identificador de conversación. Esta entrega **no reemplaza** el chat administrativo porque el workflow 06 de posventa usa acciones de aprobación y puede necesitar capacidades particulares del chat original.

Solución posterior: reemplazar el iframe por un chat Streamlit nativo con `st.session_state` y un `sessionId` mantenido entre páginas, *o* configurar el Chat Trigger para cargar sesiones anteriores desde la misma memoria, si la interfaz permite conservar el ID al recrearse. Esta modificación necesita probar también las aprobaciones del flujo administrativo.

**Límite:** en esta demo el historial de mensajes vive en `st.session_state` durante la sesión WebSocket. Una recarga completa, cierre de pestaña o reinicio del servidor puede borrarlo de la pantalla. Una sesión nueva usa un ID aleatorio; no mezcla las conversaciones. Si más adelante queremos persistencia entre visitas, se añade una tabla o almacenamiento de conversaciones con consentimiento y control de acceso.

## 8. Restricciones y seguridad

- La demo solo soporta **texto**. No procesa adjuntos, audios ni fotografías.
- **No** edita estados desde la interfaz del cliente: solo registra y consulta mediante el agente cliente del workflow 00.
- La URL del webhook se usa en Python del servidor, **no se escribe en JavaScript público**; aun así, el webhook n8n puede ser invocado externamente si permanece abierto sin autenticación. La capa de acceso al frontend no asegura ese endpoint por sí sola.
- Para una prueba con personas reales, usar información inventada o anonimizada; **no registrar datos personales reales** sin base y controles adecuados.
- No publicar el panel administrativo `:8501` con el mismo acceso público que el chat cliente.
- El túnel de Cloudflare publica el frontend, pero si el PC, Ollama, n8n o Streamlit se apagan, el asistente deja de responder.
- No usar `docker compose down -v` ni borrar el volumen `n8n_data`.

## 9. Actualización visual — 10 de noviembre de 2026

La actualización cambia **solo la presentación del chat de clientes** (`chat_cliente.py`, `assets/fondo_chat.webp` y `.streamlit/config.toml`). Mantiene `demo_backend.py`, las mismas variables `CHAT_DEMO_*`, el código QR y los mismos workflows 00/01/02. No modifica el administrativo ni las tablas.

**Inicio desde cualquier carpeta de PowerShell:**

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "C:\ProyectoPosventaIA\Chat_Cliente_Posventa_Demo\iniciar_demo.ps1"
```

### Mejoras

- Interfaz clara inspirada en mensajería: barra lateral en escritorio con la única conversación de prueba y vista de mensajes a la derecha.
- En teléfono, la barra lateral desaparece y la conversación utiliza todo el ancho disponible.
- Campo de escritura integrado en el panel de conversación: ya no se fija en el borde inferior de toda la página.
- Burbujas verdes y blancas, horas, iconos, cabecera y fondo de iconos sutiles a partir de la referencia visual de mensajería. Sin cargar recursos externos.
- Conserva `st.session_state`, sesiones separadas, `Nueva conversación`, `Compartir QR` y respuestas de error de n8n.

**Para aplicar:** cierra la demo anterior con `Ctrl+C`; haz una copia de `chat_cliente.py` por seguridad y sustituye el archivo por la versión nueva. Copia también las carpetas `assets` y `.streamlit` al lado de `chat_cliente.py` (la última fuerza un tema claro solo en esta demo). Luego ejecuta el comando de inicio. Para una recarga forzada del navegador, presiona `Ctrl+Shift+R`.

**Nota:** se verificó la sintaxis Python y el flujo de llamadas reutilizado; la nueva interfaz debe revisarse visualmente en Streamlit antes de dar por validado el diseño. Si un estilo concreto de Streamlit cambia de selector entre versiones, el diseño básico seguirá operando aunque algún detalle visual pueda requerir ajuste.
