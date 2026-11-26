"""Puente servidor-a-servidor entre el chat administrativo Streamlit y n8n."""

from __future__ import annotations

import os
import re
from typing import Any

import requests

CHAT_URL_PREDETERMINADA = (
    "http://127.0.0.1:5678/webhook/a40953ae-f32c-5e00-a5e9-2dc2e6fb86af/chat"
)
API_TICKETS = "http://127.0.0.1:5678/webhook/tickets"


class ErrorConexionChat(Exception):
    pass


def configuracion(nombre: str, defecto: str = "") -> str:
    """Prioriza variable de entorno; también permite secrets.toml de Streamlit."""
    valor = os.getenv(nombre, "").strip()
    if valor:
        return valor
    try:
        import streamlit as st
        valor = str(st.secrets.get(nombre, "") or "").strip()
        if valor:
            return valor
    except Exception:
        pass
    return defecto


def extraer_texto(datos: Any) -> str:
    """Admite respuestas del agente como texto, objetos o arrays anidados de n8n."""
    if isinstance(datos, str):
        return datos.strip()
    if isinstance(datos, list):
        for item in datos:
            resultado = extraer_texto(item)
            if resultado:
                return resultado
    if isinstance(datos, dict):
        # Priorizar siempre campos de salida del asistente, no entrada del usuario.
        for clave in (
            "output", "text", "response", "answer", "content",
            "data", "result", "results", "items", "messages", "message",
            "json", "body", "payload",
        ):
            if clave in datos:
                resultado = extraer_texto(datos[clave])
                if resultado:
                    return resultado
    return ""


def enviar(session_id: str, mensaje: str) -> str:
    url = configuracion("CHAT_ADMIN_WEBHOOK_URL", CHAT_URL_PREDETERMINADA)
    if not url.startswith(("http://", "https://")) or not url.endswith("/chat"):
        raise ErrorConexionChat("Configura CHAT_ADMIN_WEBHOOK_URL con la URL de producción del Chat Trigger.")
    try:
        respuesta = requests.post(
            url,
            json={"action": "sendMessage", "sessionId": session_id, "chatInput": mensaje},
            headers={"Accept": "application/json"},
            timeout=(10, int(os.getenv("CHAT_ADMIN_TIMEOUT_S", "600"))),
        )
        respuesta.raise_for_status()
    except requests.exceptions.Timeout as exc:
        raise ErrorConexionChat(
            "n8n/Ollama superó el tiempo de espera. Comprueba las ejecuciones y las tablas "
            "antes de repetir la acción; podría haberse completado."
        ) from exc
    except requests.exceptions.RequestException as exc:
        codigo = getattr(getattr(exc, "response", None), "status_code", None)
        detalle = f" (HTTP {codigo})" if codigo else ""
        raise ErrorConexionChat(
            f"No fue posible completar la conexión con el chat de n8n{detalle}. "
            "Comprueba que Docker esté activo, el workflow publicado y el Chat Trigger "
            "configurado para devolver la respuesta al finalizar el último nodo."
        ) from exc
    try:
        contenido = respuesta.json()
    except ValueError as exc:
        raise ErrorConexionChat(
            "El Chat Trigger no devolvió JSON. Usa el modo de respuesta 'When Last Node Finishes'."
        ) from exc
    texto = extraer_texto(contenido)
    if not texto:
        claves = ", ".join(str(c)[:35] for c in contenido.keys()) if isinstance(contenido, dict) else type(contenido).__name__
        raise ErrorConexionChat(
            f"n8n devolvió JSON, pero sin mensaje del agente. Claves recibidas: {claves[:190]}. "
            "Revisa Executions: el último nodo debe devolver la respuesta del AI Agent "
            "en output/text y el Chat Trigger debe responder al finalizar el último nodo. "
            "Verifica además que CHAT_ADMIN_WEBHOOK_URL pertenezca al workflow del agente administrativo."
        )
    return texto


def buscar_tarjeta(texto_respuesta: str) -> dict | None:
    encontrados = re.findall(r"\bJM-\d{3,8}\b", texto_respuesta or "", re.IGNORECASE)
    if not encontrados:
        return None
    radicado = encontrados[-1].upper()
    try:
        respuesta = requests.get(os.getenv("POSVENTA_API_TICKETS", API_TICKETS), timeout=8)
        respuesta.raise_for_status()
        filas = respuesta.json()
    except (requests.exceptions.RequestException, ValueError):
        return None
    if isinstance(filas, dict):
        filas = filas.get("data", filas.get("tickets", []))
    if not isinstance(filas, list):
        return None
    for ticket in filas:
        if isinstance(ticket, dict) and str(ticket.get("radicado", "")).strip().upper() == radicado:
            campos = (
                "radicado", "estado_interno", "estado_cliente", "nombre_cliente", "proyecto",
                "torre_etapa", "apartamento", "problema", "ubicacion"
            )
            return {campo: str(ticket.get(campo) or "") for campo in campos}
    return None
