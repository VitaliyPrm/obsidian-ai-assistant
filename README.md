# Obsidian AI Assistant

Модульный помощник для личной работы с Obsidian-памятью и гибкими моделями.

## Что входит

- Обход и запись заметок в Obsidian-vault
- Структура памяти: блоки → темы → записи
- Плагинная модельная архитектура для разных LLM/embeddings
- Шифрование локальной памяти
- Автоматическая синхронизация и поиск

## Быстрый старт

1. Установите зависимости:

```bash
python -m pip install -r requirements.txt
```

2. Скопируйте `.env.example` в `.env` и задайте путь к vault:

```bash
copy .env.example .env
```

3. Настройте `VAULT_PATH` на ваш Obsidian vault.

4. Запустите команду инициализации:

```bash
python -m obsidian_assistant.cli init --vault-path "C:\\Users\\123\\Path\\To\\Vault"
```

5. Синхронизируйте память и запустите поиск:

```bash
python -m obsidian_assistant.cli sync
python -m obsidian_assistant.cli search "найди заметки по теме Python"
```

## Telegram бот

1. Установите `TELEGRAM_TOKEN` в `.env` и, при необходимости, `ALLOWED_TELEGRAM_CHAT_IDS`.
2. Запустите бота:

```bash
python -m obsidian_assistant.cli telegram
# или
python -m obsidian_assistant telegram
```

3. Отправляйте текст или голосовые сообщения в Telegram.

- Текст можно формировать с метаданными:
  - `Block: Работа`
  - `Theme: Идеи`
  - `Title: План на неделю`
- Голосовые заметки автоматически расшифровываются через **локальный Whisper** (faster-whisper). OpenAI ключ не требуется для транскрибации.

## Архитектура

- `obsidian_assistant/obsidian.py` — работа с vault и markdown-файлами
- `obsidian_assistant/memory.py` — блоки, темы и индексация памяти
- `obsidian_assistant/models.py` — адаптеры для моделей и эмбеддингов
- `obsidian_assistant/crypto.py` — шифрование локальных данных
- `obsidian_assistant/storage.py` — защищённое хранение индекса
- `obsidian_assistant/cli.py` — пользовательский интерфейс

## Принципы

- Модульность: легко добавлять новые адаптеры моделей
- Автоматизация: синхронизация памяти без ручной работы
- Мультиязычность: поддержка русского, английского и других языков
- Конфиденциальность: локальное хранение и шифрование

## Тестирование

```bash
# Запуск тестов
pytest obsidian_assistant/tests/ -v

# Ручной тест транскрибации
python obsidian_assistant/tests/test_transcribe_manual.py
```

## Конфигурация для тестов

Для разработки используйте `.env.test` (локальный backend, tiny-модель Whisper, без шифрования):

```bash
copy .env.test .env
```

## Дальше

Если нужно, я могу добавить:

- поддержку конкретных локальных LLM (Llama, GPT4All, Ollama)
- интеграцию с Obsidian CLI/Hotkey
- daemon/службу автоматического сбора
- шаблоны заметок и метаданных
