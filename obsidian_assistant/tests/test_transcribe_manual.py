"""Тест модуля транскрибации."""

import wave
from pathlib import Path
from obsidian_assistant.transcriber import transcribe_audio


def create_test_wav(filename: str, duration: float = 1.0, frequency: int = 440) -> None:
    """Создаёт простой WAV файл с синусоидой для тестирования."""
    import math

    sample_rate = 44100
    n_samples = int(sample_rate * duration)

    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)  # моно
        wav_file.setsampwidth(2)  # 16 бит
        wav_file.setframerate(sample_rate)

        for i in range(n_samples):
            # Создаём синусоиду
            value = int(32767 * 0.1 * math.sin(2 * math.pi * frequency * i / sample_rate))
            wav_file.writeframesraw(value.to_bytes(2, byteorder='little', signed=True))

    print(f"Создан тестовый файл: {filename}")


def test_transcribe_audio():
    """Тестирует функцию транскрибации."""
    test_file = "test_audio.wav"

    try:
        # Создаём тестовый файл
        create_test_wav(test_file, duration=2.0)

        print("\nЗапуск транскрибации...")
        print("Это займёт несколько секунд (первый запуск скачает модель)...")

        # Транскрибируем
        text = transcribe_audio(Path(test_file), model_size="tiny")

        print(f"\nРезультат транскрибации: '{text}'")
        print("Тест пройден! Модуль транскрибации работает.")

    except Exception as e:
        print(f"\nОшибка при транскрибации: {e}")
        raise
    finally:
        # Удаляем тестовый файл
        if Path(test_file).exists():
            Path(test_file).unlink()
            print(f"\nТестовый файл удалён: {test_file}")


if __name__ == "__main__":
    test_transcribe_audio()
