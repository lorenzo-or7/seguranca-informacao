
from database import get_connection

conn = get_connection()

reservas = conn.execute(
    "SELECT * FROM reservas"
).fetchall()

for reserva in reservas:

    print("\n=== RESERVA BORA+ ===")

    print("ID:", reserva["id"])
    print("Nome:", reserva["nome"])
    print("Evento:", reserva["evento"])
    print("Documento cifrado:", reserva["documento_cifrado"])
    print("Status:", reserva["status"])
    print("HMAC:", reserva["assinatura_hmac"])

conn.close()
