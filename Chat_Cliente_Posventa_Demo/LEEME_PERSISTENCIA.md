> **Nota de desarrollo.** Corresponde a una etapa anterior del proyecto. Para instalar la versión vigente, consultar la [guía de instalación y pruebas](../GUIA_PRUEBAS_JARAMILLO.md). Los dominios `example.com` son ejemplos.

# Guardado del historial del chat de clientes

## Qué cambia

- `chat_cliente.py` es la versión con **tarjetas visuales y QR**, ampliada para guardar y recuperar las conversaciones.
- `persistencia_chat.py` crea automáticamente `datos_demo/conversaciones.sqlite3` al iniciar el chat.
- **No se alteran** `demo_backend.py`, `config_demo.ps1`, `iniciar_demo.ps1`, `assets`, los workflows n8n ni las Data Tables de tickets/historial.
- Cada persona que abre el **dominio limpio** `https://clientes.example.com` obtiene un identificador aleatorio diferente. Su navegador agrega `?sesion=cliente_...` a la URL; al recargar el chat se restaura.
- El botón **Nueva conversación** crea otra sesión, con un historial distinto.
- El QR de la cabecera continúa apuntando únicamente a la URL pública sin el identificador.

## Instalar en el PC Windows

1. Guarda copia de `C:\ProyectoPosventaIA\Chat_Cliente_Posventa_Demo\chat_cliente.py`.
2. Detén la ventana de la **demo 8502** con `Ctrl+C`.
3. Copia los **dos `.py`** de esa actualización en `C:\ProyectoPosventaIA\Chat_Cliente_Posventa_Demo\`, reemplazando solo `chat_cliente.py`.
4. Abre PowerShell y arranca con:

```powershell
& "C:\ProyectoPosventaIA\Chat_Cliente_Posventa_Demo\iniciar_demo.ps1"
```

5. Abre `https://clientes.example.com`, envía dos mensajes y pulsa **F5**. Ambos deben permanecer. Revisa en otro teléfono con el dominio limpio que se crea una conversación independiente. El radicado y las tarjetas seguirán funcionando igual.

## Consideraciones

- **Importante:** la URL que contiene `?sesion=` da acceso a ese historial a quien la conozca. No compartas ni captures ese enlace con datos de clientes; para invitar usa el dominio limpio o **Compartir QR**. El sistema es exclusivamente una demo con datos ficticios.
- Si abres el dominio limpio en vez del enlace con `?sesion=`, se inicia una conversación nueva; conserva el enlace de sesión para retomar una anterior.
- Si recargas **mientras Ollama está respondiendo**, la operación podría terminar en n8n sin que el navegador reciba la respuesta. Verifica las tablas y las ejecuciones antes de volver a registrar, para evitar duplicados. La persistencia no reenvía solicitudes automáticamente.
- Los mensajes se guardan en `datos_demo/conversaciones.sqlite3`, **no** en Data Tables. No borres esa carpeta si quieres conservarlos. Para respaldar la demo, detén Streamlit antes de copiarla (y sus posibles archivos `.sqlite3-wal` / `.sqlite3-shm`).
- Esta persistencia mantiene el historial visible en Streamlit. La memoria `Simple Memory` de n8n sigue siendo independiente y puede reiniciarse si n8n se reinicia o se elimina su memoria; guardar mensajes en SQLite no garantiza conservar indefinidamente el contexto del agente.
