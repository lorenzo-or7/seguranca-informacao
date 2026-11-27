
from flask import Flask
from protection import (
    record_failure,
    is_blocked,
    protection_response
)

app = Flask(__name__)

ip_teste = "192.168.1.100"

print("=== TESTE DE PROTECAO BORA+ ===")

with app.test_request_context(
    "/api/teste",
    method="POST",
    environ_base={"REMOTE_ADDR": ip_teste}
):

    for tentativa in range(1, 6):

        record_failure(
            ip_teste,
            "Tentativa invalida simulada"
        )

        print(
            f"Tentativa {tentativa}: "
            f"Bloqueado = {is_blocked(ip_teste)}"
        )

    resposta = protection_response()

    if resposta is not None:
        print("\nCodigo HTTP:", resposta[1])

    if is_blocked(ip_teste):
        print("\nSUCESSO: IP BLOQUEADO!")
    else:
        print("\nERRO: IP NAO BLOQUEADO!")
