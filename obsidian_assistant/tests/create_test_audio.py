"""Создание тестового аудиофайла для проверки транскрибации."""

import numpy as np
import wave
from pathlib import Path

# Создаём простой тестовый аудиофайл (синусоидальная волна)
sample_rate = 16000  # Стандартная частота для речи
duration = 2  # секунды
frequency = 440  # Гц (нота Ля)

# Генерируем синусоиду
t = np.linspace(0, duration, int(sample_rate * duration), False)
audio_data = np.sin(2 * np.pi * frequency * t)

# Нормализуем до 16-bit
audio_data = (audio_data * 32767).astype(np.int16)

# Сохраняем как WAV
output_path = Path("test_audio.wav")
with wave.open(str(output_path), "w") as wav_file:
    wav_file.setnchannels(1)  # Моно
    wav_file.setsampwidth(2)  # 16-bit
    wav_file.setframerate(sample_rate)
    wav_file.writeframes(audio_data.tobytes())

print(f"Создан тестовый файл: {output_path}")
print(f"Длительность: {duration} сек")
print(f"Частота: {sample_rate} Гц")
