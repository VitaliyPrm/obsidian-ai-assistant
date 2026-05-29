# Конфигурация

Конфигурация осуществляется через файл `.env` в корне проекта.

## Обязательные переменные

| Переменная | Описание | Пример |
|-----------|----------|--------|
| `VAULT_PATH` | Путь к Obsidian vault | `./my_vault` |
| `TELEGRAM_TOKEN` | Токен Telegram бота | `123456:ABC...` |

## Опциональные переменные

| Переменная | Описание | По умолчанию |
|-----------|----------|-------------|
| `MODEL_BACKEND` | Бэкенд LLM (`openai`, `local`) | `local` |
| `MODEL_NAME` | Название модели | `gpt-3.5-turbo` |
| `EMBEDDINGS_MODEL` | Модель эмбеддингов | `all-MiniLM-L6-v2` |
| `WHISPER_MODEL` | Модель Whisper | `base` |
| `LANGUAGE` | Язык транскрибации | `ru` |
| `ENCRYPT_KEY` | Ключ шифрования индекса | — |
| `AUTO_SYNC` | Авто-синхронизация при старте | `false` |
| `ALLOWED_TELEGRAM_CHAT_IDS` | Разрешённые chat_id | — |
| `OPENAI_API_KEY` | API ключ OpenAI | — |
| `ASSISTANT_NOTES_ROOT` | Папка для AI-заметок | `AI-Memory` |

## Пример .env

```env
VAULT_PATH=./demo_vault
TELEGRAM_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
MODEL_BACKEND=local
WHISPER_MODEL=base
LANGUAGE=ru
AUTO_SYNC=true
```
