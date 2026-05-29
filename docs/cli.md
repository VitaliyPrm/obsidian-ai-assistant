# CLI команды

## Обзор

```bash
obsidian-assist [COMMAND] [OPTIONS]
```

## Команды

### `init`

Инициализация vault — создание папки AI-Memory.

```bash
obsidian-assist init --vault-path "./my_vault"
```

### `sync`

Синхронизация заметок из vault в векторный индекс.

```bash
obsidian-assist sync
```

### `search`

Поиск по заметкам с опциональными фильтрами.

```bash
# Простой поиск
obsidian-assist search "Python"

# С фильтрами
obsidian-assist search "Python" --block "Работа" --theme "Проекты"
```

### `chat`

Диалог с ассистентом с контекстом из заметок.

```bash
obsidian-assist chat "Расскажи о моих заметках по Python"
```

### `transcribe`

Транскрибация аудио файла.

```bash
obsidian-assist transcribe audio.ogg
```

### `transcribe-batch`

Пакетная транскрибация аудио файлов.

```bash
obsidian-assist transcribe-batch ./audio_files/ --output ./transcripts/
```

### `telegram`

Запуск Telegram бота.

```bash
obsidian-assist telegram
```
