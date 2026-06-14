# -*- coding: utf-8 -*-
from flask import Flask, jsonify, request, render_template
import sqlite3

app = Flask(__name__)
DB = "tareas.db"


def get_db():
    """Conexión nueva por request (simple y suficiente para SQLite)."""
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row  # permite acceder a columnas por nombre
    return conn


def init_db():
    """Crea la tabla si no existe. Se ejecuta al iniciar la app."""
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tareas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            texto TEXT NOT NULL,
            completada INTEGER NOT NULL DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


# --- Rutas de la interfaz ---

@app.route("/")
def index():
    return render_template("index.html")


# --- API REST (CRUD) ---

@app.route("/api/tareas", methods=["GET"])
def listar_tareas():
    conn = get_db()
    tareas = conn.execute("SELECT * FROM tareas ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([dict(t) for t in tareas])


@app.route("/api/tareas", methods=["POST"])
def crear_tarea():
    data = request.get_json()
    texto = data.get("texto", "").strip()
    if not texto:
        return jsonify({"error": "El texto no puede estar vacío"}), 400

    conn = get_db()
    cursor = conn.execute("INSERT INTO tareas (texto) VALUES (?)", (texto,))
    conn.commit()
    nueva_id = cursor.lastrowid
    conn.close()
    return jsonify({"id": nueva_id, "texto": texto, "completada": 0}), 201


@app.route("/api/tareas/<int:tarea_id>", methods=["PUT"])
def actualizar_tarea(tarea_id):
    data = request.get_json()
    conn = get_db()

    # Permite actualizar texto y/o estado "completada" de forma flexible
    if "texto" in data:
        conn.execute("UPDATE tareas SET texto = ? WHERE id = ?", (data["texto"], tarea_id))
    if "completada" in data:
        conn.execute("UPDATE tareas SET completada = ? WHERE id = ?", (int(data["completada"]), tarea_id))

    conn.commit()
    conn.close()
    return jsonify({"ok": True})


@app.route("/api/tareas/<int:tarea_id>", methods=["DELETE"])
def eliminar_tarea(tarea_id):
    conn = get_db()
    conn.execute("DELETE FROM tareas WHERE id = ?", (tarea_id,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)