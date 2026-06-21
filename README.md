# DyslexiaREAD 📖

A client-server application that simplifies text for people with dyslexia, using local or remote LLMs for adaptive text simplification, multimodal OCR, and dyslexia-friendly text-to-speech.

---

## About

**DyslexiaREAD** is a research prototype that explores how modern AI tools (LLMs, multimodal vision models, and TTS engines) can help people with dyslexia read more comfortably. The user photographs or uploads a page of text (a book, a worksheet, a textbook, etc.), and the system:

1. **Extracts** the text from the image using OCR (a multimodal LLM by default, with Tesseract as an offline fallback).
2. **Simplifies** the extracted text according to a reading profile (early childhood, primary school, secondary school, university, or general adult), adjusting sentence length, vocabulary, and tone.
3. **Presents** the simplified text on screen using the OpenDyslexic font and a fully configurable layout (font size, line spacing, letter spacing, words per line, background color).
4. **Optionally reads the text aloud** through a text-to-speech engine, with playback speed adapted to the selected profile.

Each reading profile coordinates three layers at once — the LLM prompt, the on-screen presentation, and the TTS speed — so that switching profiles produces a coherent reading experience rather than independently configured settings.

This is a prototype built for experimentation and educational purposes, not a clinically validated tool. It is not a substitute for professional assessment or support from a speech therapist or learning specialist.

---

## Attribution

Developed by **Jose A. Gonzalez-Lopez**
Dept. of Signal Theory, Telematics and Communications, University of Granada, Granada, SPAIN

---

## License
This project is licensed under **AGPL-3.0**. Commercial licenses (without AGPL's copyleft obligations) are available — contact joseangl [at] ugr [dot] es for details.

---

## Citation

If you use DyslexiaREAD in academic work, please cite it as:

```bibtex
@software{gonzalezlopez_dyslexiaread,
  author      = {Gonzalez-Lopez, Jose A.},
  title       = {DyslexiaREAD: An AI-Assisted Text Simplification Tool for Readers with Dyslexia},
  year        = {2026},
  institution = {Dept. of Signal Theory, Telematics and Communications, University of Granada},
  address     = {Granada, Spain},
  note        = {Software prototype}
}
```

---

## 🔧 Prerequisites: Ollama, LLMs, and Tesseract

Before starting the server you need **at least one AI engine** available (either local via Ollama, or remote via an API key), and optionally Tesseract as an offline OCR fallback.

### Install Ollama (local models)

**macOS:**
```bash
brew install ollama
# or download the .dmg from https://ollama.com/download
```

**Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows:**
Download the installer from [ollama.com/download](https://ollama.com/download) and follow the setup wizard.

Once installed, start the Ollama server (leave it running in a terminal):
```bash
ollama serve
```

### Quickly verify the Ollama installation

After installing, run these checks before pulling any model:

```bash
# 1. Check the installed version
ollama --version

# 2. Confirm the server is up and reachable
curl http://localhost:11434

# 3. Pull a tiny test model and run a quick prompt
ollama pull llama3.2:1b
ollama run llama3.2:1b "Say hello in Spanish"

# 4. List installed models
ollama list
```

If `curl http://localhost:11434` returns "Ollama is running", the server is correctly set up and ready for the models below.

### Download the required models

DyslexiaREAD uses **two separate models**: one with vision for OCR, and one text-only model for simplification.

```bash
# OCR model (vision-capable) — pick one based on your hardware:
ollama pull moondream:v2            # ~2 GB, very lightweight and fast
ollama pull qwen2.5vl:7b            # ~5 GB, better OCR quality
ollama pull llama3.2-vision:11b     # ~8 GB, strong general quality

# Simplification model (text-only) — pick one based on your hardware:
ollama pull llama3.2:3b             # ~2 GB, fast and lightweight
ollama pull qwen2.5:3b              # ~2 GB, good Spanish support
ollama pull mistral:7b              # ~5 GB, higher quality
```

> 💡 On machines with limited RAM/VRAM, use `moondream:v2` + `llama3.2:3b` (~4 GB total). On more powerful machines (16 GB+ unified memory or VRAM), `qwen2.5vl:7b` + `mistral:7b` gives better results.

Verify the models are downloaded:
```bash
ollama list
```

### Alternative: use remote APIs instead of Ollama

If you'd rather not install anything locally, you can use OpenAI or Anthropic directly — you only need an API key (see the configuration section below). Ollama is not required in that case.

### Install Tesseract (offline OCR fallback)

Tesseract is automatically used as a fallback if the vision model (local or remote) fails or is unavailable.

**macOS:**
```bash
brew install tesseract tesseract-lang
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install tesseract-ocr tesseract-ocr-spa
```

**Windows:**
Download the installer from [github.com/UB-Mannheim/tesseract/wiki](https://github.com/UB-Mannheim/tesseract/wiki) and add the install path to your system PATH.

Verify the installation:
```bash
tesseract --version
```

---

## Architecture

```
dyslexia-app/
├── server/
│   ├── main.py        # FastAPI — /profiles, /process/stream, /tts endpoints
│   ├── config.py      # Simplification profiles (prompt + display + tts)
│   ├── prompts.py     # LLM prompt construction
│   ├── ocr.py         # OCR: multimodal LLM (primary) + Tesseract (fallback)
│   ├── tts.py         # TTS: ElevenLabs / Kokoro / Piper / pyttsx3
│   ├── requirements.txt
│   └── .env.example
└── client/
    └── index.html     # SPA with OpenDyslexic font, controls, SSE streaming
```

## Quick start

### 1. Install server dependencies

```bash
cd server
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
# Edit .env with your API key and chosen model
```

DyslexiaREAD uses **two separate model variables**: one for OCR (requires vision) and one for text simplification (no vision needed):

| Variable | Purpose | Example |
|---|---|---|
| `OCR_MODEL` | Extract text from the image | `ollama/moondream:v2` |
| `LITELLM_MODEL` | Simplify the extracted text | `ollama/llama3.2:3b` |

Options by provider:

| Provider | Variables |
|---|---|
| Local Ollama | `OCR_MODEL=ollama/moondream:v2` + `LITELLM_MODEL=ollama/llama3.2:3b` (no API key needed, requires `ollama serve`) |
| OpenAI | `OCR_MODEL=gpt-4o-mini` + `LITELLM_MODEL=gpt-4o-mini` + `OPENAI_API_KEY=sk-...` |
| Anthropic | `LITELLM_MODEL=claude-3-5-haiku-20241022` + `ANTHROPIC_API_KEY=sk-ant-...` (for OCR use Ollama or OpenAI — direct Anthropic vision is not yet mapped in `ocr.py`) |

### 3. Start the server

```bash
cd server
uvicorn main:app --reload --port 8000
```

The client is served at `http://localhost:8000`.

---

## TTS — speech synthesis options

The system tries the following engines in order, using the first one available:

### ElevenLabs (premium quality, requires internet)
```env
ELEVENLABS_API_KEY=your_key
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM  # Rachel (multilingual)
```

### Kokoro TTS (local, high quality)
```bash
pip install kokoro-onnx soundfile numpy
# Download models:
wget https://huggingface.co/hexgrad/Kokoro-82M/resolve/main/kokoro-v0_19.onnx
wget https://huggingface.co/hexgrad/Kokoro-82M/resolve/main/voices.bin
```
```env
KOKORO_MODEL_PATH=./kokoro-v0_19.onnx
KOKORO_VOICES_PATH=./voices.bin
```

### Piper TTS (local, ultra-fast)
```bash
pip install piper-tts
# Download a Spanish model:
# https://huggingface.co/rhasspy/piper-voices/tree/main/es/es_ES/davefx/medium
```
```env
PIPER_MODEL_PATH=./es_ES-davefx-medium.onnx
```

### pyttsx3 (basic fallback, no extra models)
```bash
pip install pyttsx3
```

---

## Simplification profiles

Each profile coordinates three layers at once:
- **LLM prompt**: sentence length, vocabulary, tone, specific instructions
- **Display**: font, line spacing, letter spacing, background color, words per line
- **TTS**: synthesis speed

| Profile | Age | Max sentence length |
|---|---|---|
| Early childhood | 4–7 years | 8 words |
| Primary school | 8–12 years | 12 words |
| Secondary school | 12–17 years | 18 words |
| University | 17+ years | 22 words |
| General adult | 18+ years | 15 words |

To add or modify profiles: edit `server/config.py`.

---

## OCR

- **Primary**: multimodal LLM — local via Ollama (`moondream2`, `qwen2.5vl`, `llama3.2-vision`, etc.) or remote (GPT-4o, Claude 3)
  - More robust with real-world pages, varied typefaces, and noisy images
- **Offline fallback**: Tesseract (requires `sudo apt install tesseract-ocr tesseract-ocr-spa`, see installation above)

---

## Mobile device usage

The upload field has `capture="environment"` enabled, so on mobile it opens the rear camera directly to photograph text in real time. A dedicated webcam mode is also available for desktop computers.

---

## Development and extension

### Adding a new LLM provider
LiteLLM supports 100+ providers. Just change `LITELLM_MODEL` (and `OCR_MODEL` if the provider supports vision) in `.env`:
- `gemini/gemini-1.5-flash` (Google)
- `mistral/mistral-small` (Mistral AI)
- `ollama/phi3` (Microsoft Phi, local)

### Adding a new profile
In `config.py`, add a new entry to the `PROFILES` dictionary with the keys `label`, `description`, `max_words_per_sentence`, `vocabulary`, `tone`, `extra_instructions`, `display`, and `tts_speed`.
