# Guía de instalación y pruebas para Jaramillo Mora

**Grupo LADRAMILLOS · Prototipo académico, noviembre de 2026**

Preparamos esta guía para que el equipo de Jaramillo Mora pueda instalar el prototipo en un computador propio, sin depender de nuestras cuentas ni de los dominios utilizados en la presentación. Para esta primera evaluación, recomendamos un entorno aislado con datos ficticios, sin conectar SAP ni WhatsApp oficial.

## 1. Requisitos

| Herramienta | Para qué se necesita |
|---|---|
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | Levantar n8n y su almacenamiento local. |
| [Python](https://www.python.org/downloads/) (3.11 recomendado) | Ejecutar las interfaces Streamlit. |
| [Git](https://git-scm.com/) o descarga ZIP | Obtener los archivos del repositorio. |
| Modelo de IA compatible | [OpenAI API](https://platform.openai.com/) es la configuración de referencia: cuenta y proyecto autorizados, facturación activa y credencial propia. Se pueden evaluar otros proveedores o modelos locales. |
| Navegador y conectividad | Acceso a las aplicaciones locales y al proveedor del modelo (Internet para API en la nube; acceso al servidor de inferencia para modelos locales). |

En equipos corporativos, validar previamente permisos de instalación, política de Docker Desktop, salida de red al proveedor seleccionado, uso de datos y presupuesto. Ollama, Cloudflare y WhatsApp no son requisitos del recorrido principal.

## 2. Descargar e iniciar n8n

En GitHub, seleccionar **Code → Download ZIP**, extraer la carpeta y abrir PowerShell en la raíz (donde está `compose.yml`). Los ejemplos siguientes corresponden a Windows.

```powershell
docker compose up -d n8n
docker compose ps
```

Abrir `http://localhost:5678`. Si es la primera ejecución, crear un usuario administrador local. No utilizar una instalación productiva para importar estos flujos. El Compose ya publica el puerto únicamente en loopback. Si el puerto está ocupado, detener el otro servicio o adaptar los puertos y todas las URLs; no iniciar dos instalaciones sobre el mismo volumen.

## 3. Crear tablas de datos

En n8n, dentro del proyecto de prueba, abrir **Data Tables → Create data table**. Crear `tickets_posventa` y `historial_posventa`. Usar [esquema_tablas.json](data/esquema_tablas.json) como referencia: los 11 campos de tickets y los 9 de historial son de tipo String/Text. Los archivos CSV son plantillas de encabezado, no respaldos de información. Se recomienda crear las columnas manualmente y dejar las filas vacías. Los campos del sistema como `id`, `createdAt`, `updatedAt` los administra n8n.

No utilizar una tabla con registros reales. Los tickets se generarán durante la prueba y obtendrán radicados nuevos.

## 4. Importar los workflows

Importar en el proyecto de prueba desde el menú del editor (**Import from File**) los JSON de `workflows/`, en el siguiente orden. No es necesario importar las variantes históricas para probar el sistema.

| Orden | Archivo |
|---|---|
| 1 | `01 - Registrar Solicitud.json` |
| 2 | `02 - Consultar Solicitud.json` |
| 3 | `03 - Actualizar Solicitud.json` |
| 4 | `05 - Consultar Historial.json` |
| 5 | `07 - API Dashboard.json` |
| 6 | `00 - Prueba IA Local.json` |
| 7 | `06 - Agente Posventa D.json` |

Todos los JSON están inactivos por defecto. Antes de publicar, configurar las tablas, las referencias y las credenciales de la instalación propia.

**A. Data Tables.** Abrir cada nodo de tipo Data Table y seleccionar la tabla por su nombre. Los marcadores `REEMPLAZAR_TICKETS_POSVENTA` y `REEMPLAZAR_HISTORIAL_POSVENTA` deben sustituirse por las tablas recién creadas. En 01, seleccionar tickets en Insert row y Update row(s); en 02, tickets en Get row(s); en 03, tickets en Get row(s) y Update row(s), e historial en Registrar historial; en 05, historial en Get row(s); en 07, tickets e historial en sus respectivos Get row(s). Confirmar que las columnas y las expresiones no se hayan reiniciado al seleccionar la tabla.

**B. Referencias entre workflows.** En 00 seleccionar 01 para `registrar_solicitud` y 02 para `consultar_solicitud`. En 06 D seleccionar 02, 05 y 03 en `consultar_solicitud`, `consultar_historial` y `Call '03 - Actualizar Solicitud'`. Si el import conserva los IDs, igualmente comprobar que apuntan a las copias nuevas y no a otro proyecto. No modificar las expresiones de entrada.

**C. Credencial del modelo (configuración de referencia con OpenAI).** Crear una credencial OpenAI API en n8n con la clave emitida por la cuenta de pruebas. Seleccionarla en el nodo OpenAI Chat Model de 00 y en los dos nodos OpenAI Chat Model de 06 D. Los JSON contienen el identificador `gpt-6-luna`; elegir un modelo que realmente esté habilitado en la cuenta de pruebas, compatible con herramientas y JSON estructurado. No pegar la clave en los prompts, Python, GitHub o archivos `.env` del repositorio. Los nodos Ollama desconectados se pueden dejar sin configurar.

Si el equipo prefiere Claude (Anthropic API), Gemini o un modelo local mediante Ollama, consultar la sección 9.5 de la [documentación técnica](DOCUMENTACION_TECNICA.md). Sustituir los tres nodos de modelo conectados en 00 y 06 D, configurar las credenciales o el servidor de inferencia y verificar la compatibilidad con herramientas y salida estructurada. Mantener los contratos HTTP y las ramas de aprobación. Repetir todas las pruebas de aceptación antes de utilizar la nueva configuración. Estas alternativas no se han validado integralmente en la versión final; recomendamos probar primero la configuración de referencia cuando sea posible.

**D. Disparadores y seguridad.** Mantener 04, 08 y las variantes 06 fuera de la prueba. En 03, el webhook de edición manual es experimental: deshabilitar el nodo Webhook si no se necesita, sin desconectar el disparador `When Executed by Another Workflow`. Si se conserva ese webhook, crear una credencial Header Auth propia y restringirlo a la red de pruebas. No publicar 04, que ofrece otra ruta de actualización. Mantener la instancia en localhost y no habilitar túneles públicos. Los webhooks de lectura y el chat no verifican identidad del propietario.

**E. Guardar y publicar.** Guardar los cuatro subflujos, publicar/activar los endpoints 07, 00 y 06 D según la interfaz de n8n. Revisar que el 00 devuelva la salida del último nodo (JSON sin streaming) y el 06 D use los nodos Chat de respuesta y aprobación. Copiar las URL de producción de ambos Chat Trigger; no usar `/webhook-test/`. Si el editor muestra errores por nodos experimentales, resolverlos o deshabilitarlos antes de publicar. En 06 D, verificar que `allowedOrigins` incluya el origen local del panel y de n8n.

## 5. Instalar Python y ejecutar las interfaces

Desde la raíz, crear un entorno virtual nuevo. No se distribuye el entorno del computador original.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Si no está disponible `py`, utilizar `python` de la versión apropiada. Las dependencias corresponden al entorno de desarrollo; si una versión exacta no está disponible en su índice corporativo, documentar el cambio y probar la compatibilidad. Los comandos con la ruta del intérprete evitan tener que activar el entorno.

### Ventana PowerShell 1: equipo de posventa

Sustituir la URL por la del Chat Trigger **06 D** publicada en la instalación propia. El identificador ilustrado no es válido por sí solo.

```powershell
$env:CHAT_ADMIN_WEBHOOK_URL = 'http://localhost:5678/webhook/REEMPLAZA_ID/chat'
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501 --server.address 127.0.0.1
```

Abrir `http://localhost:8501`. Comprobar Inicio, Tickets, Seguimiento y Asistente IA. La configuración mediante variable de entorno debe hacerse en la misma ventana que inicia Streamlit.

### Ventana PowerShell 2: cliente

Desde la raíz, cambiar a la carpeta del chat y copiar la plantilla de configuración.

```powershell
cd Chat_Cliente_Posventa_Demo
Copy-Item config_demo.ejemplo.ps1 config_demo.ps1
notepad config_demo.ps1
```

En el archivo local, asignar `CHAT_DEMO_WEBHOOK_URL` a la URL de producción de **00**, no 06 D. Para pruebas en el mismo computador, configurar `CHAT_DEMO_PUBLIC_URL` como `http://localhost:8502` (el QR no funcionará en un teléfono que escanee localhost) o dejarla vacía. Guardar y ejecutar:

```powershell
. .\config_demo.ps1
..\.venv\Scripts\python.exe -m streamlit run chat_cliente.py --server.port 8502 --server.address 127.0.0.1
```

También se puede ejecutar `iniciar_demo.ps1` si la política local de PowerShell permite scripts. No cambiar políticas corporativas para evitar bloqueos sin autorización. Abrir `http://localhost:8502`.

## 6. Pruebas de aceptación sugeridas

Usar información inventada: **Cliente Prueba**, **Proyecto Demostración**, torre 1, apartamento 101, humedad en pared del baño. Si el agente solicita otro dato, completarlo con información ficticia. No utilizar nombres ni direcciones de propietarios reales.

| Caso | Acción | Resultado que debe observarse |
|---|---|---|
| 1. Conexión | Enviar «Hola» al chat cliente. | Respuesta del agente sin error de API. |
| 2. Registro | Reportar la humedad y proporcionar los campos solicitados. | Ticket nuevo con radicado real de la tabla, estado Reportado. |
| 3. Consulta | Copiar ese radicado y preguntar por su estado. | Respuesta coherente con la tabla; sin inventar información. |
| 4. Panel | Abrir Tickets y Seguimiento del equipo. | El ticket aparece en las vistas y los indicadores. |
| 5. Agente interno | Consultar el radicado y pedir un resumen global. | Datos coherentes con las filas de prueba. |
| 6. Rechazo | Pedir cambio a En gestión y rechazar la aprobación. | El estado y el historial no cambian. |
| 7. Aprobación | Repetir la solicitud y aprobar. | Estado interno En gestión, visible En proceso; un movimiento en historial. |
| 8. Consistencia | Consultar el mismo radicado desde el cliente. | Estado actualizado, coherente con el panel. |
| 9. Sin cambios | Solicitar otra vez el mismo estado. | No se agrega un movimiento duplicado. |
| 10. Persistencia | Recargar el enlace de la sesión cliente. | Los mensajes previos se mantienen en SQLite. |
| 11. Caso inexistente | Consultar un radicado no registrado. | Respuesta de no encontrado, sin inventar caso. |

Registrar fecha, versión de n8n, modelo, resultado y evidencia de cada prueba. Usar los radicados generados por la tabla nueva. Si una petición de registro o actualización falla, comprobar primero `Executions` y las tablas; la escritura puede haber terminado aunque no haya llegado una respuesta.

## 7. Problemas frecuentes

| Síntoma | Comprobación |
|---|---|
| 404 del chat | Workflow publicado y URL de producción correcta. |
| Error de credencial / 401 / 429 | Credencial del proveedor, modelo habilitado, cupo, saldo, límites y conectividad. Para Ollama, verificar disponibilidad del servidor y recursos de cómputo. |
| Data Table no encontrada | Reasignar todos los nodos que usan las dos tablas. |
| Subflujo no encontrado | Reseleccionar el workflow de destino por nombre. |
| Panel sin registros | Probar `http://localhost:5678/webhook/tickets`, crear primero un ticket y revisar ejecución de 07. |
| iframe vacío | Verificar URL 06 D, origen permitido, publicación y configuración del navegador; usar el chat hospedado directamente para aislar el fallo. |
| Respuesta no reconocible | 00 debe devolver JSON final; revisar los nodos de respuesta. 06 D usa chat hospedado, no el conector experimental. |
| Error al actualizar | Revisar radicado, estado, aprobación, ejecución de 03 y persistencia antes de volver a enviar. |

## 8. Acceso remoto y siguiente fase

El repositorio es suficiente para compartir el código; no aloja los servicios. Para que el equipo de Jaramillo Mora permita acceso remoto en una prueba controlada, debe definir su propia infraestructura y sus propios dominios. Cloudflare Tunnel fue usado en la demo original, pero un dominio público o un QR no son autenticación. Configurar acceso corporativo, autenticación del panel y de APIs, permisos por rol y autorización por propietario antes de cualquier exposición. Si se adopta un túnel propio, configurar `WEBHOOK_URL`, `N8N_EDITOR_BASE_URL`, orígenes permitidos y URL pública del QR con HTTPS; consultar [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/). No utilizar las direcciones del equipo de estudiantes.

Para detener, usar `Ctrl+C` en las dos consolas de Streamlit y `docker compose stop n8n` desde la raíz. No utilizar `down -v` si se desea conservar las tablas y los workflows. Respaldar el volumen de forma privada.

**Antes de un piloto real:** validar protección de datos, políticas del proveedor de IA seleccionado, autenticación y auditoría, costos, pruebas de carga y recuperación, permisos, SLA y la posibilidad de integración con SAP. WhatsApp Business requiere una configuración y aprobación propias de Meta. Ninguno de estos servicios empresariales se incluye como integración productiva en esta entrega.

Documentación de referencia: [n8n](https://docs.n8n.io/), [Streamlit](https://docs.streamlit.io/), [OpenAI API](https://platform.openai.com/docs/), [Docker Compose](https://docs.docker.com/compose/).
