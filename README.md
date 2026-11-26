# LADRAMILLOS | Asistente de posventa con IA

**Proyecto Integrador I · Pontificia Universidad Javeriana Cali · 2026-2**  
Prototipo académico desarrollado para el reto de posventa de Jaramillo Mora Constructora.

Desarrollamos este prototipo para facilitar el registro y seguimiento de las solicitudes de posventa. Durante la exploración del reto encontramos que los propietarios necesitan conocer el avance de sus casos y que el personal requiere una forma más ágil de consultar y gestionar los registros. Nuestro objetivo es complementar el proceso existente, sin sustituir SAP ni decidir la cobertura de las garantías.

## Qué se puede hacer

| Cliente | Equipo de posventa |
|---|---|
| Reportar una afectación mediante el chat web. | Consultar tickets, indicadores e historial. |
| Recibir un número de radicado generado por el sistema. | Consultar casos individuales y solicitar resúmenes al agente. |
| Consultar el estado mediante el radicado. | Proponer un cambio de estado y aprobarlo o rechazarlo. |
| Recuperar los mensajes de su sesión de demostración. | Visualizar el seguimiento del caso y sus cambios registrados. |

El prototipo trabaja con datos de prueba. No está conectado a SAP ni constituye un canal oficial de atención. Los flujos de WhatsApp se incluyen como parte de la exploración técnica; no son necesarios para probar el chat web.

## Arquitectura

```mermaid
flowchart LR
    C[Cliente] --> S[Streamlit - Chat 8502]
    E[Equipo] --> A[Streamlit - Panel 8501]
    S --> N[n8n - Agente 00]
    S --> Q[(SQLite de conversaciones)]
    A --> I[n8n - Agente 06 D]
    A --> D[API Dashboard 07]
    N --> M[OpenAI API]
    I --> M
    N --> R[Registro y consulta]
    I --> H[Consulta e historial]
    I --> P[Aprobación de cambio]
    P --> U[Actualización 03]
    R --> T[(Data Tables)]
    H --> T
    U --> T
    D --> T
```

| Herramienta | Uso en el proyecto |
|---|---|
| Python 3.11 | Código de las interfaces, conexión HTTP y persistencia. |
| Streamlit | Aplicaciones web de cliente y equipo. |
| n8n | Orquestación de agentes, herramientas, reglas y webhooks. |
| OpenAI API | Modelo de lenguaje del agente de clientes, agente interno e intérprete de acción. |
| n8n Data Tables | Solicitudes y trazabilidad de cambios. |
| SQLite | Historial visible de conversaciones de cliente. |
| Docker Compose | Ejecución de n8n y volumen persistente. |
| pandas, requests, qrcode, Pillow | Tablas, peticiones HTTP y generación de recursos QR. |
| Cloudflare Tunnel | Publicación de la demo original; opcional para la instalación propia. |
| Ollama / Qwen 3 14B | Alternativa histórica, usada en flujos secundarios. |
| WhatsApp / Meta | Integración experimental; fuera del alcance de la prueba principal. |

## Empezar

Para ejecutar el prototipo se necesita Docker, Python, acceso a Internet y una credencial propia de OpenAI. La instalación comienza con la creación de dos Data Tables y la vinculación de los workflows en n8n. El repositorio no incluye claves ni datos de clientes.

1. Descargar el repositorio mediante **Code → Download ZIP**, o clonarlo desde GitHub.
2. Seguir [Guía de instalación y pruebas para Jaramillo Mora](GUIA_PRUEBAS_JARAMILLO.md), en orden.
3. Abrir las interfaces locales del [equipo](http://localhost:8501) y del [cliente](http://localhost:8502) tras iniciar los servicios.

El editor de n8n estará en `http://localhost:5678`. Estas direcciones funcionan únicamente en el computador que ejecuta los servicios. No son una demo alojada en GitHub.

## Contenido del repositorio

```text
app.py                          Entrada del panel administrativo
views/                          Inicio, Tickets, Asistente IA, Seguimiento
Chat_Cliente_Posventa_Demo/      Chat del cliente, recursos y SQLite (en ejecución)
workflows/                      13 flujos de n8n exportados en JSON
data/                          Esquemas y encabezados CSV de las dos tablas
docs/                          PDF, inventario y notas históricas
.streamlit/                    Tema y ejemplo de configuración
compose.yml                    Servicio Docker y volumen de n8n
requirements.txt               Dependencias directas de Python
.env.example                   Configuración opcional de Docker
.gitignore                     Exclusiones de secretos y datos locales
DOCUMENTACION_TECNICA.md       Diseño técnico, interfaces y limitaciones
GUIA_PRUEBAS_JARAMILLO.md      Instalación y protocolo de pruebas
ARCHIVOS_REPOSITORIO.md        Inventario y criterios de publicación
```

`conector_admin.py`, `persistencia_admin.py`, `Copias de Seguridad/` e `Integracion_Admin_Opcional/` corresponden a versiones de desarrollo. El panel actual usa el chat hospedado de n8n y no depende de ellos. Para instalar el prototipo, seguir la guía vigente y no las notas históricas.

## Documentación

- [Resumen del prototipo (PDF)](docs/Prototipo_Posventa_IA.pdf)
- [Documentación técnica](DOCUMENTACION_TECNICA.md)
- [Guía de instalación y pruebas](GUIA_PRUEBAS_JARAMILLO.md)
- [Inventario de workflows](docs/inventario_workflows.md)
- [Esquemas de datos](data/esquema_tablas.json)
- [Archivos y publicación en GitHub](ARCHIVOS_REPOSITORIO.md)

## Alcance y uso responsable

El prototipo está diseñado para pruebas con datos ficticios. La consulta por radicado no verifica la identidad del propietario, los webhooks de lectura no tienen autenticación y la confirmación del agente no equivale a autorización por rol. Antes de manejar datos reales o abrir el acceso remoto, se requieren controles de seguridad y protección de datos. El costo de OpenAI depende del consumo de la cuenta API utilizada.

## Equipo

Grupo LADRAMILLOS: Nicolás Romero, Juan José Castro, Juan Felipe Perafán Ramos, Juan Jesús Pantoja y Sebastián Mazo. Proyecto Integrador I, Facultad de Ingeniería y Ciencias, Pontificia Universidad Javeriana Cali.

El código se comparte como entrega académica. No se ha definido una licencia de redistribución; la visibilidad pública del repositorio no equivale a autorización de uso comercial ni a una licencia sobre marcas de terceros.
