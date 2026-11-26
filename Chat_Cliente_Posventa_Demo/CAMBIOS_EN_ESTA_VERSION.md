> **Nota de desarrollo.** Corresponde a una etapa anterior del proyecto. Para instalar la versión vigente, consultar la [guía de instalación y pruebas](../GUIA_PRUEBAS_JARAMILLO.md). Los dominios `example.com` son ejemplos.

# Cambios de interfaz y respuesta inmediata (11-11-2026)

Esta entrega usa el mismo n8n, Ollama, workflows `00`, `01`, `02` y Data Tables que utilizábamos en esa etapa.

- `assets/icono_enviar.png`: imagen verde con avión blanco proporcionada para el botón de envío. Se ha preparado con transparencia externa para que se vea circular.
- `chat_cliente.py`: el botón de envío toma el aspecto de esa imagen cuando está activo. Cuando no hay texto, se mantiene la apariencia de botón inactivo.
- `chat_cliente.py`: el mensaje del cliente se muestra inmediatamente, antes de esperar la respuesta del agente. El chat muestra «El asistente está escribiendo» durante la espera.
- `demo_backend.py`: el tiempo máximo de lectura cambia de 180 a 240 segundos, configurable con la variable de entorno `CHAT_DEMO_TIMEOUT_S` (30–600 s). NO se realizan reintentos automáticos.

## Instalar sobre tu demo actual

1. Detén solo la ventana de la demo en PowerShell con `Ctrl+C`.
2. Haz una copia de seguridad de `C:\ProyectoPosventaIA\Chat_Cliente_Posventa_Demo`.
3. Copia **solo** los archivos `chat_cliente.py`, `demo_backend.py` y `assets/icono_enviar.png` a la carpeta de instalación, reemplazando los dos `.py` existentes. Conserva el `config_demo.ps1` y los demás archivos locales.
4. Inicia de nuevo con:

```powershell
& "C:\ProyectoPosventaIA\Chat_Cliente_Posventa_Demo\iniciar_demo.ps1"
```

5. Actualiza `http://localhost:8502` con `Ctrl+F5`.

## Sobre las demoras

- Si el agente responde dentro de 240 s, la burbuja se actualizará normalmente.
- Si aparece un error, revisa **Executions** del workflow `00 - Prueba IA Local` en n8n y los registros de Docker/Ollama.
- Si hubo un intento de registro, verifica en la tabla Tickets **antes** de volver a intentarlo para no crear duplicados.
- Esta mejora de interfaz no garantiza que Ollama responda más rápido: solo evita que el mensaje quede invisible y amplía ligeramente la espera.
