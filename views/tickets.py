import streamlit as st
import pandas as pd
import requests
from collections import Counter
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
# PANEL DE INDICADORES
# =========================================================

st.html("""
<style>
/* Se aplica solo a las nuevas tarjetas de Tickets. */
.jm-dash {margin: 10px 0 27px; color:#282326; font-family:inherit;}
.jm-dash * {box-sizing:border-box;}
.jm-dash-heading {margin-bottom:17px;}
.jm-dash-eyebrow {font-size:11px;text-transform:uppercase;letter-spacing:1.5px;color:#651B2B;font-weight:800;}
.jm-dash-heading h2 {margin:6px 0 4px;color:#292226;font-size:25px;font-weight:750;letter-spacing:-.5px;}
.jm-dash-caption {font-size:12px;color:#8A7D81;}
.jm-dash-kpis {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-bottom:18px;}
.jm-dash-kpi {background:white;border:1px solid #E9E2E1;border-radius:15px;padding:18px 20px 16px;
   box-shadow:0 5px 18px rgba(67,38,44,.035);position:relative;overflow:hidden;min-height:109px;}
.jm-dash-kpi:before {content:'';position:absolute;inset:0 auto 0 0;width:4px;background:var(--card-color,#651B2B);}
.jm-dash-kpi .jm-label {font-size:12px;color:#817579;font-weight:600;}
.jm-dash-kpi .jm-number {font-size:32px;color:#2C2428;font-weight:800;line-height:1.25;margin-top:10px;}
.jm-dash-kpi .jm-sub {font-size:11px;color:#9B9092;}
.jm-dash-charts {display:grid;grid-template-columns:1fr 1.12fr;gap:18px;margin-bottom:18px;align-items:stretch;}
.jm-dash-card {background:white;border:1px solid #E9E2E1;border-radius:17px;overflow:hidden;
   box-shadow:0 5px 19px rgba(67,38,44,.045);min-width:0;}
.jm-dash-card-h {padding:18px 22px;border-bottom:1px solid #EFE9E6;display:flex;align-items:center;justify-content:space-between;gap:12px;}
.jm-dash-card-h b {color:#31272C;font-size:16px;letter-spacing:-.2px;}
.jm-dash-card-h small {color:#968B8D;font-size:11px;}
.jm-dash-donut-wrap {min-height:283px;display:flex;align-items:center;justify-content:center;padding:20px 5px 4px;}
.jm-dash-donut {width:min(270px,91%);max-height:260px;overflow:visible;}
.jm-dash-legend {display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:9px 20px;padding:9px 16px 20px;}
.jm-dash-legend-item {display:inline-flex;align-items:center;gap:8px;font-size:12px;color:#776A70;white-space:nowrap;}
.jm-dash-legend-item i {display:inline-block;width:11px;height:11px;border-radius:99px;flex:0 0 auto;}
.jm-dash-bars {padding:17px 19px 19px;}
.jm-dash-bars svg {width:100%;height:auto;display:block;max-height:335px;}
.jm-dash-empty {padding:75px 20px;text-align:center;color:#95888E;font-size:13px;}
.jm-dash-recent {background:white;border:1px solid #E9E2E1;border-radius:17px;overflow:hidden;box-shadow:0 5px 19px rgba(67,38,44,.045);}
.jm-dash-recent .jm-dash-card-h a {font-size:12px;color:#651B2B;text-decoration:none;font-weight:700;}
.jm-dash-recent .jm-dash-card-h a:hover {text-decoration:underline;}
.jm-dash-row {display:grid;grid-template-columns:1fr 1.45fr 1.3fr 1.1fr 1.15fr;gap:10px;align-items:center;
  padding:13px 21px;min-height:55px;border-bottom:1px solid #F1ECE9;font-size:12.5px;}
.jm-dash-row:last-child {border-bottom:0;}
.jm-dash-row.jm-head {background:#FAF8F7;color:#877C80;font-size:11px;font-weight:700;min-height:39px;padding-top:10px;padding-bottom:10px;}
.jm-dash-row .jm-rad {font-weight:800;color:#651B2B;}
.jm-dash-row .jm-project {color:#74666B;}
.jm-dash-row .jm-date {color:#83777B;font-size:11px;}
.jm-dash-pill {display:inline-flex;align-items:center;gap:6px;border-radius:20px;background:var(--pill-bg,#F5ECEE);
  color:var(--pill-color,#651B2B);padding:6px 9px;font-size:11px;font-weight:700;width:fit-content;white-space:nowrap;}
.jm-dash-pill:before {content:'';height:6px;width:6px;border-radius:50%;background:var(--pill-color,#651B2B);}
@media(max-width:1000px){.jm-dash-charts {grid-template-columns:1fr;}.jm-dash-kpis{grid-template-columns:repeat(2,minmax(0,1fr));}}
@media(max-width:650px){.jm-dash-kpis{gap:9px;}.jm-dash-kpi{padding:14px 15px;min-height:100px;}
  .jm-dash-kpi .jm-number{font-size:26px;}.jm-dash-card-h{padding:15px;}
  .jm-dash-row{grid-template-columns:1fr 1.4fr 1.1fr;gap:8px;padding:11px 13px;}
  .jm-dash-row > :nth-child(3),.jm-dash-row > :nth-child(5){display:none;}
  .jm-dash-donut-wrap{min-height:240px;}}

/* Gráficas HTML/CSS: evita SVG inline, que puede no mostrarse en st.html. */
.jm-css-donut {
  width:min(248px,90%); aspect-ratio:1/1; border-radius:50%;
  display:flex; justify-content:center; align-items:center; position:relative;
  margin:auto; background:#EFEAE8; flex:0 0 auto;
}
.jm-css-donut::before {content:"";position:absolute;inset:22%;background:#fff;border-radius:50%;}
.jm-css-donut-center {position:relative;text-align:center;z-index:1;line-height:1.2;}
.jm-css-donut-total {font-size:39px;font-weight:800;color:#33252A;}
.jm-css-donut-caption {font-size:15px;color:#918589;margin-top:5px;}
.jm-css-bars {padding:19px 22px 16px; min-height:304px;}
.jm-css-bars-layout {display:grid;grid-template-columns:26px 1fr;gap:10px;align-items:stretch;}
.jm-css-ticks {height:221px;display:flex;flex-direction:column;justify-content:space-between;
   color:#94898C;font-size:11px;text-align:right;padding:4px 0;}
.jm-css-plot {position:relative;min-width:0;height:221px;
   background:linear-gradient(to bottom, #EEE8E6 0 1px, transparent 1px 25%,
      #EEE8E6 25% calc(25% + 1px), transparent calc(25% + 1px) 50%,
      #EEE8E6 50% calc(50% + 1px), transparent calc(50% + 1px) 75%,
      #EEE8E6 75% calc(75% + 1px), transparent calc(75% + 1px) 100%);
   border-bottom:1px solid #DCD4D2;}
.jm-css-columns {position:relative;height:100%;display:grid;gap:10px;
   grid-template-columns:repeat(var(--bar-count),minmax(0,1fr));align-items:end;z-index:1;}
.jm-css-col {position:relative;height:100%;min-width:0;display:flex;justify-content:center;align-items:flex-end;}
.jm-css-bar {width:min(63px,70%);height:var(--bar-height);min-height:3px;
   background:var(--bar-color);border-radius:8px 8px 0 0;}
.jm-css-bar-num {position:absolute;bottom:calc(var(--bar-height) + 6px);
   font-size:12px;color:#6F5E64;font-weight:800;}
.jm-css-bar-labels {margin-left:36px;display:grid;grid-template-columns:repeat(var(--bar-count),minmax(0,1fr));gap:10px;}
.jm-css-bar-label {font-size:11px;color:#80747A;text-align:center;
   overflow-wrap:anywhere;line-height:1.25;margin-top:9px;}
.jm-css-bars-foot {color:#9D9294;text-align:center;font-size:11px;margin-top:14px;}
@media(max-width:680px){.jm-css-bars{padding:15px 11px;}
  .jm-css-donut{width:205px;}.jm-css-bar{width:min(44px,76%);}
  .jm-css-columns,.jm-css-bar-labels{gap:4px;}}
</style>
""")

ESTADOS_PERMITIDOS = ["Generado", "En gestión", "Inspección", "Ejecución", "Cerrado"]
COLOR_ESTADO = {
    "Generado": "#C7A258",
    "En gestión": "#651B2B",
    "Inspección": "#6996AD",
    "Ejecución": "#9276A7",
    "Cerrado": "#4B8C70",
    "Otros": "#AAA2A2",
}
FONDO_ESTADO = {
    "Generado": "#FFF4D6",
    "En gestión": "#F5E6EA",
    "Inspección": "#E7F1F5",
    "Ejecución": "#F2ECF5",
    "Cerrado": "#E4F4EA",
    "Otros": "#F1F0F0",
}


def estado_visible(valor):
    e = str(valor or "").strip().casefold()
    if e in ("generado", "reportado"):
        return "Generado"
    if e in ("en gestión", "en gestion", "asignado", "contactado"):
        return "En gestión"
    if e in ("inspección", "inspeccion", "visita programada", "programado"):
        return "Inspección"
    if e in ("ejecución", "ejecucion", "en ejecución", "en ejecucion"):
        return "Ejecución"
    if e in ("cerrado", "finalizado"):
        return "Cerrado"
    return "Otros"


def render_dona(conteos):
    """Dona construida en CSS, sin SVG para mantener compatibilidad con st.html."""
    total = sum(conteos.values())
    estados = [e for e in [*ESTADOS_PERMITIDOS, "Otros"] if conteos.get(e, 0) > 0]
    if not total:
        return '<div class="jm-dash-empty">No hay solicitudes registradas.</div>'
    partes, inicio = [], 0.0
    for i, estado in enumerate(estados):
        fin = 100.0 if i == len(estados) - 1 else inicio + 100.0 * conteos[estado] / total
        color = COLOR_ESTADO[estado]
        if len(estados) > 1:
            limite = max(inicio, fin - min(0.7, (fin - inicio) * 0.12))
            partes.extend([f"{color} {inicio:.3f}% {limite:.3f}%", f"#FFFFFF {limite:.3f}% {fin:.3f}%"])
        else:
            partes.append(f"{color} 0% 100%")
        inicio = fin
    degradado = "conic-gradient(" + ", ".join(partes) + ")"
    leyenda = "".join(
        f'<span class="jm-dash-legend-item"><i style="background:{COLOR_ESTADO[e]}"></i>'
        f'{escape(e)} ({conteos[e]})</span>' for e in estados
    )
    return (
        '<div class="jm-dash-donut-wrap">'
        f'<div class="jm-css-donut" role="img" aria-label="Distribución de {total} solicitudes por estado" '
        f'style="background:{degradado}">'
        '<div class="jm-css-donut-center">'
        f'<div class="jm-css-donut-total">{total}</div>'
        '<div class="jm-css-donut-caption">tickets</div>'
        '</div></div></div>'
        f'<div class="jm-dash-legend">{leyenda}</div>'
    )


def render_barras(proyectos):
    """Gráfico de barras en HTML/CSS; no depende de SVG ni JavaScript."""
    if not proyectos:
        return '<div class="jm-dash-empty">Aún no hay proyectos registrados.</div>'
    import math
    datos = proyectos[:7]
    maximo = max(n for _, n in datos)
    techo = max(4, int(math.ceil(maximo / 4.0) * 4))
    colores = ["#651B2B", "#823F51", "#A76E69", "#C7A258", "#805A69", "#B38B61", "#547B75"]
    barras, nombres = [], []
    for i, (nombre, n) in enumerate(datos):
        altura = 100 * n / techo
        # El texto del proyecto se escapa para que jamás se interprete como HTML.
        barras.append(
            f'<div class="jm-css-col" style="--bar-height:{altura:.3f}%;--bar-color:{colores[i]}">'
            f'<span class="jm-css-bar-num">{n}</span>'
            f'<div class="jm-css-bar" title="{escape(nombre, quote=True)}: {n} solicitudes"></div>'
            '</div>'
        )
        etiqueta = nombre if len(nombre) <= 16 else nombre[:14] + '…'
        nombres.append(f'<div class="jm-css-bar-label" title="{escape(nombre, quote=True)}">{escape(etiqueta)}</div>')
    ticks = ''.join(f'<span>{(techo * i / 4):g}</span>' for i in range(4, -1, -1))
    cant = len(datos)
    return (
        '<div class="jm-css-bars" role="img" aria-label="Solicitudes por proyecto">'
        '<div class="jm-css-bars-layout">'
        f'<div class="jm-css-ticks">{ticks}</div>'
        f'<div class="jm-css-plot"><div class="jm-css-columns" style="--bar-count:{cant}">'
        + ''.join(barras) + '</div></div></div>'
        f'<div class="jm-css-bar-labels" style="--bar-count:{cant}">' + ''.join(nombres) + '</div>'
        '<div class="jm-css-bars-foot">Solicitudes</div></div>'
    )


def html_indicadores(df_tickets):
    estados_raw = df_tickets.get("estado_interno")
    conteos = Counter(estado_visible(v) for v in estados_raw) if estados_raw is not None else Counter({"Otros": len(df_tickets)})
    total = len(df_tickets)
    metricas = [
        ("Total de solicitudes", total, "Registradas en n8n", "#651B2B"),
        ("Generadas", conteos["Generado"], "Pendientes de gestión", "#C7A258"),
        ("En gestión", conteos["En gestión"], "En atención inicial", "#6996AD"),
        ("Cerradas", conteos["Cerrado"], "Casos finalizados", "#4B8C70"),
    ]
    kpis = ''.join(
        f'<div class="jm-dash-kpi" style="--card-color:{c}"><div class="jm-label">{escape(n)}</div>'
        f'<div class="jm-number">{v}</div><div class="jm-sub">{escape(sub)}</div></div>'
        for n,v,sub,c in metricas
    )
    proyectos = df_tickets.get("proyecto")
    proyectos_contados = Counter(str(x).strip() if pd.notna(x) and str(x).strip() else "Sin proyecto" for x in proyectos) if proyectos is not None else Counter()
    lista_proyectos = sorted(proyectos_contados.items(), key=lambda x:(-x[1],x[0].casefold()))
    reciente = df_tickets.copy()
    for campo in ("updatedAt", "createdAt"):
        if campo not in reciente.columns:
            reciente[campo] = None
    reciente["_fecha"] = pd.to_datetime(reciente["updatedAt"], errors="coerce", utc=True)
    reciente["_fecha"] = reciente["_fecha"].fillna(pd.to_datetime(reciente["createdAt"], errors="coerce", utc=True))
    reciente["_id"] = pd.to_numeric(reciente["id"], errors="coerce") if "id" in reciente.columns else 0
    reciente = reciente.sort_values(["_fecha", "_id"], ascending=[False, False], na_position="last").head(6)
    filas = []
    for _, ticket in reciente.iterrows():
        estado = estado_visible(ticket.get("estado_interno"))
        fecha = ticket.get("updatedAt")
        if pd.isna(fecha) or not str(fecha).strip():
            fecha = ticket.get("createdAt")
        info_fecha = escape(fecha_legible(fecha))
        bcolor = COLOR_ESTADO[estado]
        fcolor = FONDO_ESTADO[estado]
        filas.append(
            '<div class="jm-dash-row">'
            f'<div class="jm-rad">{html_text(ticket.get("radicado"))}</div>'
            f'<div>{html_text(ticket.get("nombre_cliente"))}</div>'
            f'<div class="jm-project">{html_text(ticket.get("proyecto"))}</div>'
            f'<div><span class="jm-dash-pill" style="--pill-color:{bcolor};--pill-bg:{fcolor}">{escape(estado)}</span></div>'
            f'<div class="jm-date">{info_fecha}</div></div>'
        )
    filas_html = ''.join(filas) if filas else '<div class="jm-dash-empty">No hay solicitudes todavía.</div>'
    return f"""<section class="jm-dash" aria-label="Panel de indicadores de solicitudes">
      <div class="jm-dash-heading"><div class="jm-dash-eyebrow">Panel de indicadores</div>
      <h2>Resumen de solicitudes</h2><div class="jm-dash-caption">Información real de los tickets de n8n · Sin aplicar filtros</div></div>
      <div class="jm-dash-kpis">{kpis}</div>
      <div class="jm-dash-charts">
        <div class="jm-dash-card"><div class="jm-dash-card-h"><b>Solicitudes por estado</b><small>Estado interno</small></div>{render_dona(conteos)}</div>
        <div class="jm-dash-card"><div class="jm-dash-card-h"><b>Solicitudes por proyecto</b><small>Top de proyectos</small></div>{render_barras(lista_proyectos)}</div>
      </div>
      <div class="jm-dash-recent"><div class="jm-dash-card-h"><b>Solicitudes recientes</b><a href="#jm-tickets-listado">Ver todas ↓</a></div>
      <div class="jm-dash-row jm-head"><div>Radicado</div><div>Cliente</div><div>Proyecto</div><div>Estado</div><div>Última actualización</div></div>
      {filas_html}</div>
    </section>"""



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
    # RESUMEN VISUAL - DATOS REALES DE N8N
    # =====================================================

    st.html(html_indicadores(df))
    st.html('<div id="jm-tickets-listado"></div>')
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