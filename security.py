
import hashlib
import hmac
import json

from config import HMAC_SECRET


def canonical_payload(reservation):

    protected_data = {
        "id": reservation["id"],
        "nome": reservation["nome"],
        "evento": reservation["evento"],
        "documento_cifrado": reservation["documento_cifrado"],
        "status": reservation["status"],
        "criada_em": reservation["criada_em"]
    }

    payload = json.dumps(
        protected_data,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":")
    )

    return payload.encode("utf-8")


def sign_reservation(reservation):

    payload = canonical_payload(reservation)

    signature = hmac.new(
        HMAC_SECRET,
        payload,
        hashlib.sha256
    ).hexdigest()

    return signature


def verify_reservation(reservation, stored_signature):

    expected_signature = sign_reservation(
        reservation
    )

    return hmac.compare_digest(
        expected_signature,
        stored_signature
    )
