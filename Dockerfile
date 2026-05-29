# Dockerfile для Obsidian AI Assistant
FROM python:3.11-slim

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Рабочая директория
WORKDIR /app

# Копирование файлов проекта
COPY pyproject.toml ./
COPY obsidian_assistant/ ./obsidian_assistant/

# Установка зависимостей
RUN pip install --no-cache-dir -e .[local]

# Копирование конфигурационных файлов
COPY .env.example .env.example
COPY .env.demo .env.demo

# Создание директории для vault
RUN mkdir -p /data/vault

# Переменная окружения для пути к vault
ENV VAULT_PATH=/data/vault

# Точка входа
ENTRYPOINT ["python", "-m", "obsidian_assistant.cli"]
