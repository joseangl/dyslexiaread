"""
DysLexiRead — Servidor FastAPI
Endpoints: OCR, simplificación (streaming), TTS
"""

from dotenv import load_dotenv
load_dotenv()

import asyncio
import base64
import json
import os
import tempfile
from pathlib import Path
from typing import AsyncGenerator, Optional

import httpx
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from config import PROFILES
from ocr import extract_text
from prompts import build_system_prompt, build_user_prompt
from tts import synthesize_speech

# Rutas absolutas relativas al fichero, independientes del cwd
BASE_DIR   = Path(__file__).resolve().parent.parent
CLIENT_DIR = BASE_DIR / "client"
STATIC_DIR = CLIENT_DIR / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="DysLexiRead API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
async def root():
    return FileResponse(str(CLIENT_DIR / "index.html"))


@app.get("/profiles")
async def get_profiles():
    return {
        k: {
            "label": v["label"],
            "description": v["description"],
            "display": v["display"],
        }
        for k, v in PROFILES.items()
    }


@app.get("/config")
async def get_config():
    """Expone qué modelos están configurados (sin claves)."""
    return {
        "ocr_model":  os.getenv("OCR_MODEL", "no configurado"),
        "llm_model":  os.getenv("LITELLM_MODEL", "no configurado"),
    }


@app.post("/process/stream")
async def process_stream(
    image: UploadFile = File(...),
    profile: str = Form("primary"),
    include_original: bool = Form(False),
):
    if profile not in PROFILES:
        raise HTTPException(400, f"Perfil desconocido: {profile}")

    image_bytes = await image.read()
    image_b64 = base64.b64encode(image_bytes).decode()
    mime = image.content_type or "image/jpeg"

    async def event_stream() -> AsyncGenerator[str, None]:
        yield _sse("status", {"phase": "ocr", "message": "Extrayendo texto de la imagen..."})
        try:
            original_text = await extract_text(image_b64, mime)
        except Exception as e:
            yield _sse("error", {"message": f"Error en OCR: {str(e)}"})
            return

        if not original_text.strip():
            yield _sse("error", {"message": "No se detectó texto en la imagen."})
            return

        yield _sse("ocr_done", {"text": original_text})
        yield _sse("status", {"phase": "simplify", "message": "Simplificando texto..."})

        prof = PROFILES[profile]
        system_prompt = build_system_prompt(prof)
        user_prompt = build_user_prompt(original_text, prof)

        simplified_text = ""
        async for chunk in _stream_llm(system_prompt, user_prompt):
            simplified_text += chunk
            yield _sse("chunk", {"text": chunk})

        yield _sse("simplified_done", {"text": simplified_text})
        yield _sse("status", {"phase": "done", "message": "Listo"})

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.post("/tts")
async def text_to_speech(
    text: str = Form(...),
    profile: str = Form("primary"),
):
    if profile not in PROFILES:
        raise HTTPException(400, f"Perfil desconocido: {profile}")

    prof = PROFILES[profile]
    speed = prof.get("tts_speed", 1.0)

    try:
        audio_path = await synthesize_speech(text, speed=speed)
        return FileResponse(audio_path, media_type="audio/mpeg", filename="tts.mp3")
    except Exception as e:
        raise HTTPException(500, f"Error TTS: {str(e)}")


# ── helpers ───────────────────────────────────────────────────────────────────

def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


async def _stream_llm(system_prompt: str, user_prompt: str) -> AsyncGenerator[str, None]:
    """Usa LITELLM_MODEL para simplificación (no necesita visión)."""
    try:
        import litellm
        model = os.getenv("LITELLM_MODEL", "gpt-4o-mini")
        response = await litellm.acompletion(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            stream=True,
            temperature=0.3,
        )
        async for chunk in response:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
    except ImportError:
        async for chunk in _stream_openai_direct(system_prompt, user_prompt):
            yield chunk


async def _stream_openai_direct(system_prompt: str, user_prompt: str) -> AsyncGenerator[str, None]:
    api_key = os.getenv("OPENAI_API_KEY", "")
    model = os.getenv("LITELLM_MODEL", "gpt-4o-mini")

    async with httpx.AsyncClient(timeout=60) as client:
        async with client.stream(
            "POST",
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "stream": True,
                "temperature": 0.3,
            },
        ) as resp:
            async for line in resp.aiter_lines():
                if line.startswith("data: ") and line != "data: [DONE]":
                    try:
                        data = json.loads(line[6:])
                        delta = data["choices"][0]["delta"].get("content", "")
                        if delta:
                            yield delta
                    except Exception:
                        pass
