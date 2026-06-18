from __future__ import annotations

import re
import subprocess
import wave
from pathlib import Path
from typing import Any, Dict, Iterable, List

from .config import TTSConfig


WORD_RE = re.compile(r"\b[\w'-]+\b", re.UNICODE)


def count_words(text: str) -> int:
    return len(WORD_RE.findall(text))


def estimate_seconds(text: str, wpm: int = 135) -> int:
    words = count_words(text)
    return max(1, int((words / max(wpm, 1)) * 60))


def segments_to_text(segments: Iterable[Dict[str, Any]]) -> str:
    chunks: List[str] = []
    for segment in segments:
        narration = str(segment.get("narration", "")).strip()
        if narration:
            chunks.append(narration)
    return "\n\n".join(chunks)


def make_silence_wav(path: Path, seconds: int, sample_rate: int = 22050) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frames = b"\x00\x00" * sample_rate * max(1, seconds)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(sample_rate)
        handle.writeframes(frames)


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as handle:
        return handle.getnframes() / float(handle.getframerate())


def synthesize_voiceover(
    voiceover: Dict[str, Any],
    output_dir: Path,
    config: TTSConfig,
    minimum_seconds: int,
) -> Dict[str, Any]:
    segments = voiceover.get("segments", [])
    text = segments_to_text(segments)
    estimated = max(minimum_seconds, estimate_seconds(text, config.wpm))
    output_dir.mkdir(parents=True, exist_ok=True)
    audio_path = output_dir / "voiceover.wav"
    script_path = output_dir / "voiceover.txt"
    script_path.write_text(text, encoding="utf-8")

    if config.engine != "piper":
        make_silence_wav(audio_path, estimated)
        return {
            "audio_path": str(audio_path),
            "script_path": str(script_path),
            "duration_seconds": estimated,
            "tts_engine": "silence",
            "warning": f"Unsupported TTS engine: {config.engine}",
        }

    if not config.piper_bin.exists() or not config.piper_model.exists():
        make_silence_wav(audio_path, estimated)
        return {
            "audio_path": str(audio_path),
            "script_path": str(script_path),
            "duration_seconds": estimated,
            "tts_engine": "silence",
            "warning": "Piper binary/model missing; generated timed silence instead.",
        }

    command = [
        str(config.piper_bin),
        "--model",
        str(config.piper_model),
        "--output_file",
        str(audio_path),
    ]
    if config.piper_config.exists():
        command.extend(["--config", str(config.piper_config)])

    try:
        result = subprocess.run(
            command,
            input=text,
            text=True,
            capture_output=True,
            timeout=max(300, estimated * 3),
            check=False,
        )
    except Exception as exc:
        make_silence_wav(audio_path, estimated)
        return {
            "audio_path": str(audio_path),
            "script_path": str(script_path),
            "duration_seconds": estimated,
            "tts_engine": "silence",
            "warning": f"Piper crashed; generated silence. {type(exc).__name__}: {exc}",
        }
    if result.returncode != 0 or not audio_path.exists():
        make_silence_wav(audio_path, estimated)
        return {
            "audio_path": str(audio_path),
            "script_path": str(script_path),
            "duration_seconds": estimated,
            "tts_engine": "silence",
            "warning": f"Piper failed; generated silence. stderr={result.stderr[-1000:]}",
        }

    duration = wav_duration(audio_path)
    return {
        "audio_path": str(audio_path),
        "script_path": str(script_path),
        "duration_seconds": duration,
        "tts_engine": "piper",
        "warning": "",
    }
