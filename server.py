
import uuid
import hmac
import secrets

from datetime import timedelta
from datetime import datetime, timezone
from pathlib import Path
from functools import wraps

from flask import session
from flask import Flask, request, jsonify, render_template
from cryptography.fernet import InvalidToken
from web_routes import web, valid_csrf

from config import (
    HOST,
    PORT,
    TLS_CERT,
    TLS_KEY,
    ADMIN_TOKEN
)

from database import (
    init_db,
    create_reservation,
    get_reservation,
    update_reservation_status
)

from encryption import (
    encrypt_document,
    decrypt_document
)

from security import (
    sign_reservation,
    verify_reservation
)

from protection import (
    client_ip,
    record_failure,
    protection_response
)

# Inicializador
app = Flask(__name__)


app.config.update(

    SECRET_KEY=secrets.token_hex(32),

    SESSION_COOKIE_SECURE=True,

    SESSION_COOKIE_HTTPONLY=True,

    SESSION_COOKIE_SAMESITE="Strict",

    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),

    SESSION_REFRESH_EACH_REQUEST=False

)

app.register_blueprint(web)


app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

@app.before_request
def check_protection():
    return protection_response()

@app.after_request
def security_headers(response):

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Cache-Control"] = "no-store"

    return response


def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        # Autenticacao pelo navegador

        if session.get("admin"):

            if request.method not in ("GET", "HEAD", "OPTIONS"):

                csrf = request.headers.get(
                    "X-CSRF-Token",
                    ""
                )

                if not valid_csrf(csrf):

                    return jsonify({

                        "erro": "Validacao CSRF invalida"

                    }), 403

            return function(*args, **kwargs)

        # Autenticacao pelo cliente Python

        authorization = request.headers.get(
            "Authorization",
            ""
        )

        expected = f"Bearer {ADMIN_TOKEN}"

        valid_token = hmac.compare_digest(

            authorization.encode("utf-8"),

            expected.encode("utf-8")

        )

        if not valid_token:

            record_failure(

                client_ip(),

                "Token administrativo invalido"

            )

            return jsonify({

                "erro": "Acesso nao autorizado"

            }), 401

        return function(*args, **kwargs)

    return wrapper



# Pagina inicial
@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


# Disponibilidade do servidor
@app.route("/health", methods=["GET"])
def health():

    return jsonify({
        "status": "online",
        "sistema": "BORA+",
        "conexao_segura": request.is_secure
    }), 200


# Cadastro de uma reserva
@app.route("/api/reservas", methods=["POST"])
def reservar():

    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):

        record_failure(
            client_ip(),
            "JSON invalido"
        )

        return jsonify({
            "erro": "Dados invalidos"
        }), 400

    nome = dados.get("nome")
    evento = dados.get("evento")
    documento = dados.get("documento")

    campos = [nome, evento, documento]

    if not all(
        isinstance(campo, str) and campo.strip()
        for campo in campos
    ):

        record_failure(
            client_ip(),
            "Campos obrigatorios invalidos"
        )

        return jsonify({
            "erro": "Preencha nome, evento e documento"
        }), 400

    if (
        len(nome) > 100
        or len(evento) > 150
        or len(documento) > 100
    ):

        record_failure(
            client_ip(),
            "Campos excederam o limite"
        )

        return jsonify({
            "erro": "Dados muito extensos"
        }), 400

    # Criptografar documento
    documento_cifrado = encrypt_document(documento)

    # Criar reserva
    reserva = {
        "id": str(uuid.uuid4()),
        "nome": nome.strip(),
        "evento": evento.strip(),
        "documento_cifrado": documento_cifrado,
        "status": "confirmada",
        "criada_em": datetime.now(
            timezone.utc
        ).isoformat()
    }

    # Criar assinatura HMAC
    assinatura = sign_reservation(reserva)

    # Salvar no banco
    create_reservation(reserva, assinatura)

    return jsonify({
        "mensagem": "Reserva criada com sucesso",
        "id": reserva["id"],
        "nome": reserva["nome"],
        "evento": reserva["evento"],
        "status": reserva["status"]
    }), 201


# Realizar check-in
@app.route(
    "/api/reservas/<reservation_id>/checkin",
    methods=["POST"]
)
@admin_required
def checkin(reservation_id):

    reserva = get_reservation(reservation_id)

    if reserva is None:

        record_failure(
            client_ip(),
            "Reserva inexistente"
        )

        return jsonify({
            "erro": "Reserva nao encontrada"
        }), 404

    assinatura = reserva.pop("assinatura_hmac")

    # Verificar integridade da reserva
    if not verify_reservation(reserva, assinatura):

        record_failure(
            client_ip(),
            "Adulteracao HMAC detectada"
        )

        return jsonify({
            "erro": "Integridade comprometida",
            "codigo": "HMAC_INVALID"
        }), 409

    # Impedir reutilizar a reserva
    if reserva["status"] != "confirmada":

        return jsonify({
            "erro": "Reserva ja utilizada"
        }), 409

    # Verificar documento criptografado
    try:

        decrypt_document(
            reserva["documento_cifrado"]
        )

    except InvalidToken:

        record_failure(
            client_ip(),
            "Documento criptografado invalido"
        )

        return jsonify({
            "erro": "Falha na criptografia"
        }), 409

    # Atualizar status
    reserva["status"] = "utilizada"

    # Gerar nova assinatura
    nova_assinatura = sign_reservation(reserva)

    update_reservation_status(
        reservation_id,
        "utilizada",
        nova_assinatura
    )

    return jsonify({
        "mensagem": "Check-in realizado com sucesso",
        "id": reservation_id,
        "status": "utilizada"
    }), 200


# Requisicoes muito grandes
@app.errorhandler(413)
def payload_too_large(error):

    record_failure(
        client_ip(),
        "Requisicao muito grande"
    )

    return jsonify({
        "erro": "Limite de tamanho excedido"
    }), 413


# Erros internos
@app.errorhandler(500)
def internal_error(error):

    return jsonify({
        "erro": "Erro interno do servidor"
    }), 500


# Executar servidor
if __name__ == "__main__":

    init_db()

    if not Path(TLS_CERT).is_file():
        raise RuntimeError(
            "Certificado TLS nao encontrado"
        )

    if not Path(TLS_KEY).is_file():
        raise RuntimeError(
            "Chave privada TLS nao encontrada"
        )

    print("\nSERVIDOR BORA+\n")
    print(f"Host: {HOST}")
    print(f"Porta: {PORT}")
    print("Protocolo: HTTPS\n")


    app.run(
        host=HOST,
        port=PORT,
        ssl_context=(TLS_CERT, TLS_KEY),
        debug=False
    )
