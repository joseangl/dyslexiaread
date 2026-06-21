"""
TTS: síntesis de voz.
  - Primario: Kokoro TTS (local, alta calidad)
  - Alternativa local: Piper TTS (ultra rápido, ligero)
  - Remoto: ElevenLabs API (calidad premium)
  - Fallback: pyttsx3 (sin red, básico)
"""

import asyncio
import os
import tempfile
from pathlib import Path


async def synthesize_speech(text: str, speed: float = 1.0) -> str:
    """
    Sintetiza texto a voz. Devuelve la ruta del archivo MP3 generado.
    Prioridad: ElevenLabs (si hay API key) → Kokoro → Piper → pyttsx3
    """
    elevenlabs_key = os.getenv("ELEVENLABS_API_KEY", "")

    if elevenlabs_key:
        try:
            return await _tts_elevenlabs(text, speed, elevenlabs_key)
        except Exception as e:
            print(f"[TTS] ElevenLabs falló ({e}), intentando local…")

    try:
        return await _tts_kokoro(text, speed)
    except Exception as e:
        print(f"[TTS] Kokoro falló ({e}), intentando Piper…")

    try:
        return await _tts_piper(text, speed)
    except Exception as e:
        print(f"[TTS] Piper falló ({e}), usando pyttsx3…")

    return await _tts_pyttsx3(text, speed)


# ── ElevenLabs ────────────────────────────────────────────────────────────────

async def _tts_elevenlabs(text: str, speed: float, api_key: str) -> str:
    import httpx

    voice_id = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")  # Rachel
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            url,
            headers={"xi-api-key": api_key, "Content-Type": "application/json"},
            json={
                "text": text,
                "model_id": "eleven_multilingual_v2",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.75,
                    "speed": speed,
                },
            },
        )
        resp.raise_for_status()

    tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
    tmp.write(resp.content)
    tmp.close()
    return tmp.name


# ── Kokoro TTS ────────────────────────────────────────────────────────────────

async def _tts_kokoro(text: str, speed: float) -> str:
    """
    Requiere: pip install kokoro-onnx soundfile numpy
    Modelos en: https://huggingface.co/hexgrad/Kokoro-82M
    """
    def _run():
        from kokoro_onnx import Kokoro
        import soundfile as sf
        import numpy as np

        model_path = os.getenv("KOKORO_MODEL_PATH", "kokoro-v0_19.onnx")
        voices_path = os.getenv("KOKORO_VOICES_PATH", "voices.bin")
        voice = os.getenv("KOKORO_VOICE", "af")

        kokoro = Kokoro(model_path, voices_path)
        samples, sample_rate = kokoro.create(text, voice=voice, speed=speed, lang="es")

        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        sf.write(tmp.name, samples, sample_rate)
        return tmp.name

    wav_path = await asyncio.to_thread(_run)
    return await _wav_to_mp3(wav_path)


# ── Piper TTS ─────────────────────────────────────────────────────────────────

async def _tts_piper(text: str, speed: float) -> str:
    """
    Requiere: pip install piper-tts
    Modelos: https://huggingface.co/rhasspy/piper-voices
    """
    def _run():
        from piper.voice import PiperVoice

        model_path = os.getenv(
            "PIPER_MODEL_PATH",
            "es_ES-davefx-medium.onnx"
        )
        voice = PiperVoice.load(model_path)

        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        with wave_open(tmp.name, "wb") as wav_file:
            voice.synthesize(text, wav_file)
        return tmp.name

    wav_path = await asyncio.to_thread(_run)
    return await _wav_to_mp3(wav_path)


# ── pyttsx3 fallback ──────────────────────────────────────────────────────────

async def _tts_pyttsx3(text: str, speed: float) -> str:
    """Fallback básico sin dependencias externas de modelos."""
    def _run():
        import pyttsx3

        engine = pyttsx3.init()
        rate = engine.getProperty("rate")
        engine.setProperty("rate", int(rate * speed))

        # Intentar voz en español
        voices = engine.getProperty("voices")
        for v in voices:
            if "es" in v.id.lower() or "spanish" in v.name.lower():
                engine.setProperty("voice", v.id)
                break

        tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
        engine.save_to_file(text, tmp.name)
        engine.runAndWait()
        return tmp.name

    return await asyncio.to_thread(_run)


# ── helpers ───────────────────────────────────────────────────────────────────

async def _wav_to_mp3(wav_path: str) -> str:
    """Convierte WAV a MP3 usando ffmpeg si está disponible."""
    mp3_path = wav_path.replace(".wav", ".mp3")
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg", "-y", "-i", wav_path, "-q:a", "4", mp3_path,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.DEVNULL,
    )
    await proc.wait()
    if proc.returncode == 0 and Path(mp3_path).exists():
        Path(wav_path).unlink(missing_ok=True)
        return mp3_path
    # Si ffmpeg no está, devolver el WAV directamente
    return wav_path
