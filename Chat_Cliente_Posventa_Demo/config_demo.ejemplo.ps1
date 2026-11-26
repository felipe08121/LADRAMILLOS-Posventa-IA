# 1) Copia este archivo como config_demo.ps1
# 2) Sustituye la URL de abajo por la URL de PRODUCCIÓN del Chat Trigger del workflow 00.
#    En n8n: 00 - Prueba IA Local -> When chat message received -> Chat URL
#    Para el PC anfitrión se puede usar la URL local cambiando SOLO dominio y puerto,
#    conservando íntegra la ruta /webhook/<ID>/chat:
$env:CHAT_DEMO_WEBHOOK_URL = "http://127.0.0.1:5678/webhook/REEMPLAZA_ID/chat"

# Dirección que abrirán los visitantes al escanear el QR:
# Opción A: misma red Wi-Fi, usa tu IP LAN, NO localhost.
# Opción B: agrega un hostname público en Cloudflare Tunnel a localhost:8502.
$env:CHAT_DEMO_PUBLIC_URL = ""

# Opcional: si expones la demo a Internet, usa un código sencillo para el acceso.
# La página lo solicitará al entrar. Dejar en blanco desactiva este filtro.
$env:CHAT_DEMO_ACCESS_CODE = ""
