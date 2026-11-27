from cryptography.fernet import Fernet
from config import FERNET_KEY

fernet = Fernet(FERNET_KEY)


def encrypt_document(document):
    encrypted = fernet.encrypt(
        document.encode("utf-8")
    )

    return encrypted.decode("ascii")


def decrypt_document(encrypted_document):
    decrypted = fernet.decrypt(
        encrypted_document.encode("ascii")
    )

    return decrypted.decode("utf-8")
