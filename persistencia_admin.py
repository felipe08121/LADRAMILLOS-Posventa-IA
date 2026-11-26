"""Persistencia local e independiente de chats administrativos del prototipo."""

from __future__ import annotations

import json
import re
import secrets
import sqlite3
from pathlib import Path

RUTA_BD = Path(__file__).resolve().parent / "datos_admin" / "conversaciones_posventa.sqlite3"
ID_PATTERN = re.compile(r"\Aadmin_[A-Za-z0-9_-]{28,80}\Z")


def nuevo_id() -> str:
    return "admin_" + secrets.token_urlsafe(32)


def id_valido(valor: str) -> bool:
    return isinstance(valor, str) and bool(ID_PATTERN.fullmatch(valor))


def conectar() -> sqlite3.Connection:
    RUTA_BD.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(RUTA_BD), timeout=20)
    conn.execute("PRAGMA busy_timeout=20000")
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS conversaciones_admin (
            id TEXT PRIMARY KEY,
            creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS mensajes_admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversacion_id TEXT NOT NULL,
            rol TEXT NOT NULL CHECK (rol IN ('user','assistant')),
            texto TEXT NOT NULL,
            fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            tarjeta_json TEXT,
            FOREIGN KEY(conversacion_id) REFERENCES conversaciones_admin(id)
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_admin_sesion ON mensajes_admin(conversacion_id,id)")
    return conn


def cargar(session_id: str) -> list[dict]:
    if not id_valido(session_id):
        raise ValueError("Identificador de sesión inválido")
    conn = conectar()
    try:
        with conn:
            conn.execute("INSERT OR IGNORE INTO conversaciones_admin(id) VALUES (?)", (session_id,))
        rows = conn.execute(
            "SELECT rol, texto, fecha, tarjeta_json FROM mensajes_admin "
            "WHERE conversacion_id=? ORDER BY id", (session_id,)
        ).fetchall()
        mensajes = []
        for rol, texto, fecha, tarjeta in rows:
            try:
                detalle = json.loads(tarjeta) if tarjeta else None
            except (TypeError, ValueError):
                detalle = None
            mensajes.append({"role": rol, "texto": texto, "fecha": fecha, "tarjeta": detalle})
        return mensajes
    finally:
        conn.close()


def agregar(session_id: str, rol: str, texto: str, tarjeta: dict | None = None) -> None:
    if not id_valido(session_id) or rol not in ("user", "assistant"):
        raise ValueError("Parámetros de mensaje inválidos")
    conn = conectar()
    try:
        with conn:
            conn.execute("INSERT OR IGNORE INTO conversaciones_admin(id) VALUES (?)", (session_id,))
            conn.execute(
                "INSERT INTO mensajes_admin(conversacion_id,rol,texto,tarjeta_json) VALUES (?,?,?,?)",
                (session_id, rol, texto, json.dumps(tarjeta, ensure_ascii=False) if tarjeta else None)
            )
    finally:
        conn.close()
