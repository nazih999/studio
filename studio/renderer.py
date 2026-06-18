from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any, Dict, Iterable


def _py_string(value: Any) -> str:
    return json.dumps(str(value), ensure_ascii=False)


def fallback_scene_source(design: Dict[str, Any], audio_info: Dict[str, Any]) -> str:
    scenes = design.get("scenes") or []
    if not scenes:
        scenes = [
            {
                "id": "scene_01",
                "duration_seconds": max(10, int(audio_info.get("duration_seconds", 600))),
                "visual_goal": "Introduce the topic",
                "on_screen_text": ["Educational Video"],
                "manim_plan": ["Show title and supporting labels."],
            }
        ]

    blocks = []
    for index, scene in enumerate(scenes, start=1):
        duration = max(2, int(float(scene.get("duration_seconds", 20))))
        title = scene.get("visual_goal") or scene.get("id") or f"Scene {index}"
        labels = scene.get("on_screen_text") or []
        label = labels[0] if labels else title
        blocks.append(
            f"""
        title = Text({_py_string(title[:80])}, font_size=30).to_edge(UP)
        label = Text({_py_string(str(label)[:90])}, font_size=24).move_to(ORIGIN)
        box = RoundedRectangle(width=11.5, height=4.2, corner_radius=0.12, color=BLUE)
        self.play(FadeIn(title), Create(box), run_time=1.0)
        self.play(Write(label), run_time=1.0)
        self.wait({max(0.5, duration - 3):.2f})
        self.play(FadeOut(title), FadeOut(label), FadeOut(box), run_time=1.0)
"""
        )

    return f'''from manim import *


class EducationalVideo(Scene):
    def construct(self):
        self.camera.background_color = "#10141c"
{"".join(blocks)}
'''


def extract_files(response: Dict[str, Any]) -> Dict[str, str]:
    files: Dict[str, str] = {}
    for item in response.get("files", []):
        path = str(item.get("path", "")).strip()
        content = item.get("content", "")
        if path and isinstance(content, str):
            files[path] = content
    return files


def write_files(files: Dict[str, str], work_dir: Path) -> Dict[str, str]:
    written: Dict[str, str] = {}
    work_dir.mkdir(parents=True, exist_ok=True)
    for relative, content in files.items():
        safe_relative = Path(relative)
        if safe_relative.is_absolute() or ".." in safe_relative.parts:
            continue
        path = work_dir / safe_relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        written[str(safe_relative)] = str(path)
    return written


def mux_audio(video_path: Path, audio_path: Path, output_path: Path) -> Dict[str, Any]:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    command = [
        "ffmpeg",
        "-y",
        "-i",
        str(video_path),
        "-i",
        str(audio_path),
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-shortest",
        str(output_path),
    ]
    try:
        result = subprocess.run(command, text=True, capture_output=True, check=False)
    except Exception as exc:
        return {
            "accepted": False,
            "command": command,
            "returncode": -1,
            "stdout_tail": "",
            "stderr_tail": f"{type(exc).__name__}: {exc}",
            "output_path": "",
        }
    return {
        "accepted": result.returncode == 0 and output_path.exists(),
        "command": command,
        "returncode": result.returncode,
        "stdout_tail": result.stdout[-2000:],
        "stderr_tail": result.stderr[-2000:],
        "output_path": str(output_path) if output_path.exists() else "",
    }


def first_existing(paths: Iterable[str]) -> Path | None:
    for value in paths:
        path = Path(value)
        if path.exists():
            return path
    return None
