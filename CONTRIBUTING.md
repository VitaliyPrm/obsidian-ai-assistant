# Contributing to Obsidian AI Assistant

Спасибо за интерес к проекту! Мы рады любым вкладам — от баг-репортов до pull requests.

## Как внести вклад

### 1. Сообщить о проблеме

- Используйте [Issues](https://github.com/yourusername/obsidian-ai-assistant/issues)
- Опишите шаги воспроизведения, ожидаемое и фактическое поведение
- Укажите версию Python и ОС

### 2. Предложить улучшение

- Откройте Issue с префиксом `[Feature]`
- Опишите use-case и предлагаемое решение

### 3. Pull Request

1. Форкните репозиторий
2. Создайте ветку: `git checkout -b feature/my-feature`
3. Установите dev-зависимости: `pip install -e ".[dev]"`
4. Установите pre-commit hooks: `pre-commit install`
5. Внесите изменения
6. Убедитесь, что тесты проходят: `pytest obsidian_assistant/tests/ -v`
7. Убедитесь, что линтеры чисты: `ruff check .` и `mypy obsidian_assistant/`
8. Закоммитьте и запушьте
9. Откройте Pull Request

## Стандарты кода

- Python 3.11+
- Типизация обязательна (mypy — 0 ошибок)
- Форматирование через ruff
- Тесты для новой функциональности
- Docstrings для публичных функций и классов

## Локальная разработка

```bash
# Клонирование
git clone https://github.com/yourusername/obsidian-ai-assistant.git
cd obsidian-ai-assistant

# Установка в dev-режиме
pip install -e ".[dev]"

# Настройка pre-commit
pre-commit install

# Запуск тестов
pytest obsidian_assistant/tests/ -v

# Запуск линтеров
ruff check .
mypy obsidian_assistant/
```

## Структура коммитов

- `feat:` — новая функциональность
- `fix:` — исправление бага
- `docs:` — изменения документации
- `test:` — изменения тестов
- `refactor:` — рефакторинг
- `chore:` — обслуживание (зависимости, CI и т.д.)

## Лицензия

Внося вклад, вы соглашаетесь с тем, что ваш код будет распространяться под лицензией MIT.
