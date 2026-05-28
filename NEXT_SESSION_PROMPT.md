# 🚀 Промпт для следующей сессии: Obsidian AI Assistant

> Скопируйте содержимое этого файла в начало нового чата с AI-ассистентом.
> Это обеспечит полный контекст проекта и согласованность работы.

---

## 📋 Роль и задача

Ты — AI-разработчик, продолжающий работу над проектом **Obsidian AI Assistant**.
Перед началом работы:
1. Прочитай файл `PROJECT_SUMMARY.md` для актуального состояния.
2. Проверь структуру проекта командой `ls`.
3. Запусти тесты: `pytest obsidian_assistant/tests/ -v`.
4. Сообщи результат проверки.

---

## 🏗️ Архитектура проекта (кратко)

```
obsidian_assistant/           ← Python-пакет
├── config.py                 # Конфигурация из .env
├── transcriber.py            # Локальная транскрибация (faster-whisper)
├── telegram_bot.py           # Telegram бот (требует интеграции с Assistant)
├── cli.py                    # CLI: init, sync, search, chat, telegram, transcribe
├── assistant.py              # Ядро: memory + models + vault
├── memory.py                 # Векторный поиск (cosine similarity)
├── models.py                 # Адаптеры OpenAI / Local
├── obsidian.py               # Работа с Vault
├── crypto.py, storage.py     # Шифрование и хранение индекса
└── tests/test_transcriber.py # 7/7 тестов ✅
```

**Ключевой пакет:** `obsidian_assistant` (НЕ `obsidian_ai_assistant` — старое имя).
**Установка:** `pip install -e .`

---

## ✅ Что уже реализовано и работает

- **Транскрибация:** faster-whisper, локально, оффлайн.
- **CLI:** 6 команд (`init`, `sync`, `search`, `chat`, `telegram`, `transcribe`).
- **Telegram бот:** полностью переписан с интеграцией `Assistant`:
  - Текст/голос → автосохранение в Vault
  - `/search`, `/chat`, `/status`, `/new`, `/help`
  - Ленивая инициализация Assistant
- **Конфигурация:** `.env` с поддержкой старых и новых полей.
- **Память:** синхронизация Vault → векторный индекс → поиск.
- **Тесты:** 8/8 проходят.

---

## 🔴 Открытые задачи (по приоритету)

### Приоритет 1: Доработка Telegram-бота
- Передавать `language=config.language` в `transcribe_audio()` (сейчас игнорируется).
- Добавить `FileHandler` для логирования бота в `bot_log.txt`.
- Обработка ошибок: если `VAULT_PATH` не задан — сообщить в Telegram.
- Добавить тесты для бота (mock telegram updates).

### Приоритет 2: Новые фичи
- Поддержка GPU для Whisper (опционально через `.env`).
- Пакетная обработка аудио через CLI.
- Daemon-режим авто-синхронизации по таймеру.

### Приоритет 3: DevEx
- Добавить pre-commit / lint (ruff/black).
- Обновить `README.md` если добавлялись новые команды.

---

## 🔧 Команды для быстрой проверки

```bash
# Установка
pip install -e .

# Тесты
pytest obsidian_assistant/tests/ -v

# Проверка импортов
python -c "from obsidian_assistant.assistant import Assistant; from obsidian_assistant.telegram_bot import create_bot; print('OK')"

# Запуск CLI
python -m obsidian_assistant.cli init --vault-path "./demo_vault"
python -m obsidian_assistant.cli sync
```

---

## 📝 Инструкции для AI

1. **Не предполагай** структуру файлов — всегда проверяй `read_file` или `ls`.
2. **Импорты** должны использовать `obsidian_assistant.` (не `obsidian_ai_assistant`).
3. **После изменений** запускай тесты: `pytest obsidian_assistant/tests/ -v`.
4. **Не удаляй** файлы без подтверждения, кроме явно помеченных как мусор (`first_program.py`, `update_bot.py`).
5. **Обновляй** `PROJECT_SUMMARY.md` после значимых изменений.
6. **Сохраняй** промежуточные результаты — пользователь может прервать сессию.

---

## ❓ Вопросы для уточнения (задай пользователю перед началом работы)

Пожалуйста, ответь на эти вопросы — это поможет сфокусировать работу:

### 1. Приоритет на сегодня
Какую задачу решать в первую очередь?
- **A.** Полностью интегрировать Telegram-бота с `Assistant` (сохранение в Vault, поиск, чат).
- **B.** Начать с уборки проекта (удалить мусор, добавить `__main__.py`, привести в порядок).
- **C.** Другое: ___________

### 2. Формат заметок из Telegram
Сейчас заметки сохраняются в `AI-Memory/Telegram/Inbox/` (текст) и `AI-Memory/Telegram/Voice/` (голос). Нужно ли изменить структуру?

### 3. Локальная модель для чата
- Есть ли настроенная локальная LLM (Ollama, GPT4All, Llama)?
- Если нет — `/chat` будет возвращать ошибку до настройки `LOCAL_MODEL_CMD`.

### 4. Vault для тестов
- Использовать `demo_vault/` в корне проекта?
- Или указать путь к реальному Obsidian Vault?

---

## 📁 Файлы, которые AI должен прочитать в начале сессии

1. `PROJECT_SUMMARY.md` — актуальное состояние.
2. `obsidian_assistant/telegram_bot.py` — текущий бот.
3. `obsidian_assistant/assistant.py` — ядро (если планируется интеграция).
4. `obsidian_assistant/cli.py` — для понимания доступных команд.
5. `tmp_update_bot.py` — если планируется использовать черновик.

---

**Создан:** автоматически в конце предыдущей сессии.
**Назначение:** обеспечить непрерывность разработки между сессиями.
