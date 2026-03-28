import io
from typing import Optional

try:
    import whisper  # type: ignore
except ImportError:  # pragma: no cover
    whisper = None


def transcribe_audio(upload_file) -> Optional[str]:
    if whisper is None:
        return None
    audio_bytes = upload_file.file.read()
    audio_buffer = io.BytesIO(audio_bytes)
    model = whisper.load_model("base")
    result = model.transcribe(audio_buffer)
    return result.get("text")
