"""
OCR: extracción de texto de imágenes.
  - Primario: LLM multimodal (variable OCR_MODEL en .env)
  - Fallback: Tesseract local (sin conexión)
"""

import base64
import json
import os

import httpx


async def extract_text(image_b64: str, mime: str = "image/jpeg") -> str:
    """Extrae texto de una imagen codificada en base64."""
    try:
        return await _ocr_llm(image_b64, mime)
    except Exception as e:
        print(f"[OCR] LLM falló ({e}), intentando Tesseract…")
        return await _ocr_tesseract(image_b64)


# ── LLM multimodal ────────────────────────────────────────────────────────────

async def _ocr_llm(image_b64: str, mime: str) -> str:
    """Usa el modelo OCR_MODEL (con visión) para extraer texto."""
    # OCR_MODEL separado del modelo de simplificación
    model = os.getenv("OCR_MODEL", os.getenv("LITELLM_MODEL", "gpt-4o-mini"))

    try:
        import litellm
        response = await litellm.acompletion(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:{mime};base64,{image_b64}"},
                        },
                        {
                            "type": "text",
                            "text": (
                                "Extrae TODO el texto que aparece en esta imagen, "
                                "tal cual está escrito, sin corregir ni modificar nada. "
                                "Devuelve únicamente el texto extraído, sin comentarios."
                            ),
                        },
                    ],
                }
            ],
            temperature=0.0,
        )
        return response.choices[0].message.content.strip()

    except ImportError:
        pass

    # Fallback directo a OpenAI vision si no hay litellm
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        raise RuntimeError("OCR_MODEL no disponible y OPENAI_API_KEY no configurada")

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:{mime};base64,{image_b64}"},
                            },
                            {
                                "type": "text",
                                "text": (
                                    "Extrae TODO el texto que aparece en esta imagen, "
                                    "tal cual está escrito. Solo el texto, sin comentarios."
                                ),
                            },
                        ],
                    }
                ],
                "temperature": 0.0,
            },
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()


# ── Tesseract fallback ────────────────────────────────────────────────────────

async def _ocr_tesseract(image_b64: str) -> str:
    """Tesseract offline como fallback."""
    import asyncio
    import io

    try:
        import pytesseract
        from PIL import Image
    except ImportError:
        raise RuntimeError(
            "Tesseract no disponible. Instala: pip install pytesseract pillow "
            "y asegúrate de tener tesseract-ocr instalado en el sistema."
        )

    def _run():
        img_bytes = base64.b64decode(image_b64)
        img = Image.open(io.BytesIO(img_bytes)).convert("L")
        try:
            text = pytesseract.image_to_string(img, lang="spa+eng", config="--psm 6")
        except pytesseract.TesseractError:
            text = pytesseract.image_to_string(img, config="--psm 6")
        return text.strip()

    return await asyncio.to_thread(_run)
