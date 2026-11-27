
import logging
import threading
import time

from collections import defaultdict, deque
from pathlib import Path
from flask import request, jsonify

from config import (
    ALERT_LOG,
    RATE_LIMIT_WINDOW_SECONDS,
    RATE_LIMIT_MAX_FAILURES,
    RATE_LIMIT_BLOCK_SECONDS
)


# CONFIGURACAO DOS LOGS

Path(ALERT_LOG).parent.mkdir(
    parents=True,
    exist_ok=True
)

logger = logging.getLogger("BORA_SECURITY")
logger.setLevel(logging.INFO)

if not logger.handlers:

    handler = logging.FileHandler(
        ALERT_LOG,
        encoding="utf-8"
    )

    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s"
        )
    )

    logger.addHandler(handler)


# CONTROLE DE BLOQUEIOS

_lock = threading.Lock()

_failures = defaultdict(deque)

_blocked_until = {}


# IDENTIFICACAO DO IP

def client_ip():

    return request.remote_addr or "desconhecido"


# REGISTRO DE ALERTAS

def log_alert(ip, reason):

    logger.warning(
        "IP=%s | Motivo=%s | Rota=%s | Metodo=%s",
        ip,
        reason,
        request.path,
        request.method
    )


# VERIFICACAO DE BLOQUEIO

def is_blocked(ip):

    now = time.monotonic()

    with _lock:

        until = _blocked_until.get(ip, 0)

        if until > now:

            return True

        if until:

            _blocked_until.pop(ip, None)

            _failures.pop(ip, None)

        return False


# REGISTRO DE TENTATIVAS INVALIDAS

def record_failure(ip, reason):

    now = time.monotonic()

    with _lock:

        events = _failures[ip]

        while events and (
            now - events[0] > RATE_LIMIT_WINDOW_SECONDS
        ):

            events.popleft()

        events.append(now)

        log_alert(ip, reason)

        if len(events) >= RATE_LIMIT_MAX_FAILURES:

            _blocked_until[ip] = (
                now + RATE_LIMIT_BLOCK_SECONDS
            )

            events.clear()

            logger.error(
                "IP=%s | BLOQUEADO POR %s SEGUNDOS",
                ip,
                RATE_LIMIT_BLOCK_SECONDS
            )


# RESPOSTA PARA IPS BLOQUEADOS

def protection_response():

    ip = client_ip()

    if is_blocked(ip):

        return jsonify({

            "erro": "IP temporariamente bloqueado",

            "codigo": "RATE_LIMITED"

        }), 429

    return None


# CONSULTA DE IPS BLOQUEADOS
# INTEGRACAO COM O DASHBOARD

def get_blocked_ips():

    now = time.monotonic()

    blocked = []

    with _lock:

        for ip, until in _blocked_until.items():

            if until > now:

                blocked.append({

                    "ip": ip,

                    "segundos": int(
                        until - now + 0.999
                    )

                })

    return blocked
