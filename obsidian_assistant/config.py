"""Конфигурация приложения."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

# Определяем базовую директорию пакета
BASE_DIR = Path(__file__).parent


# Ищем .env файл: сначала в CWD, затем в родительских директориях, потом в пакете
def find_env_file() -> Path | None:
    """Находит .env файл в CWD, родительских директориях или в директории пакета."""
    # Сначала проверяем текущую рабочую директорию
    env_in_cwd = Path.cwd() / ".env"
    if env_in_cwd.exists():
        return env_in_cwd

    # Проверяем в родительской директории пакета
    env_in_parent = BASE_DIR.parent / ".env"
    if env_in_parent.exists():
        return env_in_parent

    # Проверяем в директории пакета (последний приоритет)
    env_in_package = BASE_DIR / ".env"
    if env_in_package.exists():
        return env_in_package

    return None


# Загружаем переменные окружения из найденного .env файла
env_file = find_env_file()
if env_file:
    load_dotenv(str(env_file))
    print(f"[config] Загружен .env файл: {env_file}")
else:
    print("[config] .env файл не найден, используем системные переменные окружения")


class AppConfig:
    """Конфигурация приложения Obsidian AI Assistant."""

    def __init__(
        self,
        vault_path: Path,
        whisper_model: str = "small",
        transcriber_backend: str = "whisper_local",
        telegram_token: Optional[str] = None,
        allowed_chat_ids: Optional[list[int]] = None,
        openai_api_key: str = "",
        assistant_notes_root: Optional[Path] = None,
        model_backend: str = "openai",
        model_name: str = "gpt-4o-mini",
        embeddings_model: str = "all-MiniLM-L6-v2",
        text_model_adapter_path: str = "",
        embedding_adapter_path: str = "",
        local_model_cmd: str = "",
        encrypt_key: str = "",
        auto_sync: bool = True,
        language: str = "multilingual",
        index_storage_path: Optional[Path] = None,
    ):
        self.vault_path = vault_path
        self.whisper_model = whisper_model
        self.transcriber_backend = transcriber_backend
        self.telegram_token = telegram_token or ""
        self.allowed_chat_ids = allowed_chat_ids or []
        self.openai_api_key = openai_api_key
        self.assistant_notes_root = assistant_notes_root
        self.model_backend = model_backend
        self.model_name = model_name
        self.embeddings_model = embeddings_model
        self.text_model_adapter_path = text_model_adapter_path
        self.embedding_adapter_path = embedding_adapter_path
        self.local_model_cmd = local_model_cmd
        self.encrypt_key = encrypt_key
        self.auto_sync = auto_sync
        self.language = language
        self.index_storage_path = index_storage_path

    @classmethod
    def from_env(cls) -> "AppConfig":
        """
        Создаёт конфигурацию из переменных окружения.

        Returns:
            Экземпляр AppConfig
        """
        vault_path = Path(os.getenv("VAULT_PATH", ""))
        whisper_model = os.getenv("WHISPER_MODEL", "small")
        transcriber_backend = os.getenv("TRANSCRIBER_BACKEND", "whisper_local")
        telegram_token = os.getenv("TELEGRAM_TOKEN", "")

        # Парсим разрешённые Chat IDs
        allowed_chat_ids_str = os.getenv("ALLOWED_TELEGRAM_CHAT_IDS", "")
        allowed_chat_ids = []
        if allowed_chat_ids_str:
            allowed_chat_ids = [
                int(chat_id.strip())
                for chat_id in allowed_chat_ids_str.split(",")
                if chat_id.strip().isdigit()
            ]

        assistant_notes_root_str = os.getenv("ASSISTANT_NOTES_ROOT", "")
        assistant_notes_root = (
            Path(assistant_notes_root_str) if assistant_notes_root_str else None
        )

        index_storage_path_str = os.getenv("INDEX_STORAGE_PATH", "")
        index_storage_path = (
            Path(index_storage_path_str) if index_storage_path_str else None
        )

        return cls(
            vault_path=vault_path,
            whisper_model=whisper_model,
            transcriber_backend=transcriber_backend,
            telegram_token=telegram_token,
            allowed_chat_ids=allowed_chat_ids,
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            assistant_notes_root=assistant_notes_root,
            model_backend=os.getenv("MODEL_BACKEND", "openai"),
            model_name=os.getenv("MODEL_NAME", "gpt-4o-mini"),
            embeddings_model=os.getenv("EMBEDDINGS_MODEL", "all-MiniLM-L6-v2"),
            text_model_adapter_path=os.getenv("TEXT_MODEL_ADAPTER_PATH", ""),
            embedding_adapter_path=os.getenv("EMBEDDING_ADAPTER_PATH", ""),
            local_model_cmd=os.getenv("LOCAL_MODEL_CMD", ""),
            encrypt_key=os.getenv("ENCRYPT_KEY", ""),
            auto_sync=os.getenv("AUTO_SYNC", "true").lower() in ("true", "1", "yes"),
            language=os.getenv("LANGUAGE", "multilingual"),
            index_storage_path=index_storage_path,
        )
