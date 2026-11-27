import os
from dotenv import load_dotenv

load_dotenv()

def required(name):
    value = os.getenv(name, "").strip()

    if not value or value.startswith("Coloque _ (UnderLine)"):
        raise RuntimeError(
            f"Configure {name} no arquivo .env"
        )
    return value

FERNET_KEY = required("FERNET_KEY").encode("ascii")
HMAC_SECRET = required("HMAC_SECRET").encode("utf-8")
ADMIN_TOKEN = required("ADMIN_TOKEN")

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8443"))

TLS_CERT = os.getenv(
    "TLS_CERT", "certificates/server.crt"
)

TLS_KEY = os.getenv(
    "TLS_KEY", "certificates/server.key"
)

DATABASE_PATH = os.getenv(
    "DATABASE_PATH", "data/bora+.db"
)
ALERT_LOG = os.getenv(
    "ALERRT_LOG", "logs/alerts.log"
)

RATE_LIMIT_WINDOW_SECONDS = 60
RATE_LIMIT_MAX_FAILURES = 5
RATE_LIMIT_BLOCK_SECONDS = 300