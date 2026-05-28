from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .crypto import FileCipher


class EncryptedMemoryStore:
    def __init__(self, storage_path: Path, cipher: FileCipher) -> None:
        self.storage_path = storage_path
        self.cipher = cipher
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)

    def save(self, data: dict[str, Any]) -> None:
        payload = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.cipher.encrypt_file(self.storage_path, payload)

    def load(self) -> dict[str, Any]:
        if not self.storage_path.exists():
            return {}
        payload = self.cipher.decrypt_file(self.storage_path)
        return json.loads(payload.decode("utf-8"))
