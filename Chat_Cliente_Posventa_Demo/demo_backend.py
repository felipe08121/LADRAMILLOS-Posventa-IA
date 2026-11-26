"""Conector de la demo con Chat Trigger de n8n (sin depender de Meta/WhatsApp)."""

from __future__ import annotations

import json
import os
from typing import Any
from urllib.parse import urlsplit

import requests


class ErrorChat(Exception):
    """Error comprensible para la interfaz de demostración."""


def validar_webhook(url: str) -> str:
    url = (url or "").strip()
    if not url or "REEMPLAZA" in url.upper() or "TU_ID" in url.upper():
        raise ErrorChat("Configura CHAT_DEMO_WEBHOOK_URL con la URL de producción de Chat Trigger del workflow 00.")
    parsed = urlsplit(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ErrorChat("La URL de n8n no es válida; debe empezar por http:// o https://.")
    if "/webhook-test/" in parsed.path:
        raise ErrorChat("Utiliza la URL de producción (/webhook/), no la URL temporal de prueba (/webhook-test/).")
    if not parsed.path.endswith("/chat"):
        raise ErrorChat("Verifica el enlace: normalmente la URL de Chat Trigger termina en /chat.")
    return url


def extraer_respuesta(data: Any) -> str:
    """Admite las respuestas JSON comunes de Chat Trigger, sin inventar respuestas."""
    if isinstance(data, list):
        for item in data:
            texto = extraer_respuesta(item)
            if texto:
                return texto
        return ""
    if isinstance(data, dict):
        for key in ("output", "text", "response", "message", "answer"):
            item = data.get(key)
            if isinstance(item, str) and item.strip():
                return item.strip()
            if isinstance(item, (dict, list)):
                texto = extraer_respuesta(item)
                if texto:
                    return texto
        return ""
    if isinstance(data, str):
        return data.strip()
    return ""


def enviar_a_n8n(url: str, session_id: str, mensaje: str) -> str:
    url = validar_webhook(url)
    payload = {
        "action": "sendMessage",
        "sessionId": session_id,
        "chatInput": mensaje,
    }

    try:
        # Se llama desde Python/Streamlit (servidor a servidor), no desde el navegador.
        # Para esta demostración no hay límite de lectura del lado Python.
        # NO se reintenta automáticamente para evitar duplicar tickets.
        # Otros intermediarios (p. ej. Cloudflare hacia n8n) sí pueden tener límites.
        response = requests.post(
            url,
            json=payload,
            headers={"Accept": "application/json"},
            timeout=(10, None),
        )
        response.raise_for_status()
    except requests.exceptions.Timeout as exc:
        raise ErrorChat(
            "Se agotó el tiempo de espera de n8n/Ollama. "
            "La operación podría continuar en el servidor; revisa Executions "
            "antes de enviar otra vez."
        ) from exc
    except requests.exceptions.HTTPError as exc:
        code = exc.response.status_code if exc.response is not None else "?"
        if code == 404:
            raise ErrorChat("El webhook no está disponible (404). Verifica la URL y publica el workflow 00.") from exc
        if code in (401, 403):
            raise ErrorChat(f"n8n rechazó la solicitud ({code}). Revisa la autenticación del Chat Trigger.") from exc
        raise ErrorChat(f"n8n respondió con error HTTP {code}. Revisa Executions del workflow 00.") from exc
    except requests.exceptions.ConnectionError as exc:
        raise ErrorChat("No fue posible conectar con n8n. Revisa Docker y el puerto 5678.") from exc
    except requests.exceptions.RequestException as exc:
        raise ErrorChat(f"Error de conexión con n8n: {type(exc).__name__}.") from exc

    try:
        data = response.json()
    except (ValueError, json.JSONDecodeError) as exc:
        raise ErrorChat("n8n no devolvió JSON. Revisa que Chat Trigger tenga Response Mode = When Last Node Finishes (sin streaming).") from exc

    texto = extraer_respuesta(data)
    if not texto:
        raise ErrorChat("El workflow respondió, pero no devolvió un campo 'output' o 'text'. Revisa su último nodo.")
    return texto
