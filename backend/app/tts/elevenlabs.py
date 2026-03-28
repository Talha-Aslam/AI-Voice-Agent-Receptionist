import os
from typing import Iterable

import httpx
from dotenv import load_dotenv

load_dotenv()

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "")
BASE_URL = "https://api.elevenlabs.io/v1/text-to-speech"

HEADERS = {
    "xi-api-key": ELEVENLABS_API_KEY,
    "Content-Type": "application/json",
    "Accept": "audio/mpeg",
}


def stream_tts_audio(text: str) -> Iterable[bytes]:
    if not ELEVENLABS_API_KEY or not ELEVENLABS_VOICE_ID:
        # Fallback: yield silence-like short bytes to avoid frontend breakage
        yield b""
        return
    # Maximize streaming latency optimization (4 is max)
    url = f"{BASE_URL}/{ELEVENLABS_VOICE_ID}/stream?optimize_streaming_latency=4"
    payload = {
        "text": text,
        "model_id": "eleven_turbo_v2_5", # Turbo model specifically built for lowest latency
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.8},
    }
    try:
        with httpx.stream("POST", url, json=payload, headers=HEADERS, timeout=30.0) as r:
            r.raise_for_status()
            for chunk in r.iter_bytes():
                if chunk:
                    yield chunk
    except httpx.HTTPStatusError as e:
        print(f"ElevenLabs TTS Error: {e.response.status_code} - {e.response.text}")
        yield b""
    except Exception as e:
        print(f"TTS Stream Exception: {e}")
        yield b""
