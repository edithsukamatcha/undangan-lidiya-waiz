import logging
import os
import re
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, render_template, request
import psycopg2

ROOT = Path(__file__).resolve().parent.parent
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
SQLITE_PATH = Path(os.environ.get("SQLITE_PATH", str(ROOT / "data" / "rsvp.sqlite")))

app = Flask(
    __name__,
    template_folder=str(ROOT / "templates"),
    static_folder=str(ROOT / "static"),
)
app.config["JSON_AS_ASCII"] = False


class DatabaseConfigurationError(RuntimeError):
    pass


def _postgres_url():
    if DATABASE_URL.startswith("postgres://"):
        return "postgresql://" + DATABASE_URL[len("postgres://") :]
    return DATABASE_URL


def _connect():
    database_url = _postgres_url()
    if database_url:
        return psycopg2.connect(database_url, connect_timeout=5), True

    if os.environ.get("VERCEL"):
        raise DatabaseConfigurationError(
            "DATABASE_URL belum diatur. Tambahkan URL PostgreSQL di pengaturan Environment Variables Vercel."
        )

    SQLITE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(SQLITE_PATH), timeout=10)
    connection.row_factory = sqlite3.Row
    return connection, False


def _initialize_database(connection, is_postgres):
    if is_postgres:
        sql = """
            CREATE TABLE IF NOT EXISTS rsvps (
                id BIGSERIAL PRIMARY KEY,
                name VARCHAR(80) NOT NULL,
                attendance VARCHAR(20) NOT NULL,
                wishes VARCHAR(500) NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """
    else:
        sql = """
            CREATE TABLE IF NOT EXISTS rsvps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(80) NOT NULL,
                attendance VARCHAR(20) NOT NULL,
                wishes VARCHAR(500) NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """
    cursor = connection.cursor()
    try:
        cursor.execute(sql)
        connection.commit()
    finally:
        cursor.close()


def _placeholder(is_postgres):
    return "%s" if is_postgres else "?"


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/rsvps")
def list_rsvps():
    connection = None
    try:
        connection, is_postgres = _connect()
        _initialize_database(connection, is_postgres)
        cursor = connection.cursor()
        try:
            cursor.execute(
                "SELECT name, attendance, wishes, created_at "
                "FROM rsvps ORDER BY created_at DESC, id DESC LIMIT 50"
            )
            rows = cursor.fetchall()
            return jsonify(
                [
                    {
                        "name": row["name"] if not is_postgres else row[0],
                        "attendance": row["attendance"] if not is_postgres else row[1],
                        "wishes": row["wishes"] if not is_postgres else row[2],
                        "created_at": str(
                            row["created_at"] if not is_postgres else row[3]
                        ),
                    }
                    for row in rows
                ]
            )
        finally:
            cursor.close()
    except DatabaseConfigurationError as error:
        logging.error("RSVP database configuration error: %s", error)
        return jsonify({"error": str(error)}), 503
    except sqlite3.Error as error:
        logging.exception("SQLite RSVP read failed")
        return jsonify({"error": "Database RSVP lokal tidak dapat diakses."}), 503
    except psycopg2.Error:
        logging.exception("PostgreSQL RSVP read failed")
        return jsonify({"error": "Database RSVP tidak dapat diakses."}), 503
    finally:
        if connection is not None:
            connection.close()


@app.post("/api/rsvps")
def create_rsvp():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Kirim data RSVP dalam format JSON."}), 400

    name = re.sub(r"\s+", " ", str(payload.get("name", "")).strip())
    attendance = str(payload.get("attendance", "")).strip()
    wishes = str(payload.get("wishes", "")).strip()

    if not 2 <= len(name) <= 80:
        return jsonify({"error": "Nama harus berisi 2 sampai 80 karakter."}), 400
    if attendance not in {"hadir", "tidak_hadir"}:
        return jsonify({"error": "Pilih konfirmasi kehadiran yang tersedia."}), 400
    if not 1 <= len(wishes) <= 500:
        return jsonify({"error": "Ucapan harus berisi 1 sampai 500 karakter."}), 400

    connection = None
    try:
        connection, is_postgres = _connect()
        _initialize_database(connection, is_postgres)
        cursor = connection.cursor()
        try:
            cursor.execute(
                "INSERT INTO rsvps (name, attendance, wishes) VALUES "
                f"({_placeholder(is_postgres)}, {_placeholder(is_postgres)}, "
                f"{_placeholder(is_postgres)})",
                (name, attendance, wishes),
            )
            connection.commit()
        finally:
            cursor.close()
    except DatabaseConfigurationError as error:
        logging.error("RSVP database configuration error: %s", error)
        return jsonify({"error": str(error)}), 503
    except sqlite3.Error:
        logging.exception("SQLite RSVP insert failed")
        return jsonify({"error": "RSVP belum tersimpan. Silakan coba kembali."}), 503
    except psycopg2.Error:
        logging.exception("PostgreSQL RSVP insert failed")
        return jsonify({"error": "RSVP belum tersimpan. Silakan coba kembali."}), 503
    finally:
        if connection is not None:
            connection.close()

    return jsonify({"message": "Terima kasih, RSVP dan ucapan berhasil dikirim."}), 201


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
