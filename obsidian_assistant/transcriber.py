"""
Модуль транскрибации аудио с локальной моделью Whisper (faster-whisper).

Полностью бесплатное решение, работает оффлайн.
"""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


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


def transcribe_batch(
    directory: Path,
    model_size: str = "small",
    language: str = "multilingual",
    pattern: str = "*.ogg",
    output_dir: Path | None = None,
) -> list[dict[str, str]]:
    """
    Транскрибирует все аудиофайлы в директории.

    Args:
        directory: Директория с аудиофайлами
        model_size: Размер модели Whisper
        language: Язык речи
        pattern: Шаблон для поиска файлов (например, "*.ogg", "*.mp3")
        output_dir: Директория для сохранения .txt файлов (опционально)

    Returns:
        Список словарей с результатами транскрибации
    """
    files = sorted(directory.glob(pattern))
    if not files:
        logger.warning("Аудиофайлы не найдены: %s/%s", directory, pattern)
        return []

    results: list[dict[str, str]] = []
    for audio_path in files:
        logger.info("Транскрибация: %s", audio_path.name)
        try:
            text = transcribe_audio(audio_path, model_size, language)
            result = {
                "file": str(audio_path),
                "text": text,
                "status": "success",
            }
            results.append(result)

            if output_dir:
                output_dir.mkdir(parents=True, exist_ok=True)
                txt_path = output_dir / (audio_path.stem + ".txt")
                txt_path.write_text(text, encoding="utf-8")
                logger.info("Сохранено: %s", txt_path)
        except Exception as e:
            logger.error("Ошибка транскрибации %s: %s", audio_path, e)
            results.append(
                {"file": str(audio_path), "text": "", "status": f"error: {e}"}
            )

    logger.info(
        "Обработано файлов: %d/%d",
        len([r for r in results if r["status"] == "success"]),
        len(files),
    )
    return results
