
import ipaddress

from pathlib import Path
from datetime import datetime, timedelta, timezone

from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

Path("certificates").mkdir(exist_ok=True)

ip_servidor = input("Digite o IPv4 do servidor: ")

private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)

subject = issuer = x509.Name([
    x509.NameAttribute(
        NameOID.COUNTRY_NAME, "BR"
    ),
    x509.NameAttribute(
        NameOID.ORGANIZATION_NAME, "BORA+"
    ),
    x509.NameAttribute(
        NameOID.COMMON_NAME, "BORA+ Server"
    )
])

agora = datetime.now(timezone.utc)

certificate = (
    x509.CertificateBuilder()
    .subject_name(subject)
    .issuer_name(issuer)
    .public_key(private_key.public_key())
    .serial_number(x509.random_serial_number())
    .not_valid_before(agora)
    .not_valid_after(agora + timedelta(days=365))
    .add_extension(
        x509.SubjectAlternativeName([
            x509.DNSName("localhost"),
            x509.IPAddress(
                ipaddress.ip_address("127.0.0.1")
            ),
            x509.IPAddress(
                ipaddress.IPv4Address(ip_servidor)
            )
        ]),
        critical=False
    )
    .sign(private_key, hashes.SHA256())
)

with open("certificates/server.key", "wb") as file:
    file.write(
        private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
    )

with open("certificates/server.crt", "wb") as file:
    file.write(
        certificate.public_bytes(
            serialization.Encoding.PEM
        )
    )


print("CERTIFICADO BORA+ GERADO!")
print(f"Certificado: certificates/server.crt")
print(f"Chave privada: certificates/server.key")
print(f"Validade: 365 dias")
print(f"Algoritmo: RSA 2048 bits")
print(f"Assinatura: SHA256")