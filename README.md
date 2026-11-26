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

El prototipo trabaja con datos de prueba. No está conectado a SAP ni constituye un canal oficial de atención. Los flujos de WhatsApp se incluyen como parte de la exploración técnica; no son necesarios para probar el chat web. Como mejora para una implementación empresarial, proponemos que el cliente pueda solicitar atención de un asesor humano si no está satisfecho con la respuesta del agente. Esta derivación aún no está implementada.

## Arquitectura

```mermaid
flowchart LR
    C[Cliente] --> S[Streamlit - Chat 8502]
    E[Equipo] --> A[Streamlit - Panel 8501]
    S --> N[n8n - Agente 00]
    S --> Q[(SQLite de conversaciones)]
    A --> I[n8n - Agente 06 D]
    A --> D[API Dashboard 07]
    N --> M[Modelo de lenguaje - OpenAI API en nuestra demo]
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
| OpenAI API | Proveedor de IA que utilizamos en la versión final del prototipo para el agente de clientes, el agente interno y el intérprete de acción. |
| n8n Data Tables | Solicitudes y trazabilidad de cambios. |
| SQLite | Historial visible de conversaciones de cliente. |
| Docker Compose | Ejecución de n8n y volumen persistente. |
| pandas, requests, qrcode, Pillow | Tablas, peticiones HTTP y generación de recursos QR. |
| Cloudflare Tunnel | Publicación de la demo original; opcional para la instalación propia. |
| Ollama / Qwen 3 14B | Alternativa local que exploramos durante el desarrollo y que se conserva en flujos secundarios. |
| WhatsApp / Meta | Integración experimental; fuera del alcance de la prueba principal. |

### Elección del modelo de IA

En la versión final del prototipo utilizamos la API de OpenAI, pero la arquitectura no está limitada a este proveedor. Al separar el modelo de lenguaje de la lógica de negocio en n8n, dejamos abierta la posibilidad de utilizar otros modelos según las necesidades de Jaramillo Mora, sin tener que rediseñar las interfaces ni la estructura de datos.

| Alternativa | Configuración en n8n | Consideraciones |
|---|---|---|
| OpenAI API | OpenAI Chat Model | Configuración utilizada en nuestra versión final. Requiere credenciales propias y tiene costos asociados al consumo. |
| Claude (Anthropic API) | Anthropic Chat Model | Alternativa en la nube. Requiere credenciales propias y revisar la compatibilidad del modelo seleccionado. |
| Google Gemini API | Google Gemini Chat Model | Alternativa en la nube. Requiere credenciales propias y pruebas de las herramientas del agente. |
| Modelos locales mediante Ollama (Qwen, entre otros) | Ollama Chat Model | Requiere recursos de cómputo adecuados y acceso al servidor local de inferencia desde n8n. No requiere una API comercial externa para la inferencia local. |

Para cambiar de proveedor, se deben sustituir o configurar los nodos de modelo de lenguaje en los workflows `00 - Prueba IA Local` (agente de clientes) y `06 - Agente Posventa D` (agente interno e intérprete de acción). Se conservan inicialmente los prompts, la memoria, las herramientas y las reglas de aprobación. El modelo elegido debe admitir llamadas a herramientas y, donde corresponda, salidas estructuradas. Puede ser necesario ajustar los prompts o parámetros y repetir las pruebas de registro, consulta, historial y actualización supervisada antes de dar por válido el cambio.

La elección depende del costo, la latencia, la calidad de las respuestas, la infraestructura disponible y las políticas de tratamiento de datos de la empresa. Las alternativas anteriores no se han validado todas con la versión final del prototipo; son opciones de adaptación, no integraciones listas para usar. Los nodos disponibles se pueden consultar en la [documentación oficial de n8n](https://docs.n8n.io/).

## Empezar

Para ejecutar el prototipo se necesita Docker, Python y un modelo de lenguaje compatible con n8n. La guía de instalación utiliza OpenAI porque corresponde a la configuración que empleamos en la versión final. Si se mantiene esta configuración, se requiere acceso a Internet y una credencial propia de OpenAI; si se elige otro proveedor o un modelo local, se deben adaptar los nodos y configurar sus respectivos requisitos. La instalación comienza con la creación de dos Data Tables y la vinculación de los workflows en n8n. El repositorio no incluye claves ni datos de clientes.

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

El prototipo está diseñado para pruebas con datos ficticios. La consulta por radicado no verifica la identidad del propietario, los webhooks de lectura no tienen autenticación y la confirmación del agente no equivale a autorización por rol. Antes de manejar datos reales o abrir el acceso remoto, se requieren controles de seguridad y protección de datos. Con un proveedor de IA en la nube, los costos dependen de las tarifas y el consumo de la cuenta API utilizada. Con un modelo local, se deben considerar los recursos de cómputo, la energía y el mantenimiento de la infraestructura. En ambos casos, se debe revisar el tratamiento de los datos antes de utilizar información real.

## Equipo

Grupo LADRAMILLOS: Nicolás Romero, Juan José Castro, Juan Felipe Perafán Ramos, Juan Jesús Pantoja y Sebastián Mazo. Proyecto Integrador I, Facultad de Ingeniería y Ciencias, Pontificia Universidad Javeriana Cali.

El código se comparte como entrega académica. No se ha definido una licencia de redistribución; la visibilidad pública del repositorio no equivale a autorización de uso comercial ni a una licencia sobre marcas de terceros.
