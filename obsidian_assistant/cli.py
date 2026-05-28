"""CLI интерфейс для Obsidian AI Assistant."""

from __future__ import annotations

import logging
from pathlib import Path

import typer
from dotenv import load_dotenv

from obsidian_assistant.config import AppConfig
from obsidian_assistant.telegram_bot import create_bot

# Загружаем .env файл из директории проекта
BASE_DIR = Path(__file__).parent
env_path = BASE_DIR / ".env"
if env_path.exists():
    load_dotenv(str(env_path))
else:
    load_dotenv()

app = typer.Typer()

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def _load_config() -> AppConfig:
    """Загружает конфигурацию с проверкой."""
    config = AppConfig.from_env()
    if not config.vault_path or not str(config.vault_path):
        logger.error("VAULT_PATH не задан. Создайте .env или используйте команду init.")
        raise typer.Exit(1)
    return config


@app.command()
def init(
    vault_path: str = typer.Option(..., help="Путь к Obsidian vault"),
    encrypt_key: str = typer.Option("", help="Ключ шифрования (опционально)"),
) -> None:
    """Инициализирует ассистента для указанного vault."""
    from obsidian_assistant.assistant import Assistant

    config = AppConfig(
        vault_path=Path(vault_path),
        encrypt_key=encrypt_key,
    )
    assistant = Assistant(config)
    logger.info(f"Инициализация завершена. Vault: {assistant.vault.vault_path}")
    print(f"✅ Ассистент инициализирован для vault: {assistant.vault.vault_path}")


@app.command()
def sync() -> None:
    """Синхронизирует память (перестраивает индекс)."""
    from obsidian_assistant.assistant import Assistant

    config = _load_config()
    assistant = Assistant(config)
    assistant.sync(force=True)
    logger.info("Синхронизация завершена.")
    print("✅ Память синхронизирована.")


@app.command()
def search(
    query: str,
    block: str | None = typer.Option(None, help="Фильтр по блоку"),
    theme: str | None = typer.Option(None, help="Фильтр по теме"),
) -> None:
    """Ищет по памяти с опциональными фильтрами."""
    from obsidian_assistant.assistant import Assistant
    from obsidian_assistant.memory import SearchFilters

    config = _load_config()
    assistant = Assistant(config)
    filters = SearchFilters(block=block, theme=theme)
    results = assistant.search(query, filters=filters)
    if not results:
        print("Ничего не найдено.")
        return
    filter_info = ""
    if block:
        filter_info += f" [блок: {block}]"
    if theme:
        filter_info += f" [тема: {theme}]"
    print(f"\n🔍 Найдено {len(results)} результатов{filter_info}:\n")
    for entry in results:
        print(f"  [{entry.block}/{entry.theme}] {entry.title}")
        print(f"  {entry.content[:200]}...\n")


@app.command()
def chat(prompt: str) -> None:
    """Отправляет запрос ассистенту с контекстом из памяти."""
    from obsidian_assistant.assistant import Assistant

    config = _load_config()
    assistant = Assistant(config)
    response = assistant.chat(prompt)
    print(f"\n🤖 {response}\n")


@app.command()
def telegram() -> None:
    """Запускает Telegram бота с поддержкой транскрибации."""
    logger.info("Загрузка конфигурации...")
    config = AppConfig.from_env()

    # Проверяем VAULT_PATH
    if not config.vault_path or not str(config.vault_path):
        logger.error("VAULT_PATH не задан в .env файле")
        raise typer.Exit(1)

    logger.info("Конфигурация загружена:")
    logger.info(f"  Vault path: {config.vault_path}")
    logger.info(f"  Whisper model: {config.whisper_model}")
    logger.info(f"  Transcriber backend: {config.transcriber_backend}")

    logger.info("Создание бота...")
    bot = create_bot(config)

    logger.info("Запуск бота...")
    bot.run()


@app.command()
def transcribe(audio_path: str) -> None:
    """
    Транскрибирует аудиофайл и выводит текст.

    Args:
        audio_path: Путь к аудиофайлу
    """
    from pathlib import Path

    from obsidian_assistant.transcriber import transcribe_audio

    logger.info(f"Транскрибация аудио: {audio_path}")

    try:
        text = transcribe_audio(Path(audio_path))
        print(f"\nРаспознанный текст:\n\n{text}")
    except Exception as e:
        logger.error(f"Ошибка транскрибации: {e}")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
