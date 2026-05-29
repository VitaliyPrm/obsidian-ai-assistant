# Разработка

## Структура проекта

```
obsidian_assistant/
├── __init__.py          # Версия и метаданные
├── __main__.py          # Точка входа: python -m obsidian_assistant
├── config.py            # Конфигурация из .env
├── assistant.py         # Ядро ассистента
├── memory.py            # Векторный поиск (FAISS)
├── models.py            # Адаптеры LLM/embeddings
├── obsidian.py          # Работа с Vault
├── transcriber.py       # Транскрибация (faster-whisper)
├── telegram_bot.py      # Telegram бот
├── cli.py               # CLI интерфейс
├── crypto.py            # Шифрование
├── storage.py           # Хранилище индекса
├── utils.py             # Утилиты
├── check_config.py      # Проверка конфигурации
└── tests/               # Тесты
```

## Запуск тестов

```bash
# Все тесты
pytest obsidian_assistant/tests/ -v

# С покрытием
pytest obsidian_assistant/tests/ --cov=obsidian_assistant

# Конкретный файл
pytest obsidian_assistant/tests/test_assistant.py -v
```

## Линтеры

```bash
# Ruff (lint + format)
ruff check .
ruff format .

# MyPy
mypy obsidian_assistant/
```

## Pre-commit

```bash
pre-commit install
pre-commit run --all-files
```

## Добавление нового адаптера модели

1. Создайте класс в `models.py`, наследующий `ModelAdapter`
2. Реализуйте методы `generate()` и `embed()`
3. Добавьте в `config.py` распознавание бэкенда
4. Напишите тесты

## Релиз

1. Обновите версию в `__init__.py` и `pyproject.toml`
2. Обновите `CHANGELOG.md`
3. Создайте git tag: `git tag v0.x.x`
4. Запушьте: `git push origin v0.x.x`
5. CI автоматически опубликует на PyPI
