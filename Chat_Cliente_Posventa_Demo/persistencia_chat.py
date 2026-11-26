"""Historial local para el demo de clientes. No modifica Data Tables ni n8n.

Cada visitante accede por una URL con un identificador opaco aleatorio. El identificador
es una llave de acceso a la conversación: no compartir URL con ?sesion=... .
"""

from __future__ import annotations

import re
import secrets
import sqlite3
from pathlib import Path

RUTA_BD = Path(__file__).resolve().parent / "datos_demo" / "conversaciones.sqlite3"
PATRON_ID = re.compile(r"\Acliente_[A-Za-z0-9_-]{28,80}\Z")


def id_nuevo() -> str:
    # 256 bits de aleatoriedad, improbable que dos dispositivos compartan ID.
    return "cliente_" + secrets.token_urlsafe(32)


def id_valido(session_id: str) -> bool:
    return isinstance(session_id, str) and bool(PATRON_ID.fullmatch(session_id))


def conectar() -> sqlite3.Connection:
    RUTA_BD.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(RUTA_BD), timeout=20)
    conn.execute("PRAGMA busy_timeout=20000")
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS conversaciones (
            id TEXT PRIMARY KEY,
            creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS mensajes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversacion_id TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
            texto TEXT NOT NULL,
            hora TEXT NOT NULL,
            creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (conversacion_id) REFERENCES conversaciones(id)
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_mensajes_sesion ON mensajes(conversacion_id, id)")
    return conn


def cargar_o_crear_conversacion(session_id: str, saludo: str, hora: str) -> list[dict]:
    if not id_valido(session_id):
        raise ValueError("Identificador de conversación inválido")
    conn = conectar()
    try:
        # BEGIN IMMEDIATE evita duplicar el saludo con dos pestañas simultáneas.
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("INSERT OR IGNORE INTO conversaciones(id) VALUES (?)", (session_id,))
        existe = conn.execute(
            "SELECT 1 FROM mensajes WHERE conversacion_id=? LIMIT 1", (session_id,)
        ).fetchone()
        if not existe:
            conn.execute(
                "INSERT INTO mensajes (conversacion_id, role, texto, hora) VALUES (?, 'assistant', ?, ?)",
                (session_id, saludo, hora),
            )
        rows = conn.execute(
            "SELECT role, texto, hora FROM mensajes WHERE conversacion_id=? ORDER BY id",
            (session_id,),
        ).fetchall()
        conn.commit()
        return [{"role": role, "texto": texto, "hora": hora} for role, texto, hora in rows]
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def agregar_mensaje(session_id: str, role: str, texto: str, hora: str) -> None:
    if not id_valido(session_id) or role not in ("user", "assistant"):
        raise ValueError("Datos de conversación inválidos")
    conn = conectar()
    try:
        with conn:
            conn.execute("INSERT OR IGNORE INTO conversaciones(id) VALUES (?)", (session_id,))
            conn.execute(
                "INSERT INTO mensajes (conversacion_id, role, texto, hora) VALUES (?, ?, ?, ?)",
                (session_id, role, texto, hora),
            )
    finally:
        conn.close()
