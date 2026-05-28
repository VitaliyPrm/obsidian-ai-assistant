"""
Модуль транскрибации аудио с локальной моделью Whisper (faster-whisper).

Полностью бесплатное решение, работает оффлайн.
"""

from pathlib import Path


def transcribe_audio(
    audio_path: Path, model_size: str = "small", language: str = "multilingual"
) -> str:
    """
    Транскрибирует аудиофайл в текст используя локальную модель Whisper.

    Args:
        audio_path: Путь к аудиофайлу
        model_size: Размер модели (tiny, base, small, medium, large-v2)
                   Чем больше модель, тем точнее распознавание, но медленнее работа
        language: Язык речи (например, "ru", "en", "multilingual")
                 Если "multilingual", модель сама определит язык

    Returns:
        Распознанный текст

    Raises:
        ImportError: Если не установлен faster-whisper
    """
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise ImportError(
            "faster-whisper не установлен. Установите его командой: "
            "pip install faster-whisper"
        )

    # Загрузка модели (автоматически скачается при первом запуске)
    # Используем CPU для совместимости (CUDA может не быть установлена)
    model = WhisperModel(model_size, device="cpu", compute_type="int8")

    # Транскрибация
    # Если язык указан и не multilingual, передаём его в модель
    transcribe_kwargs = {}
    if language and language != "multilingual":
        transcribe_kwargs["language"] = language

    segments, _ = model.transcribe(str(audio_path), **transcribe_kwargs)

    # Собираем текст из всех сегментов
    return "".join(segment.text for segment in segments)
