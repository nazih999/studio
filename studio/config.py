from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, Optional


ROLE_NAMES = (
    "script_writer",
    "script_critic",
    "scientific_fact_checker",
    "voice_adapter",
    "voice_critic",
    "design_architect",
    "design_critic",
    "continuity_editor",
    "manim_engineer",
    "code_reviewer",
    "render_debugger",
    "release_auditor",
)


MODEL_PRESETS: Dict[str, Dict[str, str]] = {
    "github": {
        "script_writer": "qwen3:4b",
        "script_critic": "qwen3:4b",
        "scientific_fact_checker": "qwen3:4b",
        "voice_adapter": "qwen3:4b",
        "voice_critic": "qwen3:4b",
        "design_architect": "qwen3:4b",
        "design_critic": "qwen3:4b",
        "continuity_editor": "qwen3:4b",
        "manim_engineer": "qwen2.5-coder:3b",
        "code_reviewer": "qwen2.5-coder:3b",
        "render_debugger": "qwen2.5-coder:3b",
        "release_auditor": "qwen2.5-coder:3b",
    },
    "strong": {
        "script_writer": "qwen3:8b",
        "script_critic": "qwen3:8b",
        "scientific_fact_checker": "qwen3:8b",
        "voice_adapter": "qwen3:8b",
        "voice_critic": "qwen3:8b",
        "design_architect": "qwen3:8b",
        "design_critic": "qwen3:8b",
        "continuity_editor": "qwen3:8b",
        "manim_engineer": "qwen2.5-coder:7b",
        "code_reviewer": "qwen2.5-coder:7b",
        "render_debugger": "qwen2.5-coder:7b",
        "release_auditor": "qwen2.5-coder:7b",
    },
    "tiny": {
        "script_writer": "qwen3:1.7b",
        "script_critic": "qwen3:1.7b",
        "scientific_fact_checker": "qwen3:1.7b",
        "voice_adapter": "qwen3:1.7b",
        "voice_critic": "qwen3:1.7b",
        "design_architect": "qwen3:1.7b",
        "design_critic": "qwen3:1.7b",
        "continuity_editor": "qwen3:1.7b",
        "manim_engineer": "qwen2.5-coder:1.5b",
        "code_reviewer": "qwen2.5-coder:1.5b",
        "render_debugger": "qwen2.5-coder:1.5b",
        "release_auditor": "qwen2.5-coder:1.5b",
    },
}


@dataclass(frozen=True)
class TTSConfig:
    engine: str = "piper"
    piper_bin: Path = Path("./tools/piper/piper")
    piper_model: Path = Path("./models/piper/en_GB-northern_english_male-medium.onnx")
    piper_config: Path = Path("./models/piper/en_GB-northern_english_male-medium.onnx.json")
    wpm: int = 135


@dataclass(frozen=True)
class StudioConfig:
    ollama_api_url: str = "http://localhost:11434/api/generate"
    ollama_timeout_seconds: int = 240
    ollama_keep_alive: str = "0"
    model_preset: str = "github"
    role_models: Dict[str, str] = field(default_factory=dict)
    language: str = "English"
    target_minutes: float = 10.5
    max_consensus_rounds: int = 3
    max_render_fix_rounds: int = 3
    output_dir: Path = Path("outputs")
    render_quality: str = "l"
    render: bool = True
    tts: TTSConfig = field(default_factory=TTSConfig)

    @property
    def target_seconds(self) -> int:
        return max(600, int(self.target_minutes * 60))


def load_dotenv(path: Path = Path(".env")) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default
    return int(value)


def env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None:
        return default
    return float(value)


def env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def role_models_for_preset(preset: str, roles: Iterable[str] = ROLE_NAMES) -> Dict[str, str]:
    base = dict(MODEL_PRESETS.get(preset, MODEL_PRESETS["github"]))
    for role in roles:
        env_name = f"MODEL_{role.upper()}"
        if os.getenv(env_name):
            base[role] = os.environ[env_name]
    return base


def load_config(
    *,
    preset: Optional[str] = None,
    target_minutes: Optional[float] = None,
    output_dir: Optional[Path] = None,
    render: Optional[bool] = None,
    render_quality: Optional[str] = None,
) -> StudioConfig:
    load_dotenv()
    model_preset = preset or os.getenv("MODEL_PRESET", "github")
    tts = TTSConfig(
        engine=os.getenv("TTS_ENGINE", "piper"),
        piper_bin=Path(os.getenv("PIPER_BIN", "./tools/piper/piper")),
        piper_model=Path(os.getenv("PIPER_MODEL", "./models/piper/en_GB-northern_english_male-medium.onnx")),
        piper_config=Path(os.getenv("PIPER_CONFIG", "./models/piper/en_GB-northern_english_male-medium.onnx.json")),
        wpm=env_int("TTS_WPM", 135),
    )
    return StudioConfig(
        ollama_api_url=os.getenv("OLLAMA_API_URL", "http://localhost:11434/api/generate"),
        ollama_timeout_seconds=env_int("OLLAMA_TIMEOUT_SECONDS", 240),
        ollama_keep_alive=os.getenv("OLLAMA_KEEP_ALIVE", "0"),
        model_preset=model_preset,
        role_models=role_models_for_preset(model_preset),
        language=os.getenv("LANGUAGE", "English"),
        target_minutes=target_minutes if target_minutes is not None else env_float("TARGET_MINUTES", 10.5),
        max_consensus_rounds=env_int("MAX_CONSENSUS_ROUNDS", 3),
        max_render_fix_rounds=env_int("MAX_RENDER_FIX_ROUNDS", 3),
        output_dir=output_dir or Path(os.getenv("OUTPUT_DIR", "outputs")),
        render_quality=render_quality or os.getenv("RENDER_QUALITY", "l"),
        render=render if render is not None else env_bool("RENDER", True),
        tts=tts,
    )
