# Docker

## Быстрый старт

```bash
docker-compose up --build
```

## Сервисы

### `assistant`

Основной сервис для CLI-команд.

```bash
docker-compose run assistant init --vault-path /data/vault
docker-compose run assistant sync
docker-compose run assistant search "Python"
```

### `telegram-bot`

Telegram бот в фоновом режиме.

```bash
docker-compose up -d telegram-bot
```

## Персистентность

- `./vault:/data/vault` — ваш Obsidian vault
- `./logs:/app/logs` — логи бота

## Переменные окружения

Создайте `.env` файл рядом с `docker-compose.yml`:

```env
VAULT_PATH=/data/vault
TELEGRAM_TOKEN=your_token
MODEL_BACKEND=local
WHISPER_MODEL=base
LANGUAGE=ru
```

## Сборка образа

```bash
docker build -t obsidian-assist .
docker run -it --env-file .env -v ./vault:/data/vault obsidian-assist sync
```
