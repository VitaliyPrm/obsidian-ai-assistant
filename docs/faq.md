# FAQ

## Общие вопросы

### Какой Whisper модель выбрать?

| Модель | Скорость | Качество | VRAM |
|--------|----------|----------|------|
| tiny | Очень быстро | Низкое | ~1GB |
| base | Быстро | Среднее | ~1GB |
| small | Средне | Хорошее | ~2GB |
| medium | Медленно | Отличное | ~5GB |
| large-v2 | Очень медленно | Наилучшее | ~10GB |

Для русского языка рекомендуется `base` или `small`.

### Нужен ли OpenAI API ключ?

Нет, для транскрибации используется локальный faster-whisper. OpenAI ключ нужен только если вы используете `MODEL_BACKEND=openai`.

### Как работает шифрование?

Если задан `ENCRYPT_KEY`, индекс FAISS шифруется перед сохранением на диск. Ключ используется для derive ключа шифрования через PBKDF2.

### Можно ли использовать GPU?

Да, faster-whisper автоматически использует CUDA если доступно. Убедитесь что установлены CUDA-драйверы.

## Telegram бот

### Бот не отвечает

1. Проверьте `TELEGRAM_TOKEN`
2. Убедитесь что бот запущен: `docker-compose logs telegram-bot`
3. Проверьте `ALLOWED_TELEGRAM_CHAT_IDS`

### Голосовые не транскрибируются

1. Установите FFmpeg: `apt-get install ffmpeg`
2. Проверьте что модель Whisper скачалась
3. Проверьте логи: `cat bot_log.txt`

## Разработка

### Как добавить тест?

Создайте файл `obsidian_assistant/tests/test_my_feature.py`:

```python
import pytest
from obsidian_assistant.my_module import my_function

def test_my_function():
    assert my_function() == expected_result
```

### Pre-commit падает

```bash
pre-commit run --all-files
```

Исправьте ошибки и повторите.
