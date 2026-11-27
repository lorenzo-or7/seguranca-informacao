
from database import get_connection

print("=== TESTE DE ADULTERACAO BORA+ ===")

reserva_id = input("ID da reserva: ").strip()

conn = get_connection()

resultado = conn.execute("""
    UPDATE reservas
    SET evento = ?
    WHERE id = ? AND status = 'confirmada'
""", ("Evento Adulterado", reserva_id))

conn.commit()

if resultado.rowcount > 0:
    print("Reserva adulterada com sucesso!")
    print("A assinatura HMAC nao foi atualizada.")
else:
    print("Reserva confirmada nao encontrada.")

conn.close()
