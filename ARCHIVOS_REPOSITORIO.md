# Archivos y mantenimiento del repositorio

El repositorio contiene el código, los workflows, los recursos y la documentación de la entrega académica. Los archivos de configuración de ejemplo (`.env.example`, `.streamlit/`) y `.gitignore` hacen parte del proyecto. Las credenciales, los datos de prueba locales y los entornos virtuales no se publican.

## Actualización del repositorio

1. Actualizar la copia local con `git pull --ff-only origin main` antes de editar. Trabajar desde la raíz del repositorio, no desde la carpeta de ejecución original `C:\ProyectoPosventaIA`.
2. Crear una rama para el cambio, revisar `git status` y `git diff`, agregar únicamente los archivos correspondientes y hacer un commit descriptivo. Publicar la rama y abrir un pull request para revisar los cambios antes de incorporarlos a `main`. Verificar que el equipo autorice la publicación del material y los recursos de marca.
3. Al publicar, comprobar los enlaces relativos, la vista previa de Mermaid y el PDF desde GitHub. El acceso al repositorio permite descargar el código; no concede acceso a la instancia de n8n ni a los servicios en ejecución.

## Criterios de publicación

- No incluir `LlaveApi.txt`, `Claves.txt`, `CloudaFare.txt`, `.streamlit/secrets.toml`, `config_demo.ps1` ni bases SQLite de conversaciones. Usar las plantillas de configuración.
- No versionar `.venv/`, cachés Python ni duplicados de documentos. Las notas históricas usan dominios de ejemplo.
- Exportar los workflows sin credenciales vinculadas, metadatos privados, `pinData`, identificadores de cuentas de WhatsApp ni referencias a tablas privadas. Mantener los IDs de los workflows, nodos, conexiones y prompts. Para la distribución, generar IDs de webhook propios y dejar los flujos inactivos.
- La versión pública de `compose.yml`, `views/asistente.py` y el iniciador del chat cliente está configurada para uso local. Las copias históricas no forman parte del arranque principal.
- Los CSV contienen solo los encabezados. Crear tablas nuevas y generar datos ficticios según la [guía de instalación](GUIA_PRUEBAS_JARAMILLO.md).

Si una clave se incluyó en una copia compartida o en un commit, revocarla o rotarla y revisar el historial Git. Antes de publicar, revisar secretos y permisos; la exclusión de archivos por `.gitignore` no elimina información ya registrada en Git. La instalación independiente todavía requiere las pruebas de aceptación.

## Inventario exacto de archivos

Los siguientes archivos pertenecen a la entrega. Los enlaces a los archivos principales están en el README.

- `.env.example`
- `.gitignore`
- `.streamlit/config.toml`
- `.streamlit/secrets.example.toml`
- `ARCHIVOS_REPOSITORIO.md`
- `Chat_Cliente_Posventa_Demo/.streamlit/config.toml`
- `Chat_Cliente_Posventa_Demo/CAMBIOS_EN_ESTA_VERSION.md`
- `Chat_Cliente_Posventa_Demo/GUIA_PUBLICACION_Y_TARJETAS.md`
- `Chat_Cliente_Posventa_Demo/Integracion_Admin_Opcional/app_con_demo.py`
- `Chat_Cliente_Posventa_Demo/Integracion_Admin_Opcional/views/demo_qr.py`
- `Chat_Cliente_Posventa_Demo/LEEME_PERSISTENCIA.md`
- `Chat_Cliente_Posventa_Demo/README_INSTALACION.md`
- `Chat_Cliente_Posventa_Demo/assets/avatar_asistente.png`
- `Chat_Cliente_Posventa_Demo/assets/fondo_chat.webp`
- `Chat_Cliente_Posventa_Demo/assets/icono_enviar.png`
- `Chat_Cliente_Posventa_Demo/chat_cliente.py`
- `Chat_Cliente_Posventa_Demo/config_demo.ejemplo.ps1`
- `Chat_Cliente_Posventa_Demo/demo_backend.py`
- `Chat_Cliente_Posventa_Demo/iniciar_demo.ps1`
- `Chat_Cliente_Posventa_Demo/persistencia_chat.py`
- `Chat_Cliente_Posventa_Demo/requirements_demo.txt`
- `Copias de Seguridad/chat_cliente.py`
- `Copias de Seguridad/conector_admin.py`
- `Copias de Seguridad/tickets.py`
- `DOCUMENTACION_TECNICA.md`
- `GUIA_PRUEBAS_JARAMILLO.md`
- `README.md`
- `app.py`
- `compose.yml`
- `conector_admin.py`
- `data/esquema_tablas.json`
- `data/historial_posventa.csv`
- `data/tickets_posventa.csv`
- `docs/Prototipo_Posventa_IA.pdf`
- `docs/historico/Posventa_11-11-2026.md`
- `docs/historico/Posventa_12-11-2026.md`
- `docs/inventario_workflows.md`
- `persistencia_admin.py`
- `requirements.txt`
- `views/asistente.py`
- `views/inicio.py`
- `views/seguimiento.py`
- `views/tickets.py`
- `workflows/00 - Prueba IA Local.json`
- `workflows/01 - Registrar Solicitud.json`
- `workflows/02 - Consultar Solicitud.json`
- `workflows/03 - Actualizar Solicitud.json`
- `workflows/04 - Gestión Posventa.json`
- `workflows/05 - Consultar Historial.json`
- `workflows/06 - Agente Posventa - Prueba Respuesta.json`
- `workflows/06 - Agente Posventa API Streamlit.json`
- `workflows/06 - Agente Posventa D.json`
- `workflows/06 - Agente Posventa.json`
- `workflows/07 - API Dashboard.json`
- `workflows/08 - WhatsApp Respaldo.json`
- `workflows/08 - WhatsApp.json`
