
import hmac
import secrets

from collections import deque
from functools import wraps
from pathlib import Path

from flask import (
    Blueprint,
    render_template,
    request,
    session,
    redirect,
    url_for,
    jsonify
)

from config import ADMIN_TOKEN, ALERT_LOG

from database import list_reservations

from security import verify_reservation

from protection import (
    client_ip,
    record_failure,
    get_blocked_ips
)


web = Blueprint("web", __name__)


# =====================================
# PROTECAO CSRF
# =====================================

def get_csrf_token():

    if "csrf_token" not in session:

        session["csrf_token"] = secrets.token_urlsafe(32)

    return session["csrf_token"]


@web.app_context_processor
def inject_csrf_token():

    return {
        "csrf_token": get_csrf_token()
    }


def valid_csrf(received):

    expected = session.get("csrf_token", "")

    if not received or not expected:

        return False

    return hmac.compare_digest(
        received.encode("utf-8"),
        expected.encode("utf-8")
    )


# =====================================
# AUTENTICACAO POR SESSAO
# =====================================

def session_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("admin"):

            if request.path.startswith("/api/"):

                return jsonify({
                    "erro": "Acesso nao autorizado"
                }), 401

            return redirect(url_for("web.login"))

        return function(*args, **kwargs)

    return wrapper


# =====================================
# PAGINA DE RESERVAS
# =====================================

@web.route("/reservas")
def reservas_page():

    return render_template("reservas.html")


# =====================================
# LOGIN
# =====================================

@web.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "GET":

        if session.get("admin"):

            return redirect(url_for("web.admin_page"))

        return render_template("login.html")

    if not valid_csrf(request.form.get("csrf_token", "")):

        return render_template(
            "login.html",
            erro="Sessao invalida. Atualize a pagina."
        ), 403

    token = request.form.get("token", "").strip()

    valid_token = hmac.compare_digest(

        token.encode("utf-8"),

        ADMIN_TOKEN.encode("utf-8")

    )

    if not valid_token:

        record_failure(
            client_ip(),
            "Tentativa de login administrativo invalida"
        )

        return render_template(
            "login.html",
            erro="Token administrativo invalido."
        ), 401

    session.clear()

    session["admin"] = True

    session["csrf_token"] = secrets.token_urlsafe(32)

    session.permanent = True

    return redirect(url_for("web.admin_page"))


# =====================================
# LOGOUT
# =====================================

@web.route("/logout", methods=["POST"])
@session_required
def logout():

    if not valid_csrf(request.form.get("csrf_token", "")):

        return jsonify({
            "erro": "Requisicao invalida"
        }), 403

    session.clear()

    return redirect(url_for("web.login"))


# =====================================
# PAINEL ADMINISTRATIVO
# =====================================

@web.route("/admin")
@session_required
def admin_page():

    return render_template("admin.html")


# =====================================
# PAINEL DE SEGURANCA
# =====================================

@web.route("/seguranca")
@session_required
def security_page():

    return render_template("seguranca.html")


# =====================================
# VERIFICACAO DE INTEGRIDADE
# =====================================

def check_integrity(reserva):

    try:

        return verify_reservation(
            reserva,
            reserva["assinatura_hmac"]
        )

    except (TypeError, ValueError, KeyError):

        return False


# =====================================
# API ADMINISTRATIVA DE RESERVAS
# =====================================

@web.route("/api/admin/reservas")
@session_required
def admin_reservations():

    reservations = list_reservations()

    result = []

    for reserva in reservations:

        result.append({

            "id": reserva["id"],

            "nome": reserva["nome"],

            "evento": reserva["evento"],

            "status": reserva["status"],

            "integridade": check_integrity(reserva)

        })

    return jsonify({
        "reservas": result
    })


# =====================================
# LEITURA DOS ALERTAS
# =====================================

def read_security_logs():

    path = Path(ALERT_LOG)

    recent_logs = deque(maxlen=100)

    total_alerts = 0

    if path.is_file():

        with path.open(
            "r",
            encoding="utf-8",
            errors="replace"
        ) as file:

            for line in file:

                line = line.strip()

                if not line:

                    continue

                recent_logs.append(line)

                if (
                    "| WARNING |" in line
                    or "| ERROR |" in line
                ):

                    total_alerts += 1

    return total_alerts, list(reversed(recent_logs))


# =====================================
# API DE MONITORAMENTO
# =====================================

@web.route("/api/admin/seguranca")
@session_required
def security_data():

    reservations = list_reservations()

    valid = 0

    invalid = 0

    for reserva in reservations:

        if check_integrity(reserva):

            valid += 1

        else:

            invalid += 1

    total_alerts, logs = read_security_logs()

    return jsonify({

        "conexao_segura": request.is_secure,

        "total_alertas": total_alerts,

        "ips_bloqueados": get_blocked_ips(),

        "reservas_validas": valid,

        "reservas_invalidas": invalid,

        "logs": logs

    })
