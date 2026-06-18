from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from .config import MODEL_PRESETS, StudioConfig, load_config, role_models_for_preset
from .pipeline import VideoStudio


def read_text_file(path: Path | None) -> str:
    if not path:
        return ""
    return path.read_text(encoding="utf-8")


def cmd_pull_models(args: argparse.Namespace) -> int:
    models = sorted(set(role_models_for_preset(args.preset).values()))
    for model in models:
        print(f"Pulling {model}...")
        result = subprocess.run(["ollama", "pull", model], check=False)
        if result.returncode != 0:
            return result.returncode
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    config = load_config(preset=args.preset)
    print(f"Preset: {config.model_preset}")
    print("Role models:")
    for role, model in config.role_models.items():
        print(f"  {role}: {model}")
    for command in ("ollama", "manim", "ffmpeg"):
        path = shutil.which(command)
        status = "ok" if path else "missing"
        print(f"{command}: {status} ({path or 'not found'})")
    checks = [
        ("piper_bin", config.tts.piper_bin.exists(), config.tts.piper_bin),
        ("piper_model", config.tts.piper_model.exists(), config.tts.piper_model),
    ]
    for name, ok, path in checks:
        status = "ok" if ok else "missing"
        print(f"{name}: {status} ({path})")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    config = load_config(
        preset=args.preset,
        target_minutes=args.target_minutes,
        output_dir=args.output_dir,
        render=not args.no_render,
        render_quality=args.render_quality,
    )
    studio = VideoStudio(config)
    research_text = read_text_file(args.research_file)
    run_dir = studio.run(args.topic, research_text)
    print(f"Run complete: {run_dir}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="manim-video-studio")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run = subparsers.add_parser("run", help="Generate a Manim educational video from a topic.")
    run.add_argument("topic", help="Video topic.")
    run.add_argument("--research-file", type=Path, help="Trusted notes to reduce hallucination.")
    run.add_argument("--target-minutes", type=float, default=None, help="Target duration. Default comes from env.")
    run.add_argument("--preset", choices=sorted(MODEL_PRESETS), help="Model preset.")
    run.add_argument("--output-dir", type=Path, default=None, help="Output directory.")
    run.add_argument("--render-quality", default=None, choices=["l", "m", "h", "p", "k"], help="Manim quality suffix.")
    run.add_argument("--no-render", action="store_true", help="Generate and validate code without rendering.")
    run.set_defaults(func=cmd_run)

    pull = subparsers.add_parser("pull-models", help="Pull all Ollama models for a preset.")
    pull.add_argument("--preset", choices=sorted(MODEL_PRESETS), default="github")
    pull.set_defaults(func=cmd_pull_models)

    doctor = subparsers.add_parser("doctor", help="Print configuration and local tool status.")
    doctor.add_argument("--preset", choices=sorted(MODEL_PRESETS), default=None)
    doctor.set_defaults(func=cmd_doctor)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
