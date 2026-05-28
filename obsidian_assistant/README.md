# Obsidian AI Assistant

Модульный помощник для личной работы с Obsidian-памятью и гибкими моделями.

## Что входит

- Обход и запись заметок в Obsidian-vault
- Структура памяти: блоки → темы → записи
- Плагинная модельная архитектура для разных LLM/embeddings
- Шифрование локальной памяти
- Автоматическая синхронизация и поиск
- **Транскрибация аудио через локальную модель Whisper (бесплатно, оффлайн)**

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

1. Установите `TELEGRAM_TOKEN` в `.env`.
2. Запустите бота:

```bash
python -m obsidian_assistant.cli telegram
```

3. Отправляйте текст или голосовые сообщения в Telegram.

- Текст можно формировать с метаданными:
  - `Block: Работа`
  - `Theme: Идеи`
  - `Title: План на неделю`
- **Голосовые заметки автоматически расшифровываются через локальную модель Whisper** (faster-whisper).

### Настройка транскрибации

В `.env` можно настроить параметры транскрибации:

```env
# Бэкенд транскрибации (whisper_local - локальная модель)
TRANSCRIBER_BACKEND=whisper_local

# Размер модели Whisper (tiny, base, small, medium, large-v2)
# small - хороший баланс скорости и качества
WHISPER_MODEL=small
```

**Варианты моделей:**
- `tiny` — ~75 МБ, быстрее всего, качество ниже
- `base` — ~142 МБ, быстрый, среднее качество
- `small` — ~466 МБ, рекомендуемый баланс (по умолчанию)
- `medium` — ~1.5 ГБ, высокое качество, медленнее
- `large-v2` — ~3 ГБ, лучшее качество, требует больше ресурсов

## Транскрибация аудио через CLI

Транскрибируйте аудиофайлы напрямую:

```bash
python -m obsidian_assistant.cli transcribe path/to/audio.ogg
```

## Архитектура

- `obsidian_assistant/obsidian.py` — работа с vault и markdown-файлами
- `obsidian_assistant/memory.py` — блоки, темы и индексация памяти
- `obsidian_assistant/models.py` — адаптеры для моделей и эмбеддингов
- `obsidian_assistant/crypto.py` — шифрование локальных данных
- `obsidian_assistant/storage.py` — защищённое хранение индекса
- `obsidian_assistant/cli.py` — пользовательский интерфейс
- **`obsidian_assistant/transcriber.py` — локальная транскрибация через Whisper**
- **`obsidian_assistant/telegram_bot.py` — Telegram бот с поддержкой аудио**

## Принципы

- Модульность: легко добавлять новые адаптеры моделей
- Автоматизация: синхронизация памяти без ручной работы
- Мультиязычность: поддержка русского, английского и других языков
- Конфиденциальность: локальное хранение и шифрование
- **Бесплатность: локальная транскрибация без API ключей**

## Требования для транскрибации

- Python >= 3.11
- Зависимость `faster-whisper` (устанавливается автоматически)
- ~500 МБ свободного места для модели `small`
- При первом запуске модель скачивается автоматически

## Дальше

Если нужно, я могу добавить:

- поддержку конкретных локальных LLM (Llama, GPT4All, Ollama)
- интеграцию с Obsidian CLI/Hotkey
- daemon/службу автоматического сбора
- шаблоны заметок и метаданных
