import streamlit as st
import pandas as pd
import requests
from html import escape


# =========================================================
# API N8N
# =========================================================

API_TICKETS = "http://localhost:5678/webhook/tickets"
API_HISTORIAL = "http://localhost:5678/webhook/historial"


# =========================================================
# ESTILO DE LA VISTA
# =========================================================

st.markdown("""
<style>

/* =====================================================
   ENCABEZADO
===================================================== */

.seg-kicker {
    color: #651B2B;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.6px;
    text-transform: uppercase;
    margin-bottom: 5px;
}

.seg-subtitle {
    color: #7A7376;
    font-size: 15px;
    margin-top: -10px;
    margin-bottom: 28px;
}


/* =====================================================
   RESUMEN DEL CASO
===================================================== */

.seg-case {
    background: white;
    border: 1px solid #E6E1DE;
    margin-top: 20px;
    margin-bottom: 26px;
}

.seg-case-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 22px 25px;
    border-bottom: 1px solid #E6E1DE;
}

.seg-radicado-label {
    font-size: 11px;
    color: #8A8084;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    font-weight: 700;
}

.seg-radicado {
    font-size: 29px;
    line-height: 1;
    font-weight: 700;
    color: #282326;
    margin-top: 6px;
}

.seg-estado {
    background: #F7F0E2;
    color: #725C28;
    border: 1px solid #E0D0AA;
    padding: 7px 14px;
    font-size: 12px;
    font-weight: 600;
}

.seg-datos {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
}

.seg-dato {
    padding: 18px 22px;
    border-right: 1px solid #EEEAE7;
}

.seg-dato:last-child {
    border-right: none;
}

.seg-dato-label {
    color: #928A8D;
    font-size: 11px;
    margin-bottom: 6px;
}

.seg-dato-value {
    color: #282326;
    font-size: 14px;
    font-weight: 600;
}


/* =====================================================
   PROGRESO
===================================================== */

.seg-progress-box {
    background: white;
    border: 1px solid #E6E1DE;
    padding: 22px 26px 25px 26px;
    margin-bottom: 24px;
}

.seg-section-title {
    color: #282326;
    font-size: 18px;
    font-weight: 700;
    margin-bottom: 28px;
}

.seg-progress {
    display: flex;
    align-items: flex-start;
    width: 100%;
}

.seg-step {
    flex: 1;
    position: relative;
    text-align: center;
}

.seg-step:not(:last-child)::after {
    content: "";
    position: absolute;
    height: 2px;
    background: #DDD8D5;
    left: calc(50% + 18px);
    right: calc(-50% + 18px);
    top: 17px;
    z-index: 0;
}

.seg-step.completed:not(:last-child)::after {
    background: #568767;
}

.seg-circle {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    border: 2px solid #D5D1CF;
    background: white;
    margin: 0 auto 11px auto;

    display: flex;
    align-items: center;
    justify-content: center;

    font-size: 12px;
    font-weight: 700;
    color: #989194;

    position: relative;
    z-index: 2;
}

.seg-step.completed .seg-circle {
    background: #568767;
    border-color: #568767;
    color: white;
}

.seg-step.current .seg-circle {
    background: white;
    border-color: #651B2B;
    color: #651B2B;
}

.seg-step-label {
    font-size: 11px;
    font-weight: 700;
    color: #928B8E;
    text-transform: uppercase;
}

.seg-step.completed .seg-step-label {
    color: #568767;
}

.seg-step.current .seg-step-label {
    color: #651B2B;
}


/* =====================================================
   INFORMACIÓN DEL CASO
===================================================== */

.seg-info-grid {
    display: grid;
    grid-template-columns: 2fr 1fr;
    gap: 14px;
    margin-top: 14px;
}

.seg-info-box {
    background: #F5F1F2;
    border-left: 3px solid #651B2B;
    padding: 17px 20px;
}

.seg-info-label {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #7A7376;
    font-weight: 700;
    margin-bottom: 5px;
}

.seg-info-value {
    color: #282326;
    font-size: 14px;
    font-weight: 600;
}


/* =====================================================
   HISTORIAL
===================================================== */

.seg-history {
    background: white;
    border: 1px solid #E6E1DE;
    padding: 25px 26px;
    min-height: 500px;
}

.seg-history-title {
    font-size: 20px;
    font-weight: 700;
    color: #282326;
    margin-bottom: 28px;
}

.seg-history-item {
    display: grid;

    /* fecha | línea | contenido */
    grid-template-columns: 92px 20px 1fr;

    position: relative;
    min-height: 112px;
}


/* FECHA */

.seg-history-time {
    color: #928A8D;
    font-size: 11px;
    line-height: 1.5;
    padding-top: 0;
    padding-right: 10px;
}

.seg-history-date {
    display: block;
    white-space: nowrap;
}

.seg-history-hour {
    display: block;
    margin-top: 2px;
    white-space: nowrap;
}


/* LÍNEA VERTICAL */

.seg-history-line {
    position: relative;
}


/* PUNTO NORMAL */

.seg-history-dot {
    width: 9px;
    height: 9px;

    border: 2px solid #651B2B;
    background: white;

    border-radius: 50%;

    position: absolute;
    top: 2px;
    left: 4px;

    z-index: 2;
}


/* EVENTO MÁS RECIENTE */

.seg-history-dot.recent {
    background: #651B2B;
    border-color: #651B2B;

    box-shadow:
        0 0 0 3px #FFFFFF,
        0 0 0 4px rgba(101, 27, 43, 0.18);
}


.seg-history-line::after {
    content: "";

    position: absolute;

    top: 14px;
    bottom: 0;

    width: 1px;

    background: #DDD8D5;

    left: 8px;
}

.seg-history-item:last-child .seg-history-line::after {
    display: none;
}


/* CONTENIDO */

.seg-history-content {
    padding-left: 13px;
    padding-bottom: 25px;
}

.seg-history-event {
    color: #282326;
    font-size: 14px;
    font-weight: 700;
    margin-bottom: 8px;
}

.seg-history-change {
    font-size: 12px;
    color: #5F575B;
    line-height: 1.6;
}

.seg-history-change strong {
    color: #651B2B;
    font-weight: 700;
}

.seg-history-client {
    font-size: 12px;
    color: #7A7376;
    margin-top: 5px;
    line-height: 1.55;
}

.seg-history-client strong {
    color: #651B2B;
    font-weight: 700;
}

.seg-history-actor {
    margin-top: 9px;
    color: #928A8D;
    font-size: 11px;
}


/* TEXTO FINAL DEL HISTORIAL */

.seg-history-more {
    border-top: 1px solid #EEEAE7;

    padding-top: 16px;

    color: #928A8D;

    font-size: 11px;

    text-align: center;
}


/* =====================================================
   RESPONSIVE
===================================================== */

@media (max-width: 1000px) {

    .seg-datos {
        grid-template-columns: repeat(2, 1fr);
    }

    .seg-dato {
        border-bottom: 1px solid #EEEAE7;
    }

    .seg-info-grid {
        grid-template-columns: 1fr;
    }

    .seg-history-item {
        grid-template-columns: 80px 18px 1fr;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# FUNCIONES
# =========================================================

def limpio(valor, defecto="—"):
    """Convierte valores vacíos o NaN en texto legible."""

    if valor is None:
        return defecto

    try:
        if pd.isna(valor):
            return defecto
    except Exception:
        pass

    texto = str(valor).strip()

    return texto if texto else defecto


def fecha_partes(valor):
    """
    Convierte la fecha recibida desde n8n en:
    fecha -> 25/10/2026
    hora  -> 06:10
    """

    if not valor:
        return "—", ""

    try:
        fecha = pd.to_datetime(valor)

        return (
            fecha.strftime("%d/%m/%Y"),
            fecha.strftime("%H:%M")
        )

    except Exception:
        return str(valor), ""


def indice_estado(ticket):
    """
    Traduce los estados actuales del ticket a una etapa visual.

    No modifica datos.
    Solo sirve para representar el proceso.
    """

    interno = limpio(
        ticket.get("estado_interno"),
        ""
    ).lower()

    cliente = limpio(
        ticket.get("estado_cliente"),
        ""
    ).lower()

    if interno in [
        "cerrado",
        "finalizado",
    ]:
        return 4

    if interno in [
        "en ejecución",
        "ejecución",
        "en ejecucion",
        "ejecucion",
    ]:
        return 3

    if interno in [
        "inspección",
        "inspeccion",
        "visita programada",
        "programado",
    ]:
        return 2

    if interno in [
        "en gestión",
        "en gestion",
        "contactado",
        "asignado",
    ]:
        return 1

    if cliente in [
        "en proceso",
    ]:
        return 1

    return 0


# =========================================================
# ENCABEZADO
# =========================================================

st.html(
    '<div class="seg-kicker">Gestión del caso</div>'
)

st.title("Seguimiento de solicitud")

st.html(
    '<div class="seg-subtitle">'
    'Consulta el estado actual y la evolución de una solicitud de Posventa.'
    '</div>'
)


# =========================================================
# CARGAR INFORMACIÓN
# =========================================================

try:

    # =====================================================
    # TICKETS
    # =====================================================

    response_tickets = requests.get(
        API_TICKETS,
        timeout=10
    )

    response_tickets.raise_for_status()

    tickets = response_tickets.json()

    if not tickets:
        st.info("No hay solicitudes registradas.")
        st.stop()

    df_tickets = pd.DataFrame(tickets)

    if "radicado" not in df_tickets.columns:
        st.error(
            "Los datos recibidos no contienen el campo radicado."
        )
        st.stop()

    df_tickets = df_tickets[
        df_tickets["radicado"].notna()
    ].copy()


    # =====================================================
    # SELECTOR
    # =====================================================

    radicados = (
        df_tickets["radicado"]
        .astype(str)
        .tolist()
    )

    radicado_url = st.query_params.get(
    "radicado"
    )

    indice_inicial = 0

    if radicado_url in radicados:
     indice_inicial = radicados.index(
         radicado_url
     )

    radicado_seleccionado = st.selectbox(
     "Selecciona una solicitud",
     radicados,
     index=indice_inicial
    )

    coincidencias = df_tickets[
        df_tickets["radicado"].astype(str)
        == radicado_seleccionado
    ]

    if coincidencias.empty:
        st.warning(
            "No fue posible localizar la solicitud seleccionada."
        )
        st.stop()

    ticket = coincidencias.iloc[0]


    # =====================================================
    # DATOS DEL CASO
    # =====================================================

    radicado = limpio(
        ticket.get("radicado")
    )

    cliente = limpio(
        ticket.get("nombre_cliente")
    )

    proyecto = limpio(
        ticket.get("proyecto")
    )

    torre = limpio(
        ticket.get("torre_etapa")
    )

    apartamento = limpio(
        ticket.get("apartamento")
    )

    problema = limpio(
        ticket.get("problema")
    )

    ubicacion = limpio(
        ticket.get("ubicacion")
    )

    estado_interno = limpio(
        ticket.get("estado_interno")
    )

    estado_cliente = limpio(
        ticket.get("estado_cliente")
    )

    canal = limpio(
        ticket.get("canal")
    )


    # Inmueble

    if torre == "—" and apartamento == "—":
        inmueble = "—"

    elif torre == "—":
        inmueble = f"Apto {apartamento}"

    elif apartamento == "—":
        inmueble = torre

    else:
        inmueble = f"{torre} · Apto {apartamento}"


    # =====================================================
    # HISTORIAL
    # =====================================================

    response_historial = requests.get(
        API_HISTORIAL,
        timeout=10
    )

    response_historial.raise_for_status()

    historial = response_historial.json()

    if historial:

        df_historial = pd.DataFrame(historial)

        if "radicado" in df_historial.columns:

            historial_ticket = df_historial[
                df_historial["radicado"].astype(str)
                == radicado
            ].copy()

        else:
            historial_ticket = pd.DataFrame()

    else:
        historial_ticket = pd.DataFrame()


    # =====================================================
    # ORDENAR HISTORIAL
    # =====================================================

    if (
        not historial_ticket.empty
        and "fecha" in historial_ticket.columns
    ):

        historial_ticket["fecha_orden"] = pd.to_datetime(
            historial_ticket["fecha"],
            errors="coerce"
        )

        historial_ticket = historial_ticket.sort_values(
            "fecha_orden",
            ascending=False
        )


    # =====================================================
    # DISTRIBUCIÓN PRINCIPAL
    # =====================================================

    columna_principal, columna_historial = st.columns(
        [2.15, 1.55],
        gap="large"
    )


    # =====================================================
    # COLUMNA PRINCIPAL
    # =====================================================

    with columna_principal:

        # =================================================
        # RESUMEN DEL CASO
        # =================================================

        resumen_html = f"""
        <div class="seg-case">

            <div class="seg-case-header">

                <div>

                    <div class="seg-radicado-label">
                        Radicado
                    </div>

                    <div class="seg-radicado">
                        {escape(radicado)}
                    </div>

                </div>

                <div class="seg-estado">
                    {escape(estado_interno)}
                </div>

            </div>


            <div class="seg-datos">

                <div class="seg-dato">

                    <div class="seg-dato-label">
                        Cliente
                    </div>

                    <div class="seg-dato-value">
                        {escape(cliente)}
                    </div>

                </div>


                <div class="seg-dato">

                    <div class="seg-dato-label">
                        Proyecto
                    </div>

                    <div class="seg-dato-value">
                        {escape(proyecto)}
                    </div>

                </div>


                <div class="seg-dato">

                    <div class="seg-dato-label">
                        Inmueble
                    </div>

                    <div class="seg-dato-value">
                        {escape(inmueble)}
                    </div>

                </div>


                <div class="seg-dato">

                    <div class="seg-dato-label">
                        Estado visible al cliente
                    </div>

                    <div class="seg-dato-value">
                        {escape(estado_cliente)}
                    </div>

                </div>

            </div>

        </div>
        """

        st.html(resumen_html)


        # =================================================
        # PROGRESO
        # =================================================

        etapas = [
            "Reportado",
            "En gestión",
            "Inspección",
            "Ejecución",
            "Cerrado",
        ]

        etapa_actual = indice_estado(ticket)

        progreso_html = """
        <div class="seg-progress-box">

            <div class="seg-section-title">
                Estado de la solicitud
            </div>

            <div class="seg-progress">
        """

        for indice, etapa in enumerate(etapas):

            if indice < etapa_actual:

                clase = "completed"
                contenido = "✓"

            elif indice == etapa_actual:

                clase = "current"
                contenido = str(indice + 1)

            else:

                clase = ""
                contenido = str(indice + 1)


            progreso_html += f"""
            <div class="seg-step {clase}">

                <div class="seg-circle">
                    {contenido}
                </div>

                <div class="seg-step-label">
                    {escape(etapa)}
                </div>

            </div>
            """


        progreso_html += """
            </div>

        </div>
        """

        st.html(progreso_html)


        # =================================================
        # INFORMACIÓN DEL CASO
        # =================================================

        informacion_html = f"""
        <div class="seg-info-grid">

            <div class="seg-info-box">

                <div class="seg-info-label">
                    Problema reportado
                </div>

                <div class="seg-info-value">
                    {escape(problema)}
                </div>

            </div>


            <div class="seg-info-box">

                <div class="seg-info-label">
                    Ubicación
                </div>

                <div class="seg-info-value">
                    {escape(ubicacion)}
                </div>

            </div>

        </div>
        """

        st.html(informacion_html)


    # =====================================================
    # COLUMNA DERECHA — HISTORIAL
    # =====================================================

    with columna_historial:

        historial_html = """
        <div class="seg-history">

            <div class="seg-history-title">
                Historial
            </div>
        """


        if historial_ticket.empty:

            historial_html += """
            <div style="
                color:#928A8D;
                font-size:13px;
                line-height:1.5;
            ">
                Esta solicitud todavía no tiene movimientos registrados.
            </div>
            """


        else:

            # =================================================
            # SOLO LOS 5 MOVIMIENTOS MÁS RECIENTES
            # =================================================

            historial_reciente = historial_ticket.head(5)

            total_movimientos = len(historial_ticket)


            for posicion, (_, evento) in enumerate(
                historial_reciente.iterrows()
            ):

                # -------------------------------------------------
                # FECHA
                # -------------------------------------------------

                fecha, hora = fecha_partes(
                    evento.get("fecha")
                )


                # -------------------------------------------------
                # DATOS DEL EVENTO
                # -------------------------------------------------

                tipo = limpio(
                    evento.get("tipo_evento"),
                    "Movimiento"
                )

                actor = limpio(
                    evento.get("actor")
                )

                anterior_interno = limpio(
                    evento.get("estado_interno_anterior")
                )

                nuevo_interno = limpio(
                    evento.get("estado_interno_nuevo")
                )

                anterior_cliente = limpio(
                    evento.get("estado_cliente_anterior")
                )

                nuevo_cliente = limpio(
                    evento.get("estado_cliente_nuevo")
                )


                # -------------------------------------------------
                # EL PRIMER EVENTO ES EL MÁS RECIENTE
                # -------------------------------------------------

                clase_punto = (
                    "seg-history-dot recent"
                    if posicion == 0
                    else "seg-history-dot"
                )


                historial_html += f"""
                <div class="seg-history-item">

                    <div class="seg-history-time">

                        <span class="seg-history-date">
                            {escape(fecha)}
                        </span>

                        <span class="seg-history-hour">
                            {escape(hora)}
                        </span>

                    </div>


                    <div class="seg-history-line">

                        <div class="{clase_punto}">
                        </div>

                    </div>


                    <div class="seg-history-content">

                        <div class="seg-history-event">
                            {escape(tipo)}
                        </div>


                        <div class="seg-history-change">

                            {escape(anterior_interno)}

                            →

                            <strong>
                                {escape(nuevo_interno)}
                            </strong>

                        </div>


                        <div class="seg-history-client">

                            Cliente:

                            {escape(anterior_cliente)}

                            →

                            <strong>
                                {escape(nuevo_cliente)}
                            </strong>

                        </div>


                        <div class="seg-history-actor">
                            {escape(actor)}
                        </div>

                    </div>

                </div>
                """


            # =================================================
            # INDICADOR SI HAY MÁS DE CINCO EVENTOS
            # =================================================

            if total_movimientos > 5:

                restantes = total_movimientos - 5

                historial_html += f"""
                <div class="seg-history-more">
                    Mostrando los 5 movimientos más recientes
                    · {restantes} movimiento(s) anterior(es)
                </div>
                """


        historial_html += """
        </div>
        """

        st.html(historial_html)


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
        "n8n respondió, pero la información recibida "
        "no es JSON válido."
    )


except Exception as error:

    st.error(
        "Ocurrió un error al cargar el seguimiento."
    )

    st.code(
        str(error)
    )