import streamlit as st
import pandas as pd
import requests
import html


API_TICKETS = "http://localhost:5678/webhook/tickets"
API_HISTORIAL = "http://localhost:5678/webhook/historial"


# =========================================================
# ESTILOS DE LA PÁGINA
# =========================================================

st.html("""
<style>

.inicio-eyebrow {
    color: #651B2B;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.3px;
    text-transform: uppercase;
    margin-bottom: 6px;
}

.inicio-titulo {
    color: #282326;
    font-size: 36px;
    line-height: 1.15;
    font-weight: 750;
    margin: 0 0 7px 0;
}

.inicio-subtitulo {
    color: #7A7376;
    font-size: 14px;
    margin-bottom: 28px;
}


/* =========================================================
   PANELES
========================================================= */

.inicio-panel {
    width: 100%;
    min-height: 590px;

    background: #FFFFFF;

    border: 1px solid #E2DDDA;
    border-radius: 0;

    box-sizing: border-box;
}

.panel-header {
    display: flex;
    align-items: center;
    justify-content: space-between;

    padding: 18px 20px;

    border-bottom: 1px solid #E6E1DE;
}

.panel-title {
    color: #282326;

    font-size: 16px;
    font-weight: 700;
}

.panel-subtitle {
    color: #8B8487;

    font-size: 11px;

    margin-top: 3px;
}


/* =========================================================
   EN VIVO
========================================================= */

.en-vivo {
    display: inline-flex;
    align-items: center;
    gap: 6px;

    padding: 5px 9px;

    background: #EDF6F0;

    color: #43845A;

    font-size: 10px;
    font-weight: 700;
}

.en-vivo-punto {
    width: 7px;
    height: 7px;

    background: #61B37B;

    border-radius: 50%;
}


/* =========================================================
   ACTIVIDAD RECIENTE
========================================================= */

.actividad-lista {
    width: 100%;
}

.actividad-item {
    position: relative;

    padding: 20px 22px 20px 66px;

    border-bottom: 1px solid #EFEAE8;

    box-sizing: border-box;
}

.actividad-item:last-child {
    border-bottom: none;
}

.actividad-icono {
    position: absolute;

    left: 21px;
    top: 21px;

    width: 30px;
    height: 30px;

    display: flex;
    align-items: center;
    justify-content: center;

    background: #F4ECEE;

    color: #651B2B;

    border-radius: 50%;

    font-size: 13px;
    font-weight: 700;
}

.actividad-hora {
    color: #999194;

    font-size: 10px;

    margin-bottom: 5px;
}

.actividad-titulo {
    color: #282326;

    font-size: 13px;
    font-weight: 700;
}

.actividad-detalle {
    color: #7A7376;

    font-size: 11px;

    margin-top: 4px;

    line-height: 1.45;
}

.actividad-radicado {
    display: inline-block;

    margin-top: 8px;

    color: #651B2B;

    font-size: 11px;
    font-weight: 600;
}

.sin-actividad {
    padding: 25px 20px;

    color: #7A7376;

    font-size: 13px;
}


/* =========================================================
   SOLICITUD ACTUAL
========================================================= */

.solicitud-contenido {
    padding: 22px 24px;
}

.solicitud-cabecera {
    display: flex;
    align-items: center;
    justify-content: space-between;

    padding-bottom: 18px;

    border-bottom: 1px solid #EDE8E5;
}

.solicitud-label {
    color: #8A3048;

    font-size: 10px;
    font-weight: 700;

    text-transform: uppercase;

    letter-spacing: 0.8px;
}

.solicitud-radicado {
    margin-top: 4px;

    color: #282326;

    font-size: 27px;
    font-weight: 750;
}

.estado-badge {
    padding: 5px 10px;

    border: 1px solid #D8C7B1;
    border-radius: 0;

    background: #FBF6ED;

    color: #785C37;

    font-size: 10px;
}


/* =========================================================
   CLIENTE
========================================================= */

.cliente-bloque {
    display: flex;
    align-items: center;
    gap: 12px;

    padding: 19px 0;

    border-bottom: 1px solid #EDE8E5;
}

.cliente-avatar {
    width: 38px;
    height: 38px;

    display: flex;
    align-items: center;
    justify-content: center;

    flex-shrink: 0;

    background: #F1E7E9;

    color: #651B2B;

    border-radius: 50%;

    font-size: 11px;
    font-weight: 700;
}

.cliente-nombre {
    color: #282326;

    font-size: 13px;
    font-weight: 700;
}

.cliente-canal {
    color: #8A8386;

    font-size: 10px;

    margin-top: 2px;
}


/* =========================================================
   DATOS DEL TICKET
========================================================= */

.datos-grid {
    display: grid;

    grid-template-columns: 1fr 1fr;

    column-gap: 36px;
    row-gap: 18px;

    padding: 22px 0;
}

.dato-label {
    color: #999194;

    font-size: 10px;

    margin-bottom: 4px;
}

.dato-valor {
    color: #282326;

    font-size: 12px;
    font-weight: 600;

    line-height: 1.4;
}


/* =========================================================
   INTERPRETACIÓN IA
========================================================= */

.agente-box {
    padding: 15px 17px;

    background: #F8F3F4;

    border-left: 3px solid #651B2B;

    border-radius: 0;
}

.agente-box-titulo {
    color: #651B2B;

    font-size: 11px;
    font-weight: 700;

    margin-bottom: 7px;
}

.agente-box-texto {
    color: #665E62;

    font-size: 11px;

    line-height: 1.6;
}


/* =========================================================
   SIN SOLICITUD
========================================================= */

.sin-solicitud {
    padding: 25px 20px;

    color: #7A7376;

    font-size: 13px;
}


/* =========================================================
   RESPONSIVE
========================================================= */

@media (max-width: 900px) {

    .datos-grid {
        grid-template-columns: 1fr;
    }

}

</style>
""")


# =========================================================
# FUNCIONES
# =========================================================

def texto(valor, defecto="—"):

    if valor is None:
        return defecto

    try:
        if pd.isna(valor):
            return defecto
    except Exception:
        pass

    valor = str(valor).strip()

    if not valor:
        return defecto

    return html.escape(valor)


def formatear_fecha(valor):

    if valor is None:
        return "—"

    try:
        if pd.isna(valor):
            return "—"
    except Exception:
        pass

    try:

        fecha = pd.to_datetime(valor)

        return fecha.strftime(
            "%d/%m/%Y · %H:%M"
        )

    except Exception:

        return texto(valor)


def obtener_iniciales(nombre):

    if nombre is None:
        return "—"

    try:
        if pd.isna(nombre):
            return "—"
    except Exception:
        pass

    partes = str(nombre).strip().split()

    if not partes:
        return "—"

    if len(partes) == 1:
        resultado = partes[0][:2].upper()
    else:
        resultado = (
            partes[0][0]
            + partes[1][0]
        ).upper()

    return html.escape(resultado)


# =========================================================
# ENCABEZADO
# =========================================================

st.html("""
<div class="inicio-eyebrow">
    Centro de operaciones
</div>

<div class="inicio-titulo">
    Actividad del asistente
</div>

<div class="inicio-subtitulo">
    Seguimiento de conversaciones, solicitudes y acciones realizadas.
</div>
""")


# =========================================================
# CARGAR INFORMACIÓN
# =========================================================

try:

    # -----------------------------------------------------
    # Tickets
    # -----------------------------------------------------

    response_tickets = requests.get(
        API_TICKETS,
        timeout=10
    )

    response_tickets.raise_for_status()

    tickets = response_tickets.json()

    df_tickets = pd.DataFrame(tickets)


    # -----------------------------------------------------
    # Historial
    # -----------------------------------------------------

    response_historial = requests.get(
        API_HISTORIAL,
        timeout=10
    )

    response_historial.raise_for_status()

    historial = response_historial.json()

    df_historial = pd.DataFrame(historial)


    # =====================================================
    # ORDENAR HISTORIAL
    # =====================================================

    if (
        not df_historial.empty
        and "fecha" in df_historial.columns
    ):

        df_historial["fecha_orden"] = pd.to_datetime(
            df_historial["fecha"],
            errors="coerce"
        )

        df_historial = df_historial.sort_values(
            "fecha_orden",
            ascending=False
        )


    # =====================================================
    # DETERMINAR SOLICITUD ACTUAL
    # =====================================================

    ticket_actual = None
    radicado_actual = None

    if not df_tickets.empty:

        # Usamos primero el radicado del movimiento
        # más reciente del historial.

        if (
            not df_historial.empty
            and "radicado" in df_historial.columns
        ):

            radicado_actual = (
                df_historial
                .iloc[0]
                .get("radicado")
            )


        # Buscar ese radicado en tickets.

        if (
            radicado_actual
            and "radicado" in df_tickets.columns
        ):

            coincidencias = df_tickets[
                df_tickets["radicado"]
                .astype(str)
                .eq(str(radicado_actual))
            ]

            if not coincidencias.empty:
                ticket_actual = coincidencias.iloc[0]


        # Si no encontramos coincidencia,
        # usamos el ticket más reciente.

        if ticket_actual is None:

            if "id" in df_tickets.columns:

                df_ordenado = df_tickets.sort_values(
                    "id",
                    ascending=False
                )

                ticket_actual = df_ordenado.iloc[0]

            else:

                ticket_actual = df_tickets.iloc[-1]


    # =====================================================
    # CREAR HTML DE ACTIVIDAD
    # =====================================================

    actividad_html = ""

    if df_historial.empty:

        actividad_html = """
        <div class="sin-actividad">
            Todavía no hay movimientos registrados.
        </div>
        """

    else:

        recientes = df_historial.head(6)

        elementos = []

        for _, evento in recientes.iterrows():

            radicado_evento = texto(
                evento.get("radicado")
            )

            tipo_evento = texto(
                evento.get(
                    "tipo_evento",
                    "Actividad"
                )
            )

            detalle = texto(
                evento.get(
                    "detalle",
                    "Movimiento registrado"
                )
            )

            fecha = formatear_fecha(
                evento.get("fecha")
            )

            elementos.append(
                f"""
                <div class="actividad-item">

                    <div class="actividad-icono">
                        ✓
                    </div>

                    <div class="actividad-hora">
                        {fecha}
                    </div>

                    <div class="actividad-titulo">
                        {tipo_evento}
                    </div>

                    <div class="actividad-detalle">
                        {detalle}
                    </div>

                    <div class="actividad-radicado">
                        {radicado_evento}
                    </div>

                </div>
                """
            )

        actividad_html = "".join(elementos)


    # =====================================================
    # CREAR HTML DE SOLICITUD ACTUAL
    # =====================================================

    if ticket_actual is None:

        solicitud_html = """
        <div class="sin-solicitud">
            No hay solicitudes disponibles.
        </div>
        """

    else:

        radicado = texto(
            ticket_actual.get("radicado")
        )

        cliente = texto(
            ticket_actual.get("nombre_cliente")
        )

        proyecto = texto(
            ticket_actual.get("proyecto")
        )

        torre = texto(
            ticket_actual.get("torre_etapa")
        )

        apartamento = texto(
            ticket_actual.get("apartamento")
        )

        problema = texto(
            ticket_actual.get("problema")
        )

        ubicacion = texto(
            ticket_actual.get("ubicacion")
        )

        estado_interno = texto(
            ticket_actual.get("estado_interno")
        )

        estado_cliente = texto(
            ticket_actual.get("estado_cliente")
        )

        canal = texto(
            ticket_actual.get("canal")
        )

        iniciales = obtener_iniciales(
            ticket_actual.get("nombre_cliente")
        )


        solicitud_html = f"""
        <div class="solicitud-contenido">

            <div class="solicitud-cabecera">

                <div>

                    <div class="solicitud-label">
                        Solicitud actual
                    </div>

                    <div class="solicitud-radicado">
                        {radicado}
                    </div>

                </div>

                <div class="estado-badge">
                    {estado_cliente}
                </div>

            </div>


            <div class="cliente-bloque">

                <div class="cliente-avatar">
                    {iniciales}
                </div>

                <div>

                    <div class="cliente-nombre">
                        {cliente}
                    </div>

                    <div class="cliente-canal">
                        Cliente · {canal}
                    </div>

                </div>

            </div>


            <div class="datos-grid">

                <div>

                    <div class="dato-label">
                        Proyecto
                    </div>

                    <div class="dato-valor">
                        {proyecto}
                    </div>

                </div>


                <div>

                    <div class="dato-label">
                        Inmueble
                    </div>

                    <div class="dato-valor">
                        {torre} · Apto {apartamento}
                    </div>

                </div>


                <div>

                    <div class="dato-label">
                        Estado interno
                    </div>

                    <div class="dato-valor">
                        {estado_interno}
                    </div>

                </div>


                <div>

                    <div class="dato-label">
                        Estado visible al cliente
                    </div>

                    <div class="dato-valor">
                        {estado_cliente}
                    </div>

                </div>


                <div>

                    <div class="dato-label">
                        Ubicación
                    </div>

                    <div class="dato-valor">
                        {ubicacion}
                    </div>

                </div>

            </div>


            <div class="agente-box">

                <div class="agente-box-titulo">
                    ✦ Interpretación del agente
                </div>

                <div class="agente-box-texto">

                    El cliente reporta
                    <strong>{problema}</strong>.

                    La solicitud se encuentra actualmente
                    en estado interno
                    <strong>{estado_interno}</strong>
                    y el cliente visualiza
                    <strong>{estado_cliente}</strong>.

                </div>

            </div>

        </div>
        """


    # =====================================================
    # MOSTRAR LAS DOS COLUMNAS
    # =====================================================

    col_actividad, col_solicitud = st.columns(
        [1.03, 1],
        gap="medium"
    )


    # =====================================================
    # PANEL IZQUIERDO
    # =====================================================

    with col_actividad:

        st.html(
            f"""
            <div class="inicio-panel">

                <div class="panel-header">

                    <div>

                        <div class="panel-title">
                            Actividad reciente
                        </div>

                        <div class="panel-subtitle">
                            Procesamiento del caso en tiempo real
                        </div>

                    </div>


                    <div class="en-vivo">

                        <span class="en-vivo-punto"></span>

                        EN VIVO

                    </div>

                </div>


                <div class="actividad-lista">

                    {actividad_html}

                </div>

            </div>
            """
        )


    # =====================================================
    # PANEL DERECHO
    # =====================================================

    with col_solicitud:

        st.html(
            f"""
            <div class="inicio-panel">

                {solicitud_html}

            </div>
            """
        )


# =========================================================
# ERRORES
# =========================================================

except requests.exceptions.RequestException as error:

    st.error(
        "No fue posible conectarse con n8n."
    )

    st.code(
        str(error)
    )


except ValueError:

    st.error(
        "n8n respondió, pero la información recibida no es JSON válido."
    )