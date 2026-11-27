
import json
import ssl
import urllib.request
import urllib.error

from getpass import getpass
from pathlib import Path


SERVER_URL = "https://127.0.0.1:8443"

CERTIFICATE = (
    Path(__file__).resolve().parent
    / "certificates"
    / "server.crt"
)

context = ssl.create_default_context(
    cafile=str(CERTIFICATE)
)

def send_request(
    route,
    method="GET",
    data=None,
    token=None
):

    headers = {
        "Content-Type": "application/json"
    }

    if token:
        headers["Authorization"] = (
            f"Bearer {token}"
        )

    body = None

    if data is not None:
        body = json.dumps(data).encode("utf-8")

    req = urllib.request.Request(
        SERVER_URL + route,
        data=body,
        headers=headers,
        method=method
    )

    try:

        with urllib.request.urlopen(
            req,
            context=context,
            timeout=10
        ) as response:

            print("\nHTTP:", response.status)

            result = json.loads(
                response.read().decode("utf-8")
            )

            print(json.dumps(
                result,
                indent=4,
                ensure_ascii=False
            ))

            return response.status

    except urllib.error.HTTPError as error:

        print("\nHTTP:", error.code)

        print(error.read().decode("utf-8"))

        return error.code

    except urllib.error.URLError as error:

        print("\nErro de conexao:", error.reason)

        return None

def health():

    send_request("/health")

def create_reservation():

    print("\n=== NOVA RESERVA ===")

    nome = input("Nome: ")
    evento = input("Evento: ")
    documento = input("Documento ficticio: ")

    dados = {
        "nome": nome,
        "evento": evento,
        "documento": documento
    }

    send_request(
        "/api/reservas",
        method="POST",
        data=dados
    )

def checkin():

    print("\n=== CHECK-IN ===")

    reservation_id = input("ID da reserva: ")

    token = getpass("Token administrativo: ")

    send_request(
        f"/api/reservas/{reservation_id}/checkin",
        method="POST",
        token=token
    )

def test_protection():

    print("\n=== TESTE DE PROTECAO ===")

    for tentativa in range(1, 7):

        print(f"\nTentativa {tentativa}")

        status = send_request(
            "/api/reservas/teste/checkin",
            method="POST",
            token="TOKEN_INVALIDO"
        )

        if status == 429:
            print("\nSUCESSO: IP BLOQUEADO!")
            break

        if status is None:
            break


# Menu principal
def menu():

    opcao = ""

    while opcao != "0":

        print(f"CLIENTE BORA+")
        print(f"1 - Verificar servidor")
        print("2 - Criar reserva")
        print("3 - Realizar check-in")
        print("4 - Testar protecao")
        print("0 - Sair")

        opcao = input("Escolha uma opcao: ")

        if opcao == "1":
            health()

        elif opcao == "2":
            create_reservation()

        elif opcao == "3":
            checkin()

        elif opcao == "4":
            test_protection()

        elif opcao == "0":
            print("Encerrando cliente BORA+")

        else:
            print("Opcao invalida")


if __name__ == "__main__":
    menu()
