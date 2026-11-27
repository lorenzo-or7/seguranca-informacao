import secrets
from cryptography.fernet import Fernet

print("Gerador de chaves - BORA+\n")

fernet_key =  Fernet.generate_key().decode()
hmac_secret = secrets.token_hex(32)
admin_token = secrets.token_urlsafe(48)

print("\nFERNET_KEY =", fernet_key)
print("\nHMAC_SECRET =", hmac_secret)
print("\nADMIN_TOKEN =", admin_token)

print("\nMantenha as chaves em um local seguro!")
