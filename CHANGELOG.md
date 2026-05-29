# Changelog

Все значимые изменения проекта документируются в этом файле.

Формат основан на [Keep a Changelog](https://keepachangelog.com/ru/1.0.0/).

## [0.2.0] — 2025-01-XX

### Добавлено
- **Docker-контейнеризация**: Dockerfile и docker-compose.yml для удобного деплоя
- **История диалогов**: DialogAgent с сохранением контекста по `chat_id`, `MAX_HISTORY=10`
- **Команда `/clear`**: очистка истории диалога в Telegram
- **Расширенный поиск**: фильтры `--block` и `--theme` в `/search` и CLI
- **Пакетная транскрибация**: CLI-команда `transcribe-batch` для обработки аудио
- **CI/CD**: GitHub Actions workflows (test, lint, release)
- **Pre-commit hooks**: ruff, mypy, pytest
- **Git-репозиторий**: инициализирован, tag `v0.2.0`

### Изменено
- **Telegram бот**: полная интеграция с `Assistant`, логирование в `bot_log.txt`
- **pyproject.toml**: обновлён для публикации на PyPI
- **README.md**: актуализирована документация

### Исправлено
- **Все тесты проходят**: 140/140 ✅
- **mypy**: 42 → 0 ошибок
- **ruff**: 26 → 0 ошибок
- **Импорты**: `obsidian_ai_assistant` → `obsidian_assistant`
- **Конфигурация**: расширены поля `.env.example` и `.env.demo`

## [0.1.0] — 2024-XX-XX

### Добавлено
- Базовая архитектура проекта
- Модуль транскрибации (faster-whisper)
- Конфигурация через `.env`
- Telegram бот с базовыми командами
- CLI интерфейс
- Векторный поиск по заметкам
- Шифрование индекса
- Интеграция с Obsidian vault
