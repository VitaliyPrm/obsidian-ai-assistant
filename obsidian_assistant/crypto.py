from __future__ import annotations

import base64
import hashlib
from pathlib import Path

from cryptography.fernet import Fernet


def derive_key(secret: str) -> bytes:
    digest = hashlib.sha256(secret.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest)


class FileCipher:
    def __init__(self, secret: str) -> None:
        self.key = derive_key(secret)
        self.fernet = Fernet(self.key)

    def encrypt(self, data: bytes) -> bytes:
        return self.fernet.encrypt(data)

    def decrypt(self, token: bytes) -> bytes:
        return self.fernet.decrypt(token)

    def encrypt_file(self, path: Path, data: bytes) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(self.encrypt(data))

    def decrypt_file(self, path: Path) -> bytes:
        token = path.read_bytes()
        return self.decrypt(token)
