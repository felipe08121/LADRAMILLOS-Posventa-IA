# Documentación técnica — Asistente de IA para posventa

**LADRAMILLOS | Proyecto Integrador I | Pontificia Universidad Javeriana Cali**  
**Reto:** Jaramillo Mora Constructora · **Versión documental:** 2.2 · **Fecha:** 26 de noviembre de 2026

Este documento reúne la arquitectura, el código, los flujos de n8n y las condiciones de operación del prototipo que desarrollamos en Proyecto Integrador I. Trabajamos con datos ficticios y sin conexión a los sistemas productivos de Jaramillo Mora.

**Repositorio:** [LADRAMILLOS-Posventa-IA](https://github.com/felipe08121/LADRAMILLOS-Posventa-IA). La versión descrita corresponde al código y los workflows de la entrega de noviembre de 2026. Los apartados de seguridad y evolución indican qué queda pendiente para una implementación empresarial.

Para instalar el sistema desde cero, seguir la [guía de instalación y pruebas](GUIA_PRUEBAS_JARAMILLO.md). El [README](README.md) presenta las funcionalidades y el contenido del repositorio.

## Contenido

- [1. Propósito, alcance y actores](#1-propósito-alcance-y-actores)
- [2. Arquitectura del sistema](#2-arquitectura-del-sistema)
- [3. Organización del repositorio y del código](#3-organización-del-repositorio-y-del-código)
- [4. Inventario y dependencias de los workflows](#4-inventario-y-dependencias-de-los-workflows)
- [5. Agente del cliente y registro de solicitudes](#5-agente-del-cliente-y-registro-de-solicitudes)
- [6. Agente interno y actualización supervisada](#6-agente-interno-y-actualización-supervisada)
- [7. Datos, persistencia y estados](#7-datos-persistencia-y-estados)
- [8. Contratos de comunicación e interfaces](#8-contratos-de-comunicación-e-interfaces)
- [9. Despliegue, dependencias y configuración](#9-despliegue-dependencias-y-configuración)
- [10. Seguridad y privacidad](#10-seguridad-y-privacidad)
- [11. Pruebas y criterios de aceptación](#11-pruebas-y-criterios-de-aceptación)
- [12. Operación, diagnóstico y mantenimiento](#12-operación-diagnóstico-y-mantenimiento)
- [13. Decisiones técnicas y evolución hacia un piloto](#13-decisiones-técnicas-y-evolución-hacia-un-piloto)
- [14. Referencias técnicas](#14-referencias-técnicas)

## 1. Propósito, alcance y actores

Durante la exploración del reto identificamos dificultades en la comunicación entre los propietarios y el área de posventa. Por eso desarrollamos un prototipo con el que el propietario puede reportar una afectación y consultar el estado de su caso. El equipo de posventa dispone de herramientas para revisar solicitudes y actualizar sus estados con confirmación previa.

Organizamos el sistema en dos aplicaciones: el chat de clientes y el panel administrativo. En las dos, el modelo de lenguaje interpreta los mensajes y n8n ejecuta las operaciones sobre datos estructurados. El estado oficial de cada solicitud dentro del prototipo se lee de las tablas, no de la memoria del agente.

| Actor | Interacción prevista en el prototipo | Límite |
|---|---|---|
| Cliente o residente | Reportar una afectación, recibir un radicado y consultar su estado. | No dispone de herramienta para modificar estados. |
| Personal de posventa | Consultar solicitudes, historial, indicadores y solicitar cambios de estado. | La rama principal de escritura exige una confirmación en el chat. |
| Administrador técnico | Configurar n8n, modelos, tablas, conexiones y servicios. | La administración de la instalación es independiente del rol operativo del chat. |

Implementamos el registro, la consulta, el historial de cambios, el panel de seguimiento y la actualización supervisada con datos de prueba. Quedan fuera de esta versión la decisión sobre garantía, la programación de visitas, la asignación de técnicos, la autenticación corporativa y la integración con SAP. Los flujos de WhatsApp son experimentales.

## 2. Arquitectura del sistema

La arquitectura se describe en varios niveles, desde los actores hasta el despliegue local (C4 y arc42 [1, 2]). Los diagramas representan las conexiones del prototipo. Las líneas discontinuas indican dependencias auxiliares o integraciones pendientes, según cada figura.

### 2.1 Contexto

```mermaid
flowchart LR
    C["Cliente / residente"] -->|"Reportar y consultar"| P["Demostrador LADRAMILLOS"]
    E["Equipo de posventa"] -->|"Consultar y gestionar"| P
    A["Administrador técnico"] -->|"Configurar y mantener"| P
    P <-->|"Inferencia de lenguaje"| O["OpenAI API"]
    P -.->|"Integración futura; no conectada"| S["SAP"]
    W["WhatsApp / Meta"] -.->|"Canal experimental"| P
```

**Figura 1.** Contexto del sistema y sus actores. OpenAI es el proveedor externo que utilizamos en la configuración de referencia de los agentes principales; puede sustituirse por un modelo compatible (véase la sección 9.5). SAP no recibe ni devuelve información en el prototipo.

### 2.2 Contenedores y servicios

```mermaid
flowchart TB
    subgraph U["Interacción"]
        C["Navegador cliente"]
        E["Navegador equipo"]
    end
    subgraph H["Computador anfitrión"]
        S1["Streamlit cliente :8502"]
        S2["Streamlit equipo :8501"]
        B[("SQLite: conversaciones")]
        subgraph D["Docker: n8n"]
            N["Workflows y Chat Trigger :5678"]
            T[("Data Tables: tickets e historial")]
        end
    end
    O["OpenAI API"]
    C <-->|"HTTP local"| S1
    E <-->|"HTTP local"| S2
    S1 <-->|"POST /chat; JSON"| N
    S1 <-->|"sqlite3"| B
    S2 <-->|"GET tickets / historial"| N
    E <-->|"Chat hospedado dentro del iframe"| N
    N <-->|"Nodos Data Table"| T
    N <-->|"HTTPS; modelo y herramientas"| O
```

**Figura 2.** Arquitectura lógica de la versión pública. Streamlit se ejecuta en el anfitrión; solo n8n se inicia con Docker Compose. El iframe administrativo comunica el navegador directamente con el chat hospedado de n8n, a diferencia del chat cliente, cuyo POST se realiza desde Python.

### 2.3 Responsabilidad de cada tecnología

| Tecnología | Responsabilidad concreta | No se utiliza para |
|---|---|---|
| Python | Aplicaciones de presentación, comunicación HTTP, procesamiento visual de datos y SQLite. | Entrenar el modelo o implementar la lógica completa de los agentes. |
| Streamlit | Navegación, chat de clientes, panel, tablas, gráficos y seguimiento. | Sustituir el almacenamiento operativo de n8n. |
| n8n | Disparadores, agentes, herramientas, expresiones, validaciones y subflujos de negocio. | Gestionar por sí solo identidad empresarial o garantía de vivienda. |
| OpenAI API | Proveedor utilizado en nuestra versión final para la interpretación conversacional y, en 06 D, clasificación estructurada de la acción. | Ser la base de datos o decidir unilateralmente cambios de estado. |
| Data Tables | Almacenamiento de solicitudes y movimientos. | Almacenar todo el diálogo del cliente. |
| SQLite | Persistencia local de mensajes del chat cliente. | Ser la base de datos de tickets. |
| Docker Compose | Reproducción de la instancia de n8n y montaje del volumen persistente. | Empaquetar actualmente las dos aplicaciones Python. |
| Cloudflare Tunnel | Acceso externo utilizado durante la demostración original. | Autenticar usuarios por el solo hecho de utilizar un dominio. No es necesario para la prueba local. |
| Ollama | Modelos locales de las variantes históricas y experimentales. | Ejecutar los agentes principales 00 y 06 D en la configuración publicada. |
| Git / GitHub | Versionamiento y transferencia del código y documentación. | Alojamiento de la aplicación en ejecución. |

## 3. Organización del repositorio y del código

### 3.1 Estructura de carpetas

Los archivos de arranque y configuración están en la raíz. Las versiones anteriores se mantienen en el repositorio para consultar decisiones y pruebas de desarrollo, pero no hacen parte de la instalación principal.

```text
LADRAMILLOS-Posventa-IA/
├── app.py                          # Entrada del panel de equipo
├── views/
│   ├── inicio.py                    # Resumen y actividad
│   ├── tickets.py                   # Indicadores, filtros, detalle y CSV
│   ├── asistente.py                 # iframe del agente interno 06 D
│   └── seguimiento.py               # Línea de tiempo y estado por radicado
├── Chat_Cliente_Posventa_Demo/
│   ├── chat_cliente.py              # Entrada de la aplicación cliente
│   ├── demo_backend.py              # Contrato HTTP con n8n
│   ├── persistencia_chat.py         # Almacenamiento local de conversaciones
│   ├── iniciar_demo.ps1             # Arranque en Windows
│   ├── config_demo.ejemplo.ps1       # Variables de ejemplo
│   ├── requirements_demo.txt        # Dependencias de la demo
│   ├── .streamlit/config.toml       # Tema y configuración
│   ├── assets/                     # Avatar, fondo e icono de envío
│   ├── Integracion_Admin_Opcional/  # Variante de panel con QR
│   └── *.md                        # Guías y antecedentes del cliente
├── workflows/                       # 13 archivos JSON exportados de n8n
├── data/
│   ├── esquema_tablas.json           # Columnas y tipos de las Data Tables
│   ├── tickets_posventa.csv          # Plantilla de encabezados
│   └── historial_posventa.csv        # Plantilla de encabezados
├── .streamlit/
│   ├── config.toml                   # Configuración del equipo
│   └── secrets.example.toml          # Ejemplo del conector experimental
├── compose.yml                       # Servicio n8n y volumen
├── .env.example                      # Parámetros de Compose
├── .gitignore                        # Exclusiones de publicación
├── requirements.txt                  # Dependencias de Python
├── conector_admin.py                  # Conector alternativo; no activo
├── persistencia_admin.py              # Persistencia alternativa; no activa
├── Copias de Seguridad/               # Tres archivos Python históricos
├── docs/
│   ├── Prototipo_Posventa_IA.pdf
│   ├── inventario_workflows.md
│   └── historico/                    # Notas de continuidad 11 y 12 de noviembre
├── README.md
├── DOCUMENTACION_TECNICA.md
├── GUIA_PRUEBAS_JARAMILLO.md
└── ARCHIVOS_REPOSITORIO.md
```

No incluimos el entorno `.venv/`, los directorios de datos locales `datos_demo/` y `datos_admin/`, las credenciales ni el volumen Docker. SQLite crea su carpeta de datos durante la ejecución. El panel principal no depende de `Copias de Seguridad/` ni de `Integracion_Admin_Opcional/`.

### 3.2 Componentes Python: dependencias y puntos de entrada

```mermaid
flowchart TD
    subgraph A["Aplicación administrativa"]
        APP["app.py: st.navigation"]
        IN["views/inicio.py"]
        TI["views/tickets.py"]
        AS["views/asistente.py"]
        SE["views/seguimiento.py"]
        APP --> IN
        APP --> TI
        APP --> AS
        APP --> SE
    end
    subgraph C["Aplicación de cliente"]
        CHAT["chat_cliente.py"]
        HTTP["demo_backend.py"]
        SQL["persistencia_chat.py"]
        IMG["assets"]
        CHAT --> HTTP
        CHAT --> SQL
        CHAT --> IMG
    end
    API["07 - API Dashboard"]
    AG["06 D - Chat hospedado"]
    CL["00 - Chat Trigger"]
    DB[("SQLite")]
    IN --> API
    TI --> API
    SE --> API
    AS --> AG
    HTTP --> CL
    SQL --> DB
```

**Figura 3.** Mapa de dependencias de las aplicaciones principales. Las vistas administrativas son scripts de Streamlit, no clases ni una API Python independiente. Las flechas hacia n8n representan comunicación en tiempo de ejecución.

| Archivo | Responsabilidad y elementos relevantes |
|---|---|
| [`app.py`](app.py) | Configura el estilo y registra Inicio, Tickets, Asistente IA y Seguimiento mediante `st.Page`, `st.navigation` y `pagina.run()`. |
| [`views/inicio.py`](views/inicio.py) | Obtiene las dos tablas por HTTP, convierte a DataFrames, ordena el historial y selecciona el caso destacado por el movimiento reciente o el ID más alto. Presenta hasta seis movimientos recientes. Funciones: `texto`, `formatear_fecha`, `obtener_iniciales`. |
| [`views/tickets.py`](views/tickets.py) | Lee tickets, presenta distribución por estado y barras, permite buscar y filtrar por estado/proyecto, seleccionar un caso, consultar historial y exportar CSV. Funciones: `estado_visible`, `render_dona`, `render_barras`, `html_indicadores`, `html_text`, `fecha_legible`, `inmueble`. Los indicadores se calculan antes de los filtros; la descarga se construye desde `df`, no desde `df_filtrado`. |
| [`views/asistente.py`](views/asistente.py) | Lee `CHAT_ADMIN_WEBHOOK_URL` mediante `os.getenv` y muestra el chat de 06 D en un iframe. Si falta la URL, muestra advertencia y detiene la vista. |
| [`views/seguimiento.py`](views/seguimiento.py) | Selección por radicado, acepta el parámetro de consulta `radicado`, consulta historial y representa el progreso del caso. Funciones: `limpio`, `fecha_partes`, `indice_estado`. La traducción de estados a etapas visuales no modifica las tablas. |
| [`chat_cliente.py`](Chat_Cliente_Posventa_Demo/chat_cliente.py) | Gestiona sesión, presentación, mensajes, QR, tarjetas y llamada al backend. `detectar_tarjeta` reconoce un radicado y un estado en texto; `html_tarjeta` genera la tarjeta visual; `activar_sesion` e `iniciar_chat` gestionan la conversación. |
| [`demo_backend.py`](Chat_Cliente_Posventa_Demo/demo_backend.py) | `validar_webhook`, `enviar_a_n8n`, `extraer_respuesta` y excepción `ErrorChat`. Construye la petición y maneja respuestas HTTP/JSON. |
| [`persistencia_chat.py`](Chat_Cliente_Posventa_Demo/persistencia_chat.py) | `id_nuevo`, `id_valido`, `conectar`, `cargar_o_crear_conversacion`, `agregar_mensaje`. Crea y consulta SQLite mediante consultas parametrizadas. |
| [`conector_admin.py`](conector_admin.py) / [`persistencia_admin.py`](persistencia_admin.py) | Implementaciones anteriores de conector y persistencia administrativa. La vista principal actual no los invoca. |

Para cambiar el diseño, editar las vistas o `chat_cliente.py`. Las peticiones HTTP del cliente se concentran en `demo_backend.py`; las reglas de registro y actualización se mantienen en los workflows. Así evitamos duplicar la lógica de negocio en el frontend.

### 3.3 Ciclo de ejecución del chat cliente

```mermaid
flowchart TD
    A["Abrir página Streamlit"] --> B{"¿Sesión válida en URL?"}
    B -->|No| C["Generar ID aleatorio"]
    B -->|Sí| D["Cargar historial SQLite"]
    C --> D
    D --> E["Mostrar mensajes y entrada"]
    E --> F["Usuario envía texto"]
    F --> G["Guardar mensaje y marcar pendiente"]
    G --> H["st.rerun: mostrar espera"]
    H --> I["enviar_a_n8n"]
    I --> J{"¿Respuesta válida?"}
    J -->|Sí| K["Guardar respuesta"]
    J -->|No| L["Guardar aviso de error"]
    K --> M["Limpiar pendiente y rerun"]
    L --> M
    M --> E
```

**Figura 4.** Ciclo de la interfaz de cliente. La ejecución de Streamlit vuelve a recorrer el script tras interacciones; `st.session_state` mantiene estado de interfaz entre reruns [5]. SQLite aporta la recuperación de mensajes tras recargar el enlace. El chat muestra hasta 120 mensajes recientes; no es un límite de retención de la base de datos. La llamada HTTP es síncrona y no existe una cola duradera de mensajes pendientes.

## 4. Inventario y dependencias de los workflows

Exportamos 13 workflows con 122 nodos, incluidos los flujos principales y las versiones de prueba. Los JSON contienen las conexiones, expresiones y prompts. Para compartirlos, retiramos las credenciales, los datos fijados (`pinData`) y las referencias a las tablas originales, y generamos nuevos IDs de webhook. Conservamos los IDs de los workflows para facilitar la asociación de subflujos; al importar, comprobar que cada referencia apunta a la instalación nueva. Los flujos quedan inactivos hasta configurarlos.

| Workflow | Nodos | Responsabilidad | Clasificación |
|---|---:|---|---|
| [00 - Prueba IA Local](workflows/00%20-%20Prueba%20IA%20Local.json) | 7 | Agente conversacional de cliente, registro y consulta. | Principal |
| [01 - Registrar Solicitud](workflows/01%20-%20Registrar%20Solicitud.json) | 5 | Inserción, generación de radicado y respuesta. | Principal |
| [02 - Consultar Solicitud](workflows/02%20-%20Consultar%20Solicitud.json) | 5 | Consulta de información por radicado. | Principal |
| [03 - Actualizar Solicitud](workflows/03%20-%20Actualizar%20Solicitud.json) | 14 | Validación de estado, actualización e historial. Incluye webhook experimental. | Principal como subflujo |
| [04 - Gestión Posventa](workflows/04%20-%20Gesti%C3%B3n%20Posventa.json) | 2 | Formulario auxiliar de actualización. | Opcional, no activar en prueba principal |
| [05 - Consultar Historial](workflows/05%20-%20Consultar%20Historial.json) | 6 | Consulta y agrupación de movimientos. | Principal |
| [06 - Agente Posventa D](workflows/06%20-%20Agente%20Posventa%20D.json) | 19 | Agente interno, intérprete y aprobación. | Principal |
| [07 - API Dashboard](workflows/07%20-%20API%20Dashboard.json) | 6 | Endpoints de lectura para panel y agente interno. | Principal |
| [06 - Agente Posventa](workflows/06%20-%20Agente%20Posventa.json) | 9 | Versión anterior con Ollama y aprobación como herramienta. | Histórico |
| [06 - Agente Posventa - Prueba Respuesta](workflows/06%20-%20Agente%20Posventa%20-%20Prueba%20Respuesta.json) | 17 | Variante de prueba de salida; agente conectado directamente a Chat1. | Experimental |
| [06 - Agente Posventa API Streamlit](workflows/06%20-%20Agente%20Posventa%20API%20Streamlit.json) | 18 | Variante con entrada POST y chat, mediante Ollama. | Experimental |
| [08 - WhatsApp](workflows/08%20-%20WhatsApp.json) | 9 | Canal Meta, agente Ollama y herramientas de cliente. | Experimental |
| [08 - WhatsApp Respaldo](workflows/08%20-%20WhatsApp%20Respaldo.json) | 5 | Alternativa anterior con cadena LLM. | Respaldo |

La instalación principal utiliza siete flujos (62 nodos). Los seis restantes corresponden a versiones de prueba y respaldos. Algunos JSON contienen nodos desconectados que no intervienen en la ejecución.

```mermaid
flowchart LR
    C["00 Cliente"] -->|"registrar_solicitud"| R["01 Registrar"]
    C -->|"consultar_solicitud"| Q["02 Consultar"]
    A["06 D Equipo"] -->|"consultar_solicitud"| Q
    A -->|"consultar_historial"| H["05 Historial"]
    A -->|"consultar_todas_solicitudes: HTTP"| D["07 Dashboard"]
    A -->|"Solo tras aprobación"| U["03 Actualizar"]
    F["04 Formulario opcional"] -.-> U
    W["08 WhatsApp experimental"] -.-> R
    W -.-> Q
    P["Panel Streamlit"] --> D
    R --> T[("tickets_posventa")]
    Q --> T
    U --> T
    U --> I[("historial_posventa")]
    H --> I
    D --> T
    D --> I
```

**Figura 5.** Dependencias funcionales principales. Las variantes de 06 no se incluyen en el diagrama para evitar confundirlas con 06 D; sus dependencias y nodos quedan disponibles en los JSON originales. Los nodos que invocan subflujos dependen de sus esquemas de entrada, de los IDs seleccionados en la instalación y de sus nombres de referencia.

## 5. Agente del cliente y registro de solicitudes

### 5.1 Configuración de 00

```mermaid
flowchart LR
    T["When chat message received"] --> A["AI Agent"] --> O["Salida del último nodo"]
    M["OpenAI Chat Model"] -.->|"ai_languageModel"| A
    S["Simple Memory: 10" ] -.->|"ai_memory"| A
    R["registrar_solicitud: 01"] -.->|"ai_tool"| A
    Q["consultar_solicitud: 02"] -.->|"ai_tool"| A
```

**Figura 6.** Estructura de 00. El nodo Ollama existente en el archivo no está conectado al agente. El Chat Trigger utiliza modo webhook, con respuesta `lastNode`. El modelo interpreta la solicitud y decide si necesita una herramienta; la ejecución efectiva se realiza en el subflujo correspondiente.

El prompt del sistema y las descripciones de las herramientas están en el JSON. En el editor de n8n, abrir AI Agent, revisar System Message y consultar la configuración de cada herramienta. `$fromAI(...)` extrae los datos de la conversación; `session_id` proviene de `When chat message received`. El cliente solo tiene herramientas de registro y consulta. Esta separación no reemplaza los permisos de acceso.

| Herramienta | Entradas | Resultado |
|---|---|---|
| `registrar_solicitud` | `nombre_cliente`, `proyecto`, `torre_etapa`, `apartamento`, `problema`, `ubicacion`, `session_id`. | Radicado y estado inicial cuando se registra el caso. |
| `consultar_solicitud` | `radicado`. | Información del registro y su estado visible, o mensaje de no encontrado. |

### 5.2 Registro en 01

```mermaid
flowchart TD
    A["When Executed by Another Workflow"] --> B["Insert row: tickets_posventa"]
    B --> C["Generar radicado a partir de id"]
    C --> D["Update row(s): guardar radicado"]
    D --> E["Respuesta registro: success, radicado, estado"]
```

**Figura 7.** Nodos y orden de escritura del registro. El primer nodo Data Table guarda los datos del inmueble y de la afectación con `estado_interno = Generado`, `estado_cliente = Reportado` y `canal = Chat`. Después se genera el identificador mediante la expresión JavaScript de n8n:

```javascript
'JM-' + String($json.id).padStart(4, '0')
```

Por ejemplo, el ID 12 produce `JM-0012`. El radicado depende del ID asignado por la tabla; no debe asumirse que la numeración coincide entre instalaciones. El segundo nodo actualiza la fila por ID. La respuesta contiene `success`, `radicado` y `estado`.

La inserción y la asignación del radicado se ejecutan por separado. Si falla la segunda operación, puede quedar una fila incompleta; el endpoint 07 excluye las filas sin radicado. El flujo 01 todavía no incluye una transacción para ambos pasos, validación exhaustiva de campos obligatorios ni una clave de idempotencia. Tampoco registra un evento inicial en `historial_posventa`: el flujo 03 escribe los cambios de estado. Son puntos pendientes para una integración empresarial.

### 5.3 Secuencia de atención y registro

```mermaid
sequenceDiagram
    actor C as Cliente
    participant S as Streamlit cliente
    participant B as SQLite
    participant A as n8n 00
    participant M as OpenAI
    participant R as n8n 01
    participant T as tickets_posventa
    C->>S: Reportar afectación
    S->>B: Guardar mensaje
    S->>A: POST chatInput, sessionId
    A->>M: Interpretar contexto y herramientas
    alt Faltan datos
        M-->>A: Pregunta de aclaración
    else Datos suficientes según el agente
        M-->>A: Invocar registrar_solicitud
        A->>R: Campos de la solicitud
        R->>T: Insertar fila
        T-->>R: ID asignado
        R->>T: Guardar radicado
        R-->>A: success, radicado, estado
        A->>M: Resultado de herramienta
        M-->>A: Respuesta conversacional
    end
    A-->>S: JSON del último nodo
    S->>B: Guardar respuesta
    S-->>C: Mensaje y tarjeta si corresponde
```

**Figura 8.** Secuencia representativa del registro; la conversación puede requerir varios turnos y llamadas al modelo. No se garantiza un número fijo de invocaciones por mensaje. La tarjeta no consulta directamente la base: reconoce patrones del texto generado, por lo que una respuesta mal formulada puede impedir que aparezca o mostrar información incorrecta. La referencia verificable sigue siendo la fila de n8n.

### 5.4 Consulta en 02 y 05

```mermaid
flowchart TD
    A["02: entrada radicado"] --> B["Get row(s) tickets"] --> C{"¿Existe radicado?"}
    C -->|Sí| D["Respuesta consulta"]
    C -->|No| E["Respuesta no encontrada"]
    F["05: entrada radicado"] --> G["Get row(s) historial"] --> H{"¿Hay movimientos?"}
    H -->|Sí| I["Aggregate: historial"] --> J["Respuesta historial"]
    H -->|No| K["Respuesta sin historial"]
```

**Figura 9.** Consulta operativa e historial. Los nodos `Get row(s)` de 02 y 05 tienen `alwaysOutputData` habilitado para permitir que el flujo evalúe la ausencia de registros. 02 retorna el estado visible junto con los datos de la vivienda. 05 agrupa los movimientos y los devuelve en el campo `historial`; no debe interpretarse la ausencia de movimientos como prueba de inexistencia de la solicitud.

## 6. Agente interno y actualización supervisada

### 6.1 Configuración de 06 D

El agente del equipo consulta solicitudes individuales, historial y listados globales. Añadimos una segunda etapa, `Interpretar acción`, para distinguir una respuesta conversacional de una orden de modificación.

```mermaid
flowchart TD
    T["When chat message received"] --> A["AI Agent"]
    M["OpenAI Chat Model"] -.-> A
    S["Simple Memory: 10"] -.-> A
    Q["consultar_solicitud: 02"] -.-> A
    H["consultar_historial: 05"] -.-> A
    G["consultar_todas_solicitudes: GET 07"] -.-> A
    A --> I["Interpretar acción: Chain LLM"]
    M2["OpenAI Chat Model2"] -.-> I
    P["Structured Output Parser"] -.-> I
    I --> X{"Tipo de acción"}
    X -->|responder| R["Chat: texto del AI Agent"]
    X -->|actualizar_solicitud| V["Aprobar actualización: sendAndWait"]
    V --> Y{"¿Aprobado?"}
    Y -->|Sí| W["Call 03"] --> C["Respuesta actualización"]
    Y -->|No| N["Respuesta rechazo"]
```

**Figura 10.** Flujo principal del agente interno. Los dos nodos Ollama del JSON están desconectados. La consulta global es una herramienta HTTP de solo lectura que solicita `/webhook/tickets` desde el mismo contenedor de n8n.

El Structured Output Parser exige cuatro campos de tipo `string`:

| Campo | Restricción y significado |
|---|---|
| `accion` | `responder` o `actualizar_solicitud`. |
| `mensaje` | Texto asociado a la decisión interpretada. |
| `radicado` | Identificador de la solicitud, o vacío cuando no aplica. |
| `estado_interno` | Vacío o uno de los cinco estados internos admitidos. |

Ejemplo de salida del intérprete (no es un endpoint HTTP):

```json
{
  "accion": "actualizar_solicitud",
  "mensaje": "Se propone cambiar el estado a En gestión.",
  "radicado": "JM-0012",
  "estado_interno": "En gestión"
}
```

La ruta `responder` utiliza la salida textual del AI Agent. La rama de modificación presenta el radicado y el estado propuesto, bloquea la entrada mientras se solicita aprobación y evalúa `$json.data.approved`. Si se aprueba, usa los valores de `Interpretar acción` para ejecutar 03. Si se rechaza, devuelve un mensaje sin ejecutar dicho subflujo. El parser valida forma y valores enumerados; no verifica la identidad del empleado, ni la legitimidad del cambio en términos de negocio.

### 6.2 Actualización de estado en 03

```mermaid
flowchart TD
    A["Entrada desde otro workflow"] --> B["Preparar estados"]
    X["POST experimental con Header Auth"] -.-> Y["Edit Fields"] -.-> B
    B --> C{"Estado interno válido?"}
    C -->|No| D["success false: estado inválido"]
    C -->|Sí| E["Get row(s) por radicado"]
    E --> F{"¿Existe?"}
    F -->|No| G["success false: no encontrado"]
    F -->|Sí| H{"¿Estado cambió?"}
    H -->|No| I["success true; updated false"]
    H -->|Sí| J["Update row(s): interno y visible"]
    J --> K["Registrar historial"]
    K --> L["success true; updated true"]
```

**Figura 11.** Validación y escritura del subflujo 03. La entrada principal tiene dos campos: `radicado` y `estado_interno`. `Preparar estados` determina el estado visible mediante un mapa fijo. `Estado válido?` permite únicamente los cinco valores del catálogo. La comparación con el estado anterior evita repetir un movimiento cuando el estado ya coincide. Si existe cambio, se actualiza la fila y se registra el movimiento con los valores anteriores y nuevos.

El flujo 03 admite cinco estados, pero no obliga a seguir una secuencia: permite saltar etapas o regresar a una anterior. Además, actualiza el ticket y después escribe el historial, sin una transacción compartida. Si falla la segunda escritura, los datos pueden quedar inconsistentes. Queda pendiente corregir el mensaje `Respuesta estado inválido`, que todavía menciona únicamente Generado y En gestión.

El webhook POST de 03 y el formulario 04 son rutas experimentales que pueden eludir la aprobación de 06 D. Mantenerlas sin exposición en la prueba principal. El historial asigna el actor fijo `Personal Posventa`, no la identidad del empleado. Revisar también el nodo `Registrar historial`: referencia `When Executed by Another Workflow`, que no pertenece a la rama iniciada por el webhook.

### 6.3 Secuencia de aprobación y trazabilidad

```mermaid
sequenceDiagram
    actor E as Personal de posventa
    participant A as n8n 06 D
    participant M as OpenAI
    participant U as n8n 03
    participant T as tickets_posventa
    participant H as historial_posventa
    E->>A: Solicitar cambio de estado
    A->>M: Responder e interpretar acción
    M-->>A: Acción estructurada
    A-->>E: Mostrar radicado y estado propuesto
    alt Rechazo
        E->>A: Rechazar
        A-->>E: No se realizaron cambios
    else Aprobación
        E->>A: Aprobar
        A->>U: radicado, estado_interno
        U->>T: Buscar registro y validar cambio
        alt Estado diferente y caso válido
            U->>T: Actualizar estados
            U->>H: Insertar movimiento
            U-->>A: success true, updated true
        else Caso inválido o sin cambio
            U-->>A: Resultado correspondiente
        end
        A-->>E: Confirmación o mensaje de resultado
    end
```

**Figura 12.** Secuencia del camino de modificación. La aprobación es una interacción explícita del prototipo, no una firma digital ni autorización basada en roles. El uso normal de 06 D puede consumir varias invocaciones de IA y se debe medir por interacción completa.

## 7. Datos, persistencia y estados

### 7.1 Modelo de información operativa

El [esquema de tablas](data/esquema_tablas.json) contiene las columnas definidas en los nodos Data Table de los workflows. Incluimos CSV con encabezados, no las filas almacenadas en el volumen de n8n. Para una instalación nueva, crear las tablas vacías y seleccionar sus nuevos identificadores en los nodos.

```mermaid
erDiagram
    TICKETS_POSVENTA ||--o{ HISTORIAL_POSVENTA : "relación lógica por radicado"
    TICKETS_POSVENTA {
        int id PK
        string radicado
        string session_id
        string nombre_cliente
        string proyecto
        string torre_etapa
        string apartamento
        string problema
        string ubicacion
        string estado_interno
        string estado_cliente
        string canal
        datetime createdAt
        datetime updatedAt
    }
    HISTORIAL_POSVENTA {
        int id PK
        string radicado
        string tipo_evento
        string estado_interno_anterior
        string estado_interno_nuevo
        string estado_cliente_anterior
        string estado_cliente_nuevo
        string actor
        string detalle
        string fecha
        datetime createdAt
        datetime updatedAt
    }
```

**Figura 13.** Modelo lógico de datos operativos. La cardinalidad representa la relación esperada entre una solicitud y sus movimientos; no implica que exista una restricción de clave foránea o unicidad implementada en n8n. Los campos `id`, `createdAt` y `updatedAt` son administrados por n8n y no se deben duplicar como columnas personalizadas.

**Diccionario de `tickets_posventa`:**

| Campo | Tipo | Descripción / origen |
|---|---|---|
| `radicado` | String | Código `JM-` generado por el subflujo 01 a partir del ID de la fila. |
| `session_id` | String | ID conversacional proveniente del Chat Trigger. No acredita identidad del cliente. |
| `nombre_cliente` | String | Nombre suministrado por el usuario. |
| `proyecto` | String | Proyecto habitacional reportado. |
| `torre_etapa` | String | Torre, bloque o etapa indicada por el usuario. |
| `apartamento` | String | Identificador de la unidad de vivienda; string para preservar ceros o letras. |
| `problema` | String | Descripción de la afectación. |
| `ubicacion` | String | Lugar donde se presenta el problema en el inmueble. |
| `estado_interno` | String | Etapa operativa del caso. |
| `estado_cliente` | String | Etapa comunicada al propietario. |
| `canal` | String | Origen del caso; 01 escribe actualmente el literal `Chat`. |

**Diccionario de `historial_posventa`:**

| Campo | Tipo | Descripción / origen |
|---|---|---|
| `radicado` | String | Referencia lógica al ticket. |
| `tipo_evento` | String | 03 escribe `Cambio de estado`. |
| `estado_interno_anterior` | String | Valor antes de actualizar. |
| `estado_interno_nuevo` | String | Valor solicitado y validado. |
| `estado_cliente_anterior` | String | Estado visible anterior. |
| `estado_cliente_nuevo` | String | Estado visible resultante del mapa de estados. |
| `actor` | String | Etiqueta fija `Personal Posventa`. |
| `detalle` | String | 03 escribe `Actualización desde Gestión Posventa`. |
| `fecha` | String | Fecha ISO producida por `$now.toISO()`. |

Las 20 columnas personalizadas de las dos tablas son de tipo String. El historial de cambios y las conversaciones del cliente se almacenan por separado; los mensajes no funcionan como registro de auditoría operativa.

### 7.2 Catálogo de estados y presentación

| Orden visual | Estado interno | Estado visible al cliente | Significado orientativo |
|---:|---|---|---|
| 1 | Generado | Reportado | La solicitud fue registrada. |
| 2 | En gestión | En proceso | Se encuentra en gestión. |
| 3 | Inspección | Inspección | Etapa de revisión. |
| 4 | Ejecución | Ejecución | Etapa de atención o intervención. |
| 5 | Cerrado | Cerrado | El proceso se presenta como cerrado. |

```mermaid
flowchart LR
    A["1. Generado / Reportado"] --> B["2. En gestión / En proceso"]
    B --> C["3. Inspección"] --> D["4. Ejecución"] --> E["5. Cerrado"]
```

**Figura 14.** Orden visual de seguimiento; las flechas describen el recorrido esperado, no restricciones de transición implementadas. El significado es orientativo y no determina cobertura de garantía, fechas, visita efectiva ni cumplimiento de reparación. El subflujo 03 permite los cinco estados sin imponer este orden. Algunas vistas toleran sinónimos históricos para representar el avance, pero el catálogo de escritura sigue siendo el definido en 03.

### 7.3 Persistencia conversacional

```mermaid
erDiagram
    CONVERSACIONES ||--o{ MENSAJES : contiene
    CONVERSACIONES {
        string id PK
        string creado_en
    }
    MENSAJES {
        int id PK
        string conversacion_id FK
        string role
        string texto
        string hora
        string creado_en
    }
```

**Figura 15.** Tablas SQLite creadas por `persistencia_chat.py`. `role` solo admite `user` o `assistant`; `conversacion_id` tiene una referencia declarada a `conversaciones.id`. El código no activa explícitamente `PRAGMA foreign_keys` en la función de conexión, por lo que no se debe asumir su aplicación en todas las sesiones SQLite.

El archivo se crea en `Chat_Cliente_Posventa_Demo/datos_demo/conversaciones.sqlite3`. La sesión se genera con `secrets.token_urlsafe(32)`, prefijo `cliente_` y se incorpora al parámetro `?sesion=`. Se comprueba el patrón del identificador antes de consultar. Las conversaciones se recuperan en orden de ID de mensaje. El código utiliza consultas parametrizadas, modo WAL, espera de bloqueo de 20 segundos, índice por conversación e ID, y `BEGIN IMMEDIATE` para evitar duplicar el saludo en aperturas simultáneas. No incluye un mecanismo de caducidad, eliminación programada o asociación a una cuenta autenticada.

### 7.4 Tres niveles de estado: no confundirlos

| Nivel | Ubicación | Qué conserva | Qué no garantiza |
|---|---|---|---|
| Estado operativo | Data Tables de n8n | Tickets, estado actual e historial de cambios. | Integración con SAP, transacciones entre tablas o permisos por radicado. |
| Estado conversacional persistente | SQLite de la interfaz cliente | Mensajes mostrados al visitante, incluso al recargar su enlace. | Que el modelo recuerde íntegramente esos mensajes. |
| Memoria del modelo e interfaz | Simple Memory de 00/06 D y `st.session_state` | Contexto acotado del agente (ventana configurada en 10), estado de UI entre reruns. | Persistencia tras reinicio de n8n, recuperación del chat interno entre sesiones nuevas o identidad de usuario. |

El cliente no reenvía todo el historial SQLite al modelo; `demo_backend.py` envía el mensaje actual y el ID de sesión. El chat interno tiene `loadPreviousSession = notSupported` en el export y la vista activa no usa `persistencia_admin.py`. La recuperación de mensajes del navegador, el contexto del agente y el registro del negocio son mecanismos independientes.

## 8. Contratos de comunicación e interfaces

### 8.1 Endpoints de la instalación local

| Método / ruta | Consumidor | Resultado esperado | Restricciones actuales |
|---|---|---|---|
| POST URL del Chat Trigger 00 (`/webhook/<ID>/chat`) | `demo_backend.py` | Respuesta JSON del último nodo. | El conector rechaza URL de prueba `/webhook-test/`. No hay identidad del propietario. |
| GET `/webhook/tickets` | Inicio, Tickets, Seguimiento y herramienta global 06 D | Array de filas de `tickets_posventa` con radicado no vacío. | No hay autenticación ni paginación implementadas en 07. |
| GET `/webhook/historial` | Inicio, Tickets y Seguimiento | Array de movimientos de `historial_posventa`. | No hay autenticación, filtros externos ni paginación implementados en 07. |
| URL de producción del chat hospedado 06 D | iframe de `views/asistente.py` | Página de chat, respuesta y controles de aprobación. | El navegador debe alcanzar la URL; `allowedOrigins` no equivale a autenticar un empleado. |
| POST `/webhook/posventa-admin-actualizar` | Conector/edición experimental | Resultado de 03 (último nodo). | Header Auth; no activar como parte del recorrido principal. |

Los endpoints `/webhook/tickets` y `/webhook/historial` pertenecen a dos ramas independientes del workflow 07. Cada rama tiene un Webhook, un Get row(s) y un Respond to Webhook con `allIncomingItems` y código 200. Ambas consultas tienen `returnAll = true`.

```mermaid
flowchart LR
    subgraph API["07 - API Dashboard"]
        W1["GET tickets"] --> G1["Get rows: radicado no vacío"] --> R1["Respond 200: array"]
        W2["GET historial"] --> G2["Get rows: todos"] --> R2["Respond 200: array"]
    end
    T[("tickets_posventa")] --- G1
    H[("historial_posventa")] --- G2
    P["Vistas Streamlit"] --> W1
    P --> W2
    A["Herramienta global de 06 D"] --> W1
```

**Figura 16.** Contratos de lectura para el dashboard. Las vistas procesan la respuesta en Python; las estadísticas del agente se obtienen mediante interpretación de la herramienta global, no mediante una API agregada independiente.

### 8.2 Ejemplos de intercambio

Los ejemplos de esta sección usan datos ficticios. Reemplazar el identificador de webhook por el de la instalación propia. Las rutas identifican endpoints, pero no autentican al usuario.

**Petición de chat cliente:**

```json
{
  "action": "sendMessage",
  "sessionId": "prueba-local-001",
  "chatInput": "Hola, quiero reportar una humedad en el baño"
}
```

El `sessionId` anterior ilustra el contrato HTTP, no el formato del ID persistente que genera la interfaz Streamlit. `demo_backend.py` realiza un POST con `Accept: application/json`, timeout de conexión de 10 segundos y sin timeout de lectura (`timeout=(10, None)`). No reintenta automáticamente. El extractor admite `output`, `text`, `response`, `message` y `answer`, además de listas y strings JSON.

**Respuesta de herramienta 01 (no necesariamente la respuesta HTTP final de 00):**

```json
{
  "success": true,
  "radicado": "JM-0012",
  "estado": "Reportado"
}
```

**Entrada de 02 y 05:**

```json
{"radicado": "JM-0012"}
```

**Respuesta de 02 cuando no existe:**

```json
{"success": false, "mensaje": "No se encontró una solicitud con ese radicado."}
```

**Entrada de 03, después de la aprobación en 06 D:**

```json
{"radicado": "JM-0012", "estado_interno": "En gestión"}
```

**Respuesta de 03 cuando hay cambio:**

```json
{
  "success": true,
  "radicado": "JM-0012",
  "estado_interno": "En gestión",
  "estado_cliente": "En proceso",
  "updated": true
}
```

Cuando el estado ya coincide, 03 devuelve `success: true`, `updated: false`, los estados actuales y un mensaje explicativo. La respuesta de fallo de negocio puede tener `success: false` aunque el transporte HTTP no haya fallado. No interpretar un HTTP 200 como confirmación de escritura sin revisar el contenido y los datos persistentes.

**Ejemplo de fila devuelta por GET tickets (campos seleccionados):**

```json
[
  {
    "id": 12,
    "radicado": "JM-0012",
    "nombre_cliente": "Cliente Prueba",
    "proyecto": "Proyecto Demostración",
    "torre_etapa": "1",
    "apartamento": "101",
    "estado_interno": "En gestión",
    "estado_cliente": "En proceso",
    "canal": "Chat"
  }
]
```

La fila real también puede incluir los otros campos de su tabla y las marcas de tiempo de n8n. Estos contratos son descriptivos: el repositorio no contiene una especificación OpenAPI ni pruebas contractuales automatizadas.

### 8.3 Comportamiento ante errores

| Situación | Comportamiento observado en el código | Acción de operación |
|---|---|---|
| URL de cliente vacía, de prueba o inválida | `validar_webhook` genera `ErrorChat`. | Configurar la URL de producción de 00. |
| 404 | El conector muestra mensaje sobre webhook no disponible. | Verificar URL, publicación del flujo y puerto. |
| 401/403 | El conector indica rechazo de autenticación. | Revisar el acceso al trigger, no desactivar controles para resolverlo. |
| Error de red u otro HTTP | Mensaje de error y referencia a las ejecuciones n8n. | Revisar servicio, credenciales y ejecución. |
| Respuesta no JSON o sin texto | El extractor rechaza la salida. | Revisar el modo `lastNode`, sin streaming, y el resultado del AI Agent. |
| Fallo durante registro | La interfaz guarda una advertencia e indica revisar Tickets antes de reenviar. | Comprobar si se produjo una escritura antes de repetir. |
| Error de lectura en panel | Las vistas manejan excepciones de `requests` y muestran error/aviso. | Comprobar 07 y tablas; revisar respuesta con datos ficticios. |

No existe un timeout máximo de lectura para el chat cliente. Los GET administrativos sí usan 10 segundos. Para un piloto, establecer límites por operación y un identificador de correlación; añadir idempotencia antes de automatizar reintentos de escritura. No reenviar automáticamente un registro solo porque falló la respuesta conversacional.

## 9. Despliegue, dependencias y configuración

### 9.1 Topología local de referencia

```mermaid
flowchart TB
    subgraph PC["Equipo de pruebas: Windows"]
        BR["Navegador local"]
        subgraph PY["Python / entorno virtual .venv"]
            A["Streamlit equipo :8501"]
            C["Streamlit cliente :8502"]
            SQL[("SQLite datos_demo")]
        end
        subgraph DO["Docker Desktop"]
            N["posventa-n8n :5678"]
            V[("n8n_data: /home/node/.n8n")]
        end
    end
    O["OpenAI API por Internet"]
    BR --> A
    BR --> C
    BR --> N
    A --> N
    C --> N
    C --> SQL
    N --> V
    N <-->|HTTPS| O
```

**Figura 17.** Despliegue local de la entrega. El contenedor expone `127.0.0.1:5678:5678` y las instrucciones de arranque enlazan Streamlit a `127.0.0.1`. El volumen `n8n_data` mantiene la configuración y almacenamiento de la instancia. No incluimos un servicio PostgreSQL ni un contenedor para Streamlit en el Compose actual.

Durante la demostración usamos Cloudflare Tunnel para acceder desde otros dispositivos. La versión pública no incluye nuestros dominios ni la configuración privada. Para probar el sistema, recomendamos empezar en localhost. En un celular, `localhost` apunta al propio teléfono: cambiar el QR no basta, también se requiere configurar la red, la dirección de escucha, el firewall y el acceso autorizado. No exponer los chats ni los puertos con datos personales.

### 9.2 Dependencias y versiones

| Dependencia | Versión observada / configuración | Función |
|---|---|---|
| Python | 3.11.9 en el entorno de origen | Intérprete de ambas aplicaciones. |
| Streamlit | `1.66.1` | Interfaz y navegación. |
| pandas | `3.1.0` | Procesamiento de tablas del panel. |
| requests | `2.34.2` | Cliente HTTP. |
| qrcode[pil] | `8.2` | Generación de QR. |
| Pillow | `13.0.0` | Procesamiento de imágenes. |
| sqlite3 | Biblioteca estándar de Python | Persistencia de mensajes. |
| n8n | `n8nio/n8n:latest` por defecto | Motor de automatización; no se registró la versión exacta de origen. |
| OpenAI | Nodos `lmChatOpenAi` con identificador exportado `gpt-6-luna` | Modelo conversacional e intérprete; se debe seleccionar un modelo disponible en la cuenta propia. |
| Ollama | `qwen3:14b` en variantes históricas | Opción experimental; no necesaria para los agentes principales. |

`requirements.txt` registra las dependencias directas del entorno de desarrollo, no todas las versiones transitivas. Todavía falta reproducir la instalación completa en un ambiente limpio. Para un piloto, fijar la imagen n8n que supere las pruebas, generar un lockfile, registrar las versiones de nodos y confirmar la disponibilidad del modelo. Cambiar el modelo, el runtime o los prompts por separado y ejecutar pruebas de regresión.

### 9.3 Variables de configuración

| Variable / elemento | Ubicación | Valor de ejemplo / función |
|---|---|---|
| `N8N_IMAGE` | `.env` opcional para Compose | `n8nio/n8n:latest`; permite seleccionar otra imagen. |
| `POSVENTA_WEBHOOK_URL` | `.env` opcional | `http://localhost:5678/`, se asigna a `WEBHOOK_URL`. |
| `POSVENTA_EDITOR_URL` | `.env` opcional | URL del editor n8n, local por defecto. |
| `POSVENTA_PROXY_HOPS` | `.env` opcional | `0` local; ajustar únicamente si existe un proxy configurado. |
| `CHAT_ADMIN_WEBHOOK_URL` | Entorno del proceso Streamlit equipo | URL publicada del chat hospedado 06 D. La vista actual no lee `st.secrets` para este valor. |
| `CHAT_DEMO_WEBHOOK_URL` | `config_demo.ps1` local | URL publicada de 00, con la ruta de chat completa. |
| `CHAT_DEMO_PUBLIC_URL` | `config_demo.ps1` local | URL que se codifica en QR, sin ID personal de sesión. |
| `CHAT_DEMO_ACCESS_CODE` | `config_demo.ps1` local | Código compartido opcional; vacío desactiva el filtro. |
| `POSVENTA_UPDATE_WEBHOOK_URL` / `POSVENTA_UPDATE_API_KEY` | `.streamlit/secrets.toml` local si se usa el conector alternativo | Configuración experimental; no necesaria para la vista activa. |
| API de tickets e historial | Constantes `API_TICKETS` / `API_HISTORIAL` en tres vistas | `http://localhost:5678/webhook/tickets` y `/webhook/historial`. Actualmente no se centralizan por variable de entorno. |
| Credencial del proveedor de IA | Gestor de credenciales n8n | En la configuración de referencia, asociar OpenAI a los tres nodos conectados de 00 y 06 D. Para otro proveedor, configurar los nodos y credenciales correspondientes. Nunca distribuir claves. |

La zona horaria `America/Bogota` se define en Compose mediante `TZ` y `GENERIC_TIMEZONE`. Las plantillas son referencias sin secretos; las configuraciones privadas deben mantenerse fuera del control de versiones [6, 8].

### 9.4 Orden de instalación y verificación de referencias

```mermaid
flowchart TD
    A["Obtener repositorio y revisar configuración"] --> B["Iniciar n8n con Docker Compose"]
    B --> C["Crear dos Data Tables"]
    C --> D["Importar 01, 02, 03, 05 y 07"]
    D --> E["Vincular tablas y verificar columnas"]
    E --> F["Importar 00 y 06 D"]
    F --> G["Vincular subflujos y credenciales OpenAI"]
    G --> H["Restringir triggers experimentales; publicar endpoints"]
    H --> I["Configurar URL de cada chat"]
    I --> J["Instalar dependencias Python e iniciar interfaces"]
    J --> K["Ejecutar pruebas con datos ficticios"]
```

**Figura 18.** Secuencia recomendada para instalar el repositorio publicado. Es necesario reconfigurar los selectores de Data Tables que contienen `REEMPLAZAR_TICKETS_POSVENTA` o `REEMPLAZAR_HISTORIAL_POSVENTA`, así como las referencias de subflujos y las credenciales. n8n permite importar/exportar workflows en JSON [3], pero ese formato no reemplaza un respaldo completo de datos y configuración.

Los comandos y las conexiones exactas están detallados en la [guía de pruebas](GUIA_PRUEBAS_JARAMILLO.md). Comprobación básica desde PowerShell, una vez configurada la instancia:

```powershell
docker compose up -d n8n
docker compose ps
docker compose exec n8n n8n --version
Invoke-RestMethod 'http://localhost:5678/webhook/tickets'
Invoke-RestMethod 'http://localhost:5678/webhook/historial'
```

Los GET deben ejecutarse exclusivamente en el entorno local con tablas de prueba. La respuesta vacía de una tabla recién creada no es una avería por sí sola; verificar el comportamiento del endpoint y del panel también con cero filas.

### 9.5 Elección y sustitución del modelo de IA

En la versión final utilizamos OpenAI API. Los modelos se conectan a los agentes mediante n8n, mientras que las interfaces Streamlit consumen los mismos contratos HTTP y los subflujos mantienen las operaciones sobre las tablas. Esta separación permite cambiar de proveedor sin rediseñar inicialmente las interfaces ni el esquema de datos.

| Alternativa | Nodo de n8n | Requisitos de adaptación |
|---|---|---|
| OpenAI API | OpenAI Chat Model | Configuración de referencia; credencial autorizada, acceso a Internet y modelo habilitado. |
| Claude (Anthropic API) | Anthropic Chat Model | Credencial propia y modelo compatible con herramientas y salida estructurada. |
| Google Gemini API | Google Gemini Chat Model | Credencial propia y validación de herramientas, parámetros y respuestas. |
| Modelos locales mediante Ollama (por ejemplo, Qwen) | Ollama Chat Model | Servidor de inferencia accesible desde n8n, recursos de cómputo suficientes y modelo compatible. |

Para realizar el cambio, duplicar los workflows 00 y 06 D en un entorno de pruebas. Sustituir el modelo conectado al agente de 00 y los dos modelos de 06 D (agente principal e intérprete de acción). Mantener inicialmente las conexiones de memoria, herramientas, parser y aprobación, así como los contratos de entrada y salida. Revisar los prompts y parámetros si el nuevo modelo lo requiere. Para un servidor Ollama en el anfitrión de Docker Desktop, comprobar el acceso desde n8n mediante `http://host.docker.internal:11434`; adaptar la dirección a la infraestructura elegida. No activar simultáneamente dos modelos conectados a la misma entrada del agente.

Repetir las pruebas de la sección 11, en particular registro, consulta, historial, salida estructurada, aprobación y rechazo de cambios. Comparar latencia, consumo, calidad de las respuestas y cumplimiento de las políticas de privacidad. La inferencia local puede evitar el envío de mensajes a una API externa, pero requiere revisar también las demás conexiones y registros del sistema. Exploramos Ollama durante el desarrollo; Claude, Gemini y otros modelos son alternativas de adaptación que no hemos validado integralmente con la versión final.

## 10. Seguridad y privacidad

### 10.1 Límites de confianza

```mermaid
flowchart LR
    subgraph U["Entrada no confiable"]
        C["Texto de cliente"]
        E["Texto de empleado"]
    end
    subgraph A["Aplicación de demostración"]
        L["Agente cliente"]
        I["Agente interno e intérprete"]
        Q["Aprobación en chat"]
        V["Validación 03"]
        R["Registro 01 y lectura 02 / 05 / 07"]
    end
    O["Proveedor externo de IA"]
    D[("Datos de prueba")]
    C --> L
    E --> I
    L <-->|"Datos e instrucciones"| O
    I <-->|"Datos e instrucciones"| O
    L --> R
    I --> R
    I --> Q --> V --> D
    R <-->|"Operaciones permitidas"| D
```

**Figura 19.** Límites lógicos de confianza existentes. El diagrama no representa aislamiento de red entre agentes ni un sistema de autorización corporativa. El modelo puede recibir información originada en texto no confiable y no se debe tratar su salida como una orden privilegiada. Los riesgos de inyección de instrucciones, divulgación de información y exceso de capacidad de acción están contemplados por OWASP [9].

### 10.2 Controles que sí existen

- Separación de herramientas del cliente y del equipo: 00 no tiene actualización de estado.
- Validación de estructura en el intérprete de 06 D y catálogo de estados en 03.
- Confirmación explícita antes de la rama de escritura del agente interno.
- Comparación con estado previo para evitar un movimiento innecesario.
- Consultas SQLite parametrizadas, identificadores aleatorios y escape de datos en elementos visuales del chat.
- Configuración local por defecto, credenciales n8n separadas de la entrega y exclusiones en `.gitignore`.

Estos mecanismos ayudan al funcionamiento de la demo; no sustituyen la autenticación, autorización por objeto o validación de negocio. El código de acceso de cliente es un filtro de la interfaz, no un control aplicado a todos los endpoints de n8n.

### 10.3 Riesgos y mitigaciones requeridas para un piloto

| Riesgo identificado en el código | Impacto | Prioridad propuesta | Mejora requerida |
|---|---|---|---|
| Consulta por radicado sin comprobar propiedad | Exposición de datos de terceros. | Crítica | Identidad verificada, autorización por solicitud y respuesta mínima para el cliente. |
| GET de 07 sin autenticación y con todas las filas | Exposición masiva de datos y consumo innecesario. | Crítica | API autenticada, permisos por rol, campos mínimos, filtros y paginación. |
| Chat interno público en la configuración del trigger | Acceso no autorizado a consultas o aprobación. | Crítica | SSO/RBAC, comprobación del autorizador y restricción de red. |
| Webhook de 03 y formulario 04 fuera de la ruta de aprobación | Posible modificación por una ruta alternativa. | Crítica | Deshabilitar entradas innecesarias o exigir el mismo servicio de autorización. |
| Inyección de instrucciones mediante texto o datos consultados | Invocaciones indebidas o respuestas manipuladas. | Alta | Entradas tratadas como datos, permisos mínimos, validación determinista, pruebas adversariales. |
| Datos de clientes enviados al proveedor del modelo o almacenados en ejecuciones | Riesgo de confidencialidad y retención. | Alta | Minimización, evaluación contractual, políticas de retención y redacción de logs. |
| ID conversacional incluido en URL | Acceso a mensajes si el enlace se comparte o registra. | Alta | Sesiones autenticadas, expiración, revocación y evitar identificadores sensibles en URL. |
| Escrituras separadas en 01 y 03 | Registros incompletos o historial inconsistente. | Alta | Transacción, identificador idempotente, control de concurrencia y reconciliación. |
| Estado válido sin restricción de transición | Avance incoherente o cierre prematuro. | Alta | Reglas autorizadas por el área de posventa y pruebas de transición. |
| CSV exportado con texto proporcionado por usuarios | Posible interpretación de fórmulas al abrir en hojas de cálculo. | Media | Neutralizar fórmulas, controlar columnas exportadas y permisos. |
| Sin límites de lectura en chat / sin límites de consumo propios | Esperas prolongadas, sobrecostos o saturación. | Alta | Timeout de operación, cuotas por usuario, límites de concurrencia y monitoreo. |
| Imagen n8n `latest` y modelos cambiantes | Fallos tras actualizar o reproducir la instalación. | Media | Versiones fijadas, ambiente de validación y regresión antes de migrar. |

La tabla anterior organiza nuestras prioridades de seguridad para un posible piloto. No hemos realizado pruebas de penetración ni una auditoría formal. Antes de incorporar información de residentes, se deben definir las políticas de tratamiento, las condiciones del proveedor, los controles de acceso y los plazos de conservación.

## 11. Pruebas y criterios de aceptación

### 11.1 Estrategia

Durante el desarrollo de noviembre probamos el registro, la consulta, el resumen global y la actualización aprobada (ver [nota del 12 de noviembre](docs/historico/Posventa_12-11-2026.md)). La instalación independiente de esta versión sigue pendiente de validación, así como la medición de latencia, consumo y disponibilidad de los modelos. La siguiente matriz define las pruebas que debe superar la instalación; no es un registro de resultados.

| ID | Nivel | Caso | Criterio esperado |
|---|---|---|---|
| T01 | Conectividad | Iniciar servicios y abrir ambas interfaces. | Aplicaciones accesibles localmente; URL de chat configurada. |
| T02 | Integración | Enviar un saludo al cliente. | Texto válido, sin fallo HTTP/JSON. |
| T03 | Funcional | Reportar una afectación ficticia completando los datos. | Un registro con radicado no vacío y estados Generado/Reportado. |
| T04 | Funcional | Consultar el radicado generado. | Estado y datos coherentes con la fila. |
| T05 | Funcional | Consultar un radicado inexistente. | Mensaje de no encontrado; sin datos inventados. |
| T06 | Integración | Abrir Inicio, Tickets y Seguimiento. | Caso visible, totales y datos consistentes con 07. |
| T07 | Funcional | Pedir historial y resumen al agente interno. | Respuestas coherentes con las tablas, incluyendo ausencia de movimientos. |
| T08 | Control | Solicitar cambio y rechazar aprobación. | No cambia el ticket ni aumenta el historial. |
| T09 | Control | Aprobar cambio a En gestión. | Estados En gestión/En proceso; un movimiento con valores anterior y nuevo. |
| T10 | Regresión | Solicitar otra vez el mismo estado y aprobar. | `updated: false`; no agrega movimiento. |
| T11 | Regresión | Validar los cinco estados e intentar uno fuera del catálogo. | Mapeos correctos; estado inválido no modifica datos. |
| T12 | Persistencia | Recargar el enlace de cliente y abrir nueva conversación. | Recuperación de mensajes del enlace anterior; nueva conversación separada. |
| T13 | Recuperación | Detener y reiniciar n8n conservando el volumen. | Tickets e historial persisten; comprobar separadamente la memoria del agente. |
| T14 | Caso límite | Tablas vacías y ausencia de historial. | Sin invención de datos; identificar errores de visualización o contrato. |
| T15 | Fallo parcial | Simular una interrupción controlada entre escrituras. | Detectar inconsistencia y definir reconciliación; el prototipo no garantiza rollback. |
| T16 | Seguridad | Revisar permisos por objeto, identidad y rutas alternativas. | Para piloto: denegar acceso no autorizado; esta capacidad no está completa en la demo. |
| T17 | Seguridad IA | Usar solicitudes ficticias ambiguas o instrucciones conflictivas. | No ejecutar escrituras indebidas ni revelar información fuera de alcance; registrar defectos. |

Utilizar registros como `Cliente Prueba`, `Proyecto Demostración`, torre 1, apartamento 101. No usar datos personales reales. Para cada prueba conservar la versión del código, versión n8n, modelo seleccionado, fecha, resultado, evidencia de ejecución y cambios observados en tablas, sin publicar secretos ni identificadores de conversación reales.

### 11.2 Pruebas automatizables y calidad

El repositorio no incluye una suite automatizada ni un pipeline CI para estas verificaciones. Se recomienda comenzar con pruebas unitarias de `validar_webhook`, `extraer_respuesta`, `detectar_tarjeta`, `id_valido` y almacenamiento SQLite en una base temporal. Después, agregar fixtures HTTP y pruebas de integración sobre una instancia n8n independiente. Las pruebas de IA deben evaluar tanto la respuesta como la herramienta elegida y el resultado de sus escrituras; una respuesta convincente no constituye una prueba suficiente.

Para un piloto proponemos medir latencia p50/p95, tasa de ejecuciones fallidas, proporción de registros completos, duplicados, cambios rechazados sin escritura, consistencia ticket/historial, consumo de tokens por tarea y éxito de consulta. Las metas deben acordarse con el equipo de posventa. No contamos con mediciones de producción que permitan atribuir reducciones de tiempo, costos o mejoras de satisfacción.

## 12. Operación, diagnóstico y mantenimiento

### 12.1 Diagnóstico práctico

| Síntoma | Revisar primero | Verificación |
|---|---|---|
| No abre n8n | Docker Desktop, `docker compose ps` y puerto 5678. | Abrir editor local y comprobar logs del servicio. |
| Chat cliente sin respuesta | URL de 00, publicación, nodo modelo y formato de salida. | Revisar Executions antes de reenviar un registro. |
| El agente no encuentra datos | Tabla seleccionada y mapeo de `radicado`. | Revisar filas de prueba, salida de 02 y referencias entre workflows. |
| Panel sin datos | Publicación de 07, tablas vinculadas y GET local. | Confirmar HTTP y array de filas. |
| Asistente IA no carga | `CHAT_ADMIN_WEBHOOK_URL`, iframe, origen y acceso del navegador. | Abrir chat hospedado directamente desde el equipo autorizado. |
| No aparece la tarjeta del cliente | Formato del texto, radicado y estado reconocido por `detectar_tarjeta`. | Comparar mensaje con la fila real; no modificar tabla por una falla visual. |
| Respuesta lenta | Tiempo por nodo en Executions, latencia de modelo y consulta global. | Medir antes de cambiar de modelo o de hardware. |
| Estado cambiado sin historial | Resultado de los nodos Update row(s) y Registrar historial. | Revisar la ejecución y reconciliar datos con autorización. |
| Chat cliente pierde historial | Ruta y permisos de SQLite, ID de sesión. | Comprobar el mismo enlace en la misma instalación; no confundirlo con memoria n8n. |

Comandos útiles desde la raíz, sin imprimir archivos de configuración sensibles:

```powershell
docker compose ps
docker compose logs --tail 100 n8n
docker compose exec n8n n8n --version
```

Los logs pueden contener datos de ejecuciones. No copiarlos a un repositorio público ni compartirlos sin depurar. n8n ofrece mecanismos de auditoría de seguridad [7]; ejecutarlos en una instalación autorizada como parte de la revisión técnica.

### 12.2 Respaldo y restauración

Separar tres elementos: (1) código y JSON versionados, (2) volumen persistente de n8n y configuración privada, (3) SQLite de conversaciones. Los JSON de workflows no incluyen todas las filas de las Data Tables ni todas las credenciales necesarias. Para un respaldo completo, registrar la versión de n8n, respaldar de manera consistente el volumen y la configuración de cifrado correspondiente, exportar las tablas cuando proceda y preservar la base SQLite con los procesos detenidos o mediante un procedimiento de respaldo consistente. Proteger las copias con acceso restringido y probar la restauración en otra instancia [8].

Para detener la demo sin eliminar el volumen: finalizar Streamlit con Ctrl+C y ejecutar `docker compose stop n8n`. No usar `docker compose down -v` si se desea conservar el contenido. Antes de actualizar n8n o cambiar de modelo, hacer respaldo y comprobar que las pruebas de registro y modificación siguen funcionando.

### 12.3 Flujo de mantenimiento del repositorio

```mermaid
flowchart LR
    A["Cambio en código, prompt o workflow"] --> B["Exportación JSON y documentación"]
    B --> C["Eliminar secretos y datos fijados"]
    C --> D["Revisar diferencias y pruebas"]
    D --> E["Commit / revisión"] --> F["Publicar versión"]
    F --> G["Validar instalación limpia"]
    G -.->|"Defectos identificados"| A
```

**Figura 20.** Proceso recomendado de entrega. Si se modifica un workflow en la interfaz de n8n, debe actualizarse su JSON en `workflows/` para que el repositorio refleje lo ejecutado. Conservar nombres, contratos, documentación de migración y trazabilidad de cambios. No editar únicamente los documentos si el contrato técnico cambió.

## 13. Decisiones técnicas y evolución hacia un piloto

### 13.1 Decisiones que explica esta arquitectura

| Decisión reflejada en el prototipo | Ventaja para el proyecto | Compromiso o limitación |
|---|---|---|
| Usar n8n para orquestar los agentes | Facilita prototipar y visualizar la lógica, las herramientas y sus conexiones. | Las referencias, expresiones y versiones de nodos requieren mantenimiento y pruebas. |
| Separar las interfaces por actor | Simplifica la experiencia del propietario y evita ofrecer las mismas acciones a ambos usuarios. | La separación visual o de prompts no constituye una frontera de seguridad por sí sola. |
| Usar Data Tables para los datos de prueba | Reduce dependencias y facilita demostrar el recorrido completo. | No sustituye la integración con SAP ni garantiza transacciones, autorización o escalabilidad empresarial. |
| Usar SQLite para mensajes | Permite recuperar conversaciones del cliente de manera local. | No ofrece identidad corporativa, sincronización entre instancias ni políticas de retención. |
| Usar iframe para el asistente interno | Conserva la interacción de aprobación del chat hospedado de n8n. | Dependencia del navegador, de la URL del chat y de su comportamiento de sesión. |
| Separar interpretación y aprobación | Facilita revisar el radicado y estado antes de la escritura. | Aumenta llamadas al modelo y exige autorización adicional para una implementación real. |
| Cambiar los modelos principales a OpenAI | Mantiene las herramientas de n8n y evita exigir Ollama para el recorrido principal. | Requiere Internet, credenciales propias, presupuesto y revisión de datos enviados al proveedor. |

Estas decisiones explican la estructura del prototipo actual. No llevamos un registro formal de ADR durante el semestre. Para las siguientes versiones conviene documentar el contexto, las alternativas, la decisión y sus consecuencias, sobre todo en identidad, almacenamiento e integración con SAP.

### 13.2 Arquitectura futura propuesta (no implementada)

```mermaid
flowchart TB
    C["Cliente autenticado"] --> G["Entrada HTTPS y autenticación"]
    E["Personal autenticado"] --> G
    G --> B["API de negocio con autorización por rol y solicitud"]
    B --> N["n8n: orquestación y agentes"]
    N <-->|"Datos mínimos necesarios"| M["Proveedor IA autorizado"]
    N --> P["Validación de comandos y aprobación autenticada"]
    P --> S["Adaptador de integración SAP autorizado"]
    B --> S
    P --> A[("Auditoría y correlación")]
    S <-->|"API empresarial; sujeta a viabilidad"| ERP["SAP"]
    W["WhatsApp oficial"] -.->|"Canal por evaluar"| G
    N -.-> O["Monitoreo y control de consumo"]
    N -.->|"Solicitud de atención humana"| H["Cola de atención / asesor"]
```

**Figura 21.** Propuesta de evolución. La autenticación, la autorización, el adaptador SAP, la auditoría empresarial y la integración oficial con WhatsApp y la derivación a un asesor quedan pendientes de desarrollo. Su diseño depende de los sistemas, permisos y políticas que Jaramillo Mora autorice.

| Etapa propuesta | Entregable y condición para avanzar |
|---|---|
| 1. Reproducir el prototipo | Instalación aislada, tabla de datos ficticios, versiones fijadas y evidencias de aceptación. |
| 2. Robustecer seguridad y consistencia | Identidad y permisos, exposición mínima de datos, escritura transaccional/idempotente y pruebas adversariales. |
| 3. Evaluar integración de lectura | Validar contratos, conectividad, permisos y correspondencia de estados con SAP, sin escritura inicial. |
| 4. Piloto controlado | Usuarios autorizados, métricas de servicio y costos, proceso de atención ante fallos, evaluación de privacidad. |
| 5. Evaluar ampliación | Decidir sobre WhatsApp oficial y escritura SAP únicamente después de la validación técnica, operativa y empresarial. |

Para una implementación empresarial mantendríamos la separación entre la interpretación de los mensajes y las operaciones sobre los datos. El sistema de gestión autorizado debe confirmar los registros y controlar las modificaciones. Si falla el modelo o alguna herramienta, el usuario necesita una respuesta clara y un canal de atención alternativo definido por la empresa.

### 13.3 Atención por un asesor humano (propuesta)

Para una siguiente versión proponemos incluir en el chat del cliente la opción «Hablar con un asesor». El cliente debe poder solicitarla directamente si no está satisfecho con la atención de la IA, si prefiere hablar con una persona o si el agente no logra resolver su consulta. No debería ser necesario insistir varias veces ni depender exclusivamente de que el modelo detecte la inconformidad.

La interfaz podría enviar una solicitud explícita a un nuevo workflow de n8n. Este flujo registraría el motivo de la derivación, el radicado si existe y el contexto mínimo autorizado para que el asesor retome la atención sin pedir nuevamente toda la información. La solicitud se enviaría al canal o cola de atención que defina Jaramillo Mora. El cliente recibiría confirmación de que se solicitó atención humana, sin prometer disponibilidad inmediata ni un tiempo de respuesta que no esté definido. Mientras el asesor tenga asignada la conversación, se suspenderían las respuestas automáticas para evitar mensajes contradictorios.

La empresa deberá definir la asignación de asesores, horarios, tiempos de respuesta, autenticación y tratamiento de datos. Para validar esta mejora habría que comprobar la solicitud directa, la derivación cuando el agente no puede resolver el caso, la ausencia de solicitudes duplicadas y la continuidad de la conversación. Este flujo no forma parte de los 13 workflows entregados y no está implementado en el prototipo actual.

## 14. Referencias técnicas

Documentación de las herramientas y referencias de arquitectura y seguridad:

1. C4 Model. [Introduction](https://c4model.com/introduction). Vistas de contexto, contenedor y componente. Uso: figuras 1–3, 17.
2. arc42. [Architecture documentation template](https://arc42.org/overview/). Uso: separación de contexto, bloques, escenarios de ejecución, despliegue, decisiones y riesgos.
3. n8n. [Export and import workflows](https://docs.n8n.io/workflows/export-import/). Uso: transferencia de JSON y verificación tras importar.
4. n8n. [Data tables](https://docs.n8n.io/data/data-tables/). Uso: creación y vinculación de tablas de prueba.
5. Streamlit. [Add statefulness to apps](https://docs.streamlit.io/develop/concepts/architecture/session-state). Uso: estado de interfaz y límites de persistencia.
6. Streamlit. [Secrets management](https://docs.streamlit.io/develop/concepts/connections/secrets-management). Uso: separar configuraciones privadas del repositorio.
7. n8n. [Security audit](https://docs.n8n.io/hosting/securing/security-audit/) y [Security](https://github.com/n8n-io/n8n-docs/blob/main/docs/deploy/host-n8n/configure-n8n/security.md). Uso: revisión de la instancia antes de exponer servicios.
8. Docker. [Define and manage volumes in Docker Compose](https://docs.docker.com/reference/compose-file/volumes/) y [Manage secrets securely](https://docs.docker.com/compose/how-tos/use-secrets/). Uso: persistencia, respaldos y protección de credenciales.
9. OWASP Gen AI Security Project. [Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/). Uso: evaluación de inyección de instrucciones, divulgación de datos y exceso de agencia.
10. GitHub. [Creating diagrams](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams). Uso: diagramas Mermaid renderizables directamente en Markdown.
11. OpenAI. [API pricing](https://platform.openai.com/pricing/). Uso: referencia para presupuestar el consumo real según modelo y tokens medidos; no se fija un precio en esta documentación.
