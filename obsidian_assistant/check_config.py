"""Проверка конфигурации и загрузки .env файла."""

from __future__ import annotations

import sys
import io

from obsidian_assistant.config import AppConfig, find_env_file

# Устанавливаем UTF-8 для вывода
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def main():
    print("=" * 60)
    print("ЧЕКАП КОНФИГУРАЦИИ")
    print("=" * 60)

    # Проверяем .env файл
    print("\n1. Поиск .env файла:")
    env_file = find_env_file()
    if env_file:
        print(f"   [OK] .env найден: {env_file}")
        print(f"   [OK] Существует: {env_file.exists()}")
    else:
        print("   [FAIL] .env файл не найден!")

    # Загружаем конфигурацию
    print("\n2. Загрузка конфигурации:")
    try:
        config = AppConfig.from_env()
        print("   [OK] Конфигурация загружена")
        print(f"   - VAULT_PATH: {config.vault_path}")
        print(f"   - WHISPER_MODEL: {config.whisper_model}")
        print(f"   - TRANSCRIBER_BACKEND: {config.transcriber_backend}")
        token_status = "[OK] Present" if config.telegram_token else "[FAIL] MISSING"
        print(f"   - TELEGRAM_TOKEN: {token_status}")
        print(
            f"   - Token длина: {len(config.telegram_token) if config.telegram_token else 0} символов"
        )
        print(f"   - ALLOWED_CHAT_IDS: {config.allowed_chat_ids}")
    except Exception as e:
        print(f"   [FAIL] Ошибка загрузки конфигурации: {e}")
        import traceback

        traceback.print_exc()

    # Проверяем импорт модулей
    print("\n3. Проверка импортов:")
    try:
        import importlib.util

        if importlib.util.find_spec("obsidian_assistant.transcriber"):
            print("   [OK] transcribe_audio импортирован")
        else:
            print("   [FAIL] transcriber модуль не найден")
    except Exception as e:
        print(f"   [FAIL] Ошибка проверки transcribe_audio: {e}")

    try:
        import importlib.util

        if importlib.util.find_spec("obsidian_assistant.telegram_bot"):
            print("   [OK] TelegramBot импортирован")
        else:
            print("   [FAIL] telegram_bot модуль не найден")
    except Exception as e:
        print(f"   [FAIL] Ошибка проверки TelegramBot: {e}")

    print("\n" + "=" * 60)
    print("ЧЕКАП ЗАВЕРШЁН")
    print("=" * 60)


if __name__ == "__main__":
    main()
