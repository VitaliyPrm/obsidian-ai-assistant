"""Тест загрузки .env файла."""

from pathlib import Path
from dotenv import load_dotenv
import os

# Явно указываем путь к .env
env_path = Path("obsidian_assistant/.env")
print(f"Путь к .env: {env_path}")
print(f"Файл существует: {env_path.exists()}")

load_dotenv(env_path)

token = os.getenv("TELEGRAM_TOKEN")
print(f"TELEGRAM_TOKEN: {repr(token)}")
print(f"VAULT_PATH: {repr(os.getenv('VAULT_PATH'))}")
