from security import sign_reservation, verify_reservation

print("====================================")
print(" TESTE DE SEGURANCA - BORA+")
print(" HMAC SHA256")
print("====================================")

# 1. Criar uma reserva fictícia
reserva = {
    "id": "12345",
    "nome": "Joao Teste",
    "evento": "Festa BORA",
    "documento_cifrado": "DOCUMENTO_FICTICIO_CIFRADO",
    "status": "confirmada",
    "criada_em": "2026-11-24T10:00:00+00:00"
}

# 2. Gerar assinatura HMAC
assinatura = sign_reservation(reserva)

print("\n[1] Assinatura gerada:")
print(assinatura)

# 3. Verificar reserva original
print("\n[2] Verificando reserva original...")

resultado = verify_reservation(
    reserva,
    assinatura
)

print("Resultado:", resultado)

# 4. Alterar os dados da reserva
print("\n[3] Simulando adulteracao...")

reserva["status"] = "utilizada"

# 5. Verificar novamente
resultado = verify_reservation(
    reserva,
    assinatura
)

print("Resultado:", resultado)

# 6. Resultado final
print("\n====================================")

if resultado is False:
    print("SUCESSO: ADULTERACAO DETECTADA!")
else:
    print("ERRO: ADULTERACAO NAO DETECTADA!")

print("====================================")
