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

/* =========================================================
   ENCABEZADO
========================================================= */

.tickets-kicker {
    color: #651B2B;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.tickets-title {
    color: #282326;
    font-size: 36px;
    line-height: 1.1;
    font-weight: 700;
    margin: 0;
}

.tickets-subtitle {
    color: #7A7376;
    font-size: 14px;
    margin-top: 8px;
    margin-bottom: 24px;
}


/* =========================================================
   TABLA
========================================================= */

[data-testid="stDataFrame"] {
    border: 1px solid #DDD8D5 !important;
    border-radius: 0 !important;
    background: white !important;
}


/* =========================================================
   CONTENEDORES STREAMLIT
========================================================= */

[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 0 !important;
    border-color: #DDD8D5 !important;
    box-shadow: none !important;
}


/* =========================================================
   INPUTS
========================================================= */

[data-baseweb="select"] > div {
    border-radius: 0 !important;
}

[data-testid="stTextInput"] input {
    border-radius: 0 !important;
}


/* =========================================================
   BOTÓN EXPORTAR
========================================================= */

.stDownloadButton > button {
    background: white !important;
    color: #4F1421 !important;
    border: 1px solid #CFC7C4 !important;
    border-radius: 0 !important;
    font-weight: 600;
}

.stDownloadButton > button:hover {
    background: #F4ECEE !important;
    color: #4F1421 !important;
    border-color: #651B2B !important;
}


/* =========================================================
   BOTONES
========================================================= */

 .stButton > button {
    background-color: #651B2B !important;
    color: #FFFFFF !important;
    border: 1px solid #651B2B !important;
    border-radius: 0 !important;
    font-weight: 600 !important;
 }

 /* Fuerza a blanco también el texto interno que genera Streamlit */
 .stButton > button p,
 .stButton > button span {
    color: #FFFFFF !important;
 }

 .stButton > button:hover {
    background-color: #4F1421 !important;
    color: #FFFFFF !important;
    border-color: #4F1421 !important;
 }

  .stButton > button:hover p,
  .stButton > button:hover span {
    color: #FFFFFF !important;
 }


/* =========================================================
   DIVISORES
========================================================= */

hr {
    margin-top: 1.7rem !important;
    margin-bottom: 1.7rem !important;
}


/* =========================================================
   DETALLE DEL TICKET
========================================================= */

.ticket-detail {
    background: #FFFFFF;
    border: 1px solid #DDD8D5;
    margin-top: 6px;
}

.ticket-detail-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    padding: 22px 24px;
    border-bottom: 1px solid #E8E3E0;
}

.ticket-detail-kicker {
    color: #7A7376;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.1px;
    text-transform: uppercase;
    margin-bottom: 7px;
}

.ticket-detail-radicado {
    color: #282326;
    font-size: 28px;
    font-weight: 700;
    line-height: 1;
}

.ticket-status {
    border: 1px solid #D8C9A8;
    background: #FBF7EC;
    color: #755D28;
    padding: 7px 13px;
    font-size: 12px;
    font-weight: 650;
}

.ticket-status.gestion {
    background: #EDF3F8;
    border-color: #C6D6E2;
    color: #365B73;
}

.ticket-status.cerrado {
    background: #ECF5EF;
    border-color: #C7DDCD;
    color: #366247;
}


/* =========================================================
   CAMPOS DEL TICKET
========================================================= */

.ticket-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
}

.ticket-field {
    padding: 18px 24px;
    border-right: 1px solid #EEE9E6;
    border-bottom: 1px solid #EEE9E6;
}

.ticket-field:nth-child(3n) {
    border-right: none;
}

.ticket-label {
    color: #8A8285;
    font-size: 10px;
    font-weight: 600;
    margin-bottom: 6px;
}

.ticket-value {
    color: #282326;
    font-size: 14px;
    font-weight: 550;
}

.ticket-wide {
    padding: 18px 24px;
    border-bottom: 1px solid #EEE9E6;
}

.ticket-wide:last-child {
    border-bottom: none;
}


/* =========================================================
   HISTORIAL
========================================================= */

.history-heading {
    color: #282326;
    font-size: 26px;
    font-weight: 700;
    margin-bottom: 4px;
}

.history-subtitle {
    color: #7A7376;
    font-size: 13px;
    margin-bottom: 18px;
}

.history-box {
    background: #FFFFFF;
    border: 1px solid #DDD8D5;
}

.history-item {
    display: grid;
    grid-template-columns: 125px 24px 1fr;
    min-height: 120px;
    border-bottom: 1px solid #E8E3E0;
}

.history-item:last-child {
    border-bottom: none;
}

.history-date {
    padding: 20px 15px;
    color: #847C7F;
    font-size: 11px;
    text-align: right;
    white-space: nowrap;
}

.history-line {
    position: relative;
    display: flex;
    justify-content: center;
    padding-top: 24px;
}

.history-line::after {
    content: "";
    position: absolute;
    top: 0;
    bottom: 0;
    width: 1px;
    background: #DED7D4;
}

.history-dot {
    position: relative;
    z-index: 2;
    width: 9px;
    height: 9px;
    background: #651B2B;
    border: 3px solid #F4ECEE;
}

.history-content {
    padding: 18px 22px 20px 20px;
}

.history-title {
    color: #282326;
    font-size: 14px;
    font-weight: 700;
    margin-bottom: 13px;
}

.history-changes {
    display: grid;
    grid-template-columns: 1fr 1fr;
    border: 1px solid #EEE9E6;
    margin-bottom: 12px;
}

.history-change {
    padding: 11px 13px;
}

.history-change:first-child {
    border-right: 1px solid #EEE9E6;
}

.history-label {
    color: #8A8285;
    font-size: 10px;
    margin-bottom: 5px;
}

.history-value {
    color: #393235;
    font-size: 13px;
}

.history-new {
    color: #651B2B;
    font-weight: 650;
}

.history-footer {
    display: flex;
    flex-wrap: wrap;
    gap: 12px 28px;
    color: #7A7376;
    font-size: 11px;
}

.history-footer strong {
    color: #514A4D;
    font-weight: 600;
}


/* =========================================================
   RESPONSIVE
========================================================= */

@media (max-width: 900px) {

    .ticket-grid {
        grid-template-columns: 1fr;
    }

    .ticket-field {
        border-right: none;
    }

    .history-item {
        grid-template-columns: 1fr;
    }

    .history-date {
        text-align: left;
        padding: 15px 18px 4px 18px;
    }

    .history-line {
        display: none;
    }

    .history-changes {
        grid-template-columns: 1fr;
    }

    .history-change:first-child {
        border-right: none;
        border-bottom: 1px solid #EEE9E6;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# FUNCIONES
# =========================================================

def texto(valor):

    if valor is None:
        return "—"

    try:
        if pd.isna(valor):
            return "—"
    except Exception:
        pass

    valor = str(valor).strip()

    if valor.lower() in ("", "none", "nan", "null"):
        return "—"

    return valor


def html_text(valor):
    return escape(texto(valor))


def fecha_legible(valor):

    if valor is None:
        return "—"

    try:

        fecha = pd.to_datetime(
            valor,
            errors="coerce",
            utc=True
        )

        if pd.isna(fecha):
            return texto(valor)

        fecha = fecha.tz_convert(
            "America/Bogota"
        )

        return fecha.strftime(
            "%d/%m/%Y · %H:%M"
        )

    except Exception:
        return texto(valor)


def inmueble(fila):

    torre = texto(
        fila.get("torre_etapa")
    )

    apartamento = texto(
        fila.get("apartamento")
    )

    if torre == "—" and apartamento == "—":
        return "—"

    if torre == "—":
        return f"Apto {apartamento}"

    if apartamento == "—":
        return torre

    return f"{torre} · Apto {apartamento}"


# =========================================================
# CARGAR DATOS
# =========================================================

try:

    response = requests.get(
        API_TICKETS,
        timeout=10
    )

    response.raise_for_status()

    tickets = response.json()

    if not tickets:
        st.info("No hay solicitudes registradas.")
        st.stop()

    df = pd.DataFrame(tickets)


    # =====================================================
    # ENCABEZADO
    # =====================================================

    col_titulo, col_exportar = st.columns(
        [5, 1]
    )

    with col_titulo:

        st.markdown(
            '<div class="tickets-kicker">'
            'Gestión de casos'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="tickets-title">'
            'Tickets de Posventa'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="tickets-subtitle">'
            'Consulta y administra las solicitudes registradas.'
            '</div>',
            unsafe_allow_html=True
        )


    with col_exportar:

        st.write("")
        st.write("")

        csv = df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "Exportar",
            data=csv,
            file_name="tickets_posventa.csv",
            mime="text/csv",
            width="stretch"
        )


    # =====================================================
    # ESTADÍSTICAS DEL ÁREA DE POSVENTA
    # =====================================================

    st.divider()
    st.markdown(
        '<div style="color:#651B2B;font-size:11px;letter-spacing:1.3px;'
        'text-transform:uppercase;font-weight:700;margin-bottom:7px">'
        'Panel de indicadores</div>',
        unsafe_allow_html=True,
    )
    st.subheader("Resumen de solicitudes")
    st.caption("Indicadores calculados con los registros actuales de tickets de n8n, antes de aplicar filtros.")

    if "estado_interno" in df.columns:
        estados_base = df["estado_interno"].fillna("Sin estado").astype(str).str.strip()
        estados_base = estados_base.replace("", "Sin estado")
    else:
        estados_base = pd.Series(["Sin estado"] * len(df), index=df.index)

    estados_normalizados = estados_base.str.casefold()
    total_tickets = len(df)
    total_generados = int(estados_normalizados.isin(["generado", "reportado"]).sum())
    total_gestion = int(estados_normalizados.isin(["en gestión", "en gestion", "asignado", "contactado"]).sum())
    total_cerrados = int(estados_normalizados.isin(["cerrado", "finalizado"]).sum())

    m1, m2, m3, m4 = st.columns(4, gap="small")
    with m1:
        st.metric("Total de solicitudes", total_tickets)
    with m2:
        st.metric("Generadas", total_generados)
    with m3:
        st.metric("En gestión", total_gestion)
    with m4:
        st.metric("Cerradas", total_cerrados)

    col_chart_1, col_chart_2 = st.columns(2, gap="medium")
    with col_chart_1:
        with st.container(border=True):
            st.markdown("**Solicitudes por estado interno**")
            conteo_estado = estados_base.value_counts().rename_axis("Estado").reset_index(name="Solicitudes")
            if not conteo_estado.empty:
                st.bar_chart(
                    conteo_estado,
                    x="Estado", y="Solicitudes",
                    color="#651B2B", horizontal=True,
                    height=280,
                )
            else:
                st.caption("Aún no hay registros para mostrar.")

    with col_chart_2:
        with st.container(border=True):
            st.markdown("**Solicitudes por proyecto**")
            if "proyecto" in df.columns:
                proyectos_base = df["proyecto"].fillna("Sin proyecto").astype(str).str.strip()
                proyectos_base = proyectos_base.replace("", "Sin proyecto")
                conteo_proyectos = proyectos_base.value_counts().head(8).rename_axis("Proyecto").reset_index(name="Solicitudes")
            else:
                conteo_proyectos = pd.DataFrame(columns=["Proyecto", "Solicitudes"])
            if not conteo_proyectos.empty:
                st.bar_chart(
                    conteo_proyectos,
                    x="Proyecto", y="Solicitudes",
                    color="#A47A58", height=280,
                )
            else:
                st.caption("Aún no hay proyectos para mostrar.")

    st.divider()

    # =====================================================
    # FILTROS
    # =====================================================

    col_buscar, col_estado, col_proyecto = st.columns(
        [3.4, 1.3, 1.3],
        gap="small"
    )


    with col_buscar:

        busqueda = st.text_input(
            "Buscar",
            placeholder="Radicado, cliente, proyecto o problema",
            key="tickets_busqueda_v6"
        )


    if "estado_interno" in df.columns:

        estados = sorted(
            df["estado_interno"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

    else:
        estados = []


    with col_estado:

        estado_seleccionado = st.selectbox(
            "Estado",
            ["Todos"] + estados,
            index=0,
            key="tickets_estado_v6"
        )


    if "proyecto" in df.columns:

        proyectos = sorted(
            df["proyecto"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

    else:
        proyectos = []


    with col_proyecto:

        proyecto_seleccionado = st.selectbox(
            "Proyecto",
            ["Todos"] + proyectos,
            index=0,
            key="tickets_proyecto_v6"
        )


    # =====================================================
    # FILTRADO
    # =====================================================

    df_filtrado = df.copy()


    if busqueda.strip():

        termino = busqueda.strip()

        mascara = pd.Series(
            False,
            index=df_filtrado.index
        )

        campos = [
            "radicado",
            "nombre_cliente",
            "proyecto",
            "torre_etapa",
            "apartamento",
            "problema",
            "ubicacion"
        ]

        for campo in campos:

            if campo in df_filtrado.columns:

                mascara |= (
                    df_filtrado[campo]
                    .fillna("")
                    .astype(str)
                    .str.contains(
                        termino,
                        case=False,
                        regex=False
                    )
                )

        df_filtrado = df_filtrado[mascara]


    if (
        estado_seleccionado != "Todos"
        and "estado_interno" in df_filtrado.columns
    ):

        df_filtrado = df_filtrado[
            df_filtrado["estado_interno"]
            .astype(str)
            .eq(estado_seleccionado)
        ]


    if (
        proyecto_seleccionado != "Todos"
        and "proyecto" in df_filtrado.columns
    ):

        df_filtrado = df_filtrado[
            df_filtrado["proyecto"]
            .astype(str)
            .eq(proyecto_seleccionado)
        ]


    # Muy importante:
    # hacemos que las posiciones vuelvan a ser 0,1,2...
    # para que la selección del dataframe coincida.
    df_filtrado = df_filtrado.reset_index(
        drop=True
    )


    # =====================================================
    # TABLA
    # =====================================================

    st.markdown(
        f"**Todos los tickets** "
        f"<span style='color:#8B8386;font-weight:400;'>"
        f"· {len(df_filtrado)} resultado(s)"
        f"</span>",
        unsafe_allow_html=True
    )


    if df_filtrado.empty:

        st.info(
            "No se encontraron solicitudes "
            "con los filtros seleccionados."
        )

        st.stop()


    tabla = pd.DataFrame()


    tabla["Radicado"] = (
        df_filtrado["radicado"]
        .apply(texto)
        .tolist()
    )

    tabla["Proyecto"] = (
        df_filtrado["proyecto"]
        .apply(texto)
        .tolist()
    )

    tabla["Cliente"] = (
        df_filtrado["nombre_cliente"]
        .apply(texto)
        .tolist()
    )

    tabla["Inmueble"] = (
        df_filtrado
        .apply(
            inmueble,
            axis=1
        )
        .tolist()
    )

    tabla["Ubicación"] = (
        df_filtrado["ubicacion"]
        .apply(texto)
        .tolist()
    )

    tabla["Estado"] = (
        df_filtrado["estado_interno"]
        .apply(texto)
        .tolist()
    )


    if "updatedAt" in df_filtrado.columns:

        tabla["Última actualización"] = (
            df_filtrado["updatedAt"]
            .apply(fecha_legible)
            .tolist()
        )


    evento_tabla = st.dataframe(
        tabla,
        width="stretch",
        height="content",
        row_height=46,
        hide_index=True,

        on_select="rerun",
        selection_mode="single-row",

        key="tabla_tickets_v7",
        placeholder="—",

        column_config={

            "Radicado": st.column_config.TextColumn(
                "Radicado",
                width=105
            ),

            "Proyecto": st.column_config.TextColumn(
                "Proyecto",
                width=150
            ),

            "Cliente": st.column_config.TextColumn(
                "Cliente",
                width=185
            ),

            "Inmueble": st.column_config.TextColumn(
                "Inmueble",
                width=190
            ),

            "Ubicación": st.column_config.TextColumn(
                "Ubicación",
                width=245
            ),

            "Estado": st.column_config.TextColumn(
                "Estado",
                width=120
            ),

            "Última actualización": st.column_config.TextColumn(
                "Última actualización",
                width=175
            )
        }
    )


    # =====================================================
    # SELECCIÓN
    # =====================================================

    filas = evento_tabla.selection.rows

    if filas and filas[0] < len(df_filtrado):

        posicion = filas[0]

    else:

        posicion = 0


    ticket = df_filtrado.iloc[posicion]

    radicado_actual = texto(
        ticket.get("radicado")
    )


    # =====================================================
    # ACCIONES DEL TICKET
    # =====================================================

    st.divider()

    espacio, col_seguimiento = st.columns(
        [5, 1]
    )

    with col_seguimiento:

        if st.button(
            "Ver seguimiento",
            width="stretch",
            key=f"seguimiento_{radicado_actual}"
        ):

            st.switch_page(
                "views/seguimiento.py",
                query_params={
                    "radicado": radicado_actual
                }
            )


    # =====================================================
    # DETALLE
    # =====================================================

    estado_interno = texto(
        ticket.get("estado_interno")
    )

    estado_normalizado = (
        estado_interno
        .strip()
        .lower()
    )

    clase_estado = ""


    if estado_normalizado in (
        "en gestión",
        "en gestion",
        "en proceso"
    ):

        clase_estado = "gestion"


    elif estado_normalizado in (
        "cerrado",
        "finalizado"
    ):

        clase_estado = "cerrado"


    detalle_html = f"""
    <div class="ticket-detail">

        <div class="ticket-detail-header">

            <div>

                <div class="ticket-detail-kicker">
                    Detalle de la solicitud
                </div>

                <div class="ticket-detail-radicado">
                    {html_text(ticket.get("radicado"))}
                </div>

            </div>

            <div class="ticket-status {clase_estado}">
                {html_text(ticket.get("estado_interno"))}
            </div>

        </div>


        <div class="ticket-grid">

            <div class="ticket-field">
                <div class="ticket-label">
                    Cliente
                </div>

                <div class="ticket-value">
                    {html_text(ticket.get("nombre_cliente"))}
                </div>
            </div>


            <div class="ticket-field">
                <div class="ticket-label">
                    Proyecto
                </div>

                <div class="ticket-value">
                    {html_text(ticket.get("proyecto"))}
                </div>
            </div>


            <div class="ticket-field">
                <div class="ticket-label">
                    Inmueble
                </div>

                <div class="ticket-value">
                    {html_text(inmueble(ticket))}
                </div>
            </div>


            <div class="ticket-field">
                <div class="ticket-label">
                    Estado interno
                </div>

                <div class="ticket-value">
                    {html_text(ticket.get("estado_interno"))}
                </div>
            </div>


            <div class="ticket-field">
                <div class="ticket-label">
                    Estado visible para el cliente
                </div>

                <div class="ticket-value">
                    {html_text(ticket.get("estado_cliente"))}
                </div>
            </div>


            <div class="ticket-field">
                <div class="ticket-label">
                    Canal
                </div>

                <div class="ticket-value">
                    {html_text(ticket.get("canal"))}
                </div>
            </div>

        </div>


        <div class="ticket-wide">

            <div class="ticket-label">
                Problema reportado
            </div>

            <div class="ticket-value">
                {html_text(ticket.get("problema"))}
            </div>

        </div>


        <div class="ticket-wide">

            <div class="ticket-label">
                Ubicación
            </div>

            <div class="ticket-value">
                {html_text(ticket.get("ubicacion"))}
            </div>

        </div>

    </div>
    """


    st.html(
        detalle_html
    )


    # =====================================================
    # HISTORIAL
    # =====================================================

    st.divider()


    st.html(
        """
        <div class="history-heading">
            Historial de la solicitud
        </div>

        <div class="history-subtitle">
            Registro de cambios y acciones realizadas sobre el caso.
        </div>
        """
    )


    try:

        response_historial = requests.get(
            API_HISTORIAL,
            timeout=10
        )

        response_historial.raise_for_status()

        historial = response_historial.json()


        historial_ticket = [
            evento
            for evento in historial
            if texto(
                evento.get("radicado")
            ) == radicado_actual
        ]


        if not historial_ticket:

            st.info(
                "Esta solicitud todavía no tiene "
                "movimientos registrados."
            )


        else:

            historial_ticket = sorted(
                historial_ticket,
                key=lambda evento:
                    pd.to_datetime(
                        evento.get("fecha"),
                        errors="coerce",
                        utc=True
                    ),
                reverse=True
            )


            eventos_html = ""


            for evento in historial_ticket:

                fecha = fecha_legible(
                    evento.get("fecha")
                )

                interno_anterior = html_text(
                    evento.get(
                        "estado_interno_anterior"
                    )
                )

                interno_nuevo = html_text(
                    evento.get(
                        "estado_interno_nuevo"
                    )
                )

                cliente_anterior = html_text(
                    evento.get(
                        "estado_cliente_anterior"
                    )
                )

                cliente_nuevo = html_text(
                    evento.get(
                        "estado_cliente_nuevo"
                    )
                )


                eventos_html += f"""
                <div class="history-item">

                    <div class="history-date">
                        {escape(fecha)}
                    </div>


                    <div class="history-line">
                        <div class="history-dot"></div>
                    </div>


                    <div class="history-content">

                        <div class="history-title">
                            {html_text(evento.get("tipo_evento"))}
                        </div>


                        <div class="history-changes">

                            <div class="history-change">

                                <div class="history-label">
                                    Estado interno
                                </div>

                                <div class="history-value">
                                    {interno_anterior}
                                    →
                                    <span class="history-new">
                                        {interno_nuevo}
                                    </span>
                                </div>

                            </div>


                            <div class="history-change">

                                <div class="history-label">
                                    Estado visible al cliente
                                </div>

                                <div class="history-value">
                                    {cliente_anterior}
                                    →
                                    <span class="history-new">
                                        {cliente_nuevo}
                                    </span>
                                </div>

                            </div>

                        </div>


                        <div class="history-footer">

                            <div>
                                Actor:
                                <strong>
                                    {html_text(evento.get("actor"))}
                                </strong>
                            </div>

                            <div>
                                {html_text(evento.get("detalle"))}
                            </div>

                        </div>

                    </div>

                </div>
                """


            st.html(
                f"""
                <div class="history-box">
                    {eventos_html}
                </div>
                """
            )


    except requests.exceptions.RequestException as error:

        st.warning(
            "No fue posible cargar el historial."
        )

        st.code(
            str(error)
        )


    except ValueError:

        st.warning(
            "El historial recibido desde n8n "
            "no es JSON válido."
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
        "n8n respondió, pero la información "
        "recibida no es JSON válido."
    )