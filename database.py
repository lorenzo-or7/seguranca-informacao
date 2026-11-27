
import sqlite3
import os

from config import DATABASE_PATH


def get_connection():

    os.makedirs(
        os.path.dirname(DATABASE_PATH),
        exist_ok=True
    )

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    return connection


def init_db():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS reservas (

                id TEXT PRIMARY KEY,

                nome TEXT NOT NULL,

                evento TEXT NOT NULL,

                documento_cifrado TEXT NOT NULL,

                status TEXT NOT NULL
                CHECK(status IN ('confirmada', 'utilizada')),

                criada_em TEXT NOT NULL,

                assinatura_hmac TEXT NOT NULL

            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_reservas_evento
            ON reservas(evento)
        """)

    print("[BORA+] Banco de dados inicializado!")


def create_reservation(reservation, signature):

    with get_connection() as conn:

        conn.execute("""
            INSERT INTO reservas (
                id,
                nome,
                evento,
                documento_cifrado,
                status,
                criada_em,
                assinatura_hmac
            )

            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            reservation["id"],
            reservation["nome"],
            reservation["evento"],
            reservation["documento_cifrado"],
            reservation["status"],
            reservation["criada_em"],
            signature
        ))

    print("[BORA+] Reserva cadastrada!")


def get_reservation(reservation_id):

    with get_connection() as conn:

        result = conn.execute("""
            SELECT *
            FROM reservas
            WHERE id = ?
        """, (reservation_id,)).fetchone()

        if result:
            return dict(result)

        return None


def update_reservation_status(
    reservation_id,
    status,
    signature
):

    with get_connection() as conn:

        conn.execute("""
            UPDATE reservas

            SET
                status = ?,
                assinatura_hmac = ?

            WHERE id = ?
        """, (
            status,
            signature,
            reservation_id
        ))

def list_reservations():
    with get_connection() as conn:
        results = conn.execute("""
            SELECT *
            FROM reservas
            ORDER BY criada_em DESC
        """).fetchall()

        return [dict(row) for row in results]

    print("[BORA+] Status da reserva atualizado!")
