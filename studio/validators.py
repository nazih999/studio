from __future__ import annotations

import py_compile
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, Tuple


FORBIDDEN_PATTERNS = [
    r"\bimport\s+subprocess\b",
    r"\bfrom\s+subprocess\s+import\b",
    r"\bimport\s+requests\b",
    r"\bimport\s+socket\b",
    r"\bimport\s+shutil\b",
    r"\bos\.system\s*\(",
    r"\beval\s*\(",
    r"\bexec\s*\(",
    r"\bunlink\s*\(",
    r"\brmtree\s*\(",
    r"\bremove\s*\(",
]


def safety_scan(source: str) -> Tuple[bool, list[str]]:
    issues: list[str] = []
    for pattern in FORBIDDEN_PATTERNS:
        if re.search(pattern, source):
            issues.append(f"Forbidden pattern: {pattern}")
    if "class EducationalVideo" not in source:
        issues.append("Missing class EducationalVideo.")
    if "from manim import" not in source:
        issues.append("Missing Manim import.")
    return not issues, issues


def compile_python(path: Path) -> Tuple[bool, str]:
    try:
        py_compile.compile(str(path), doraise=True)
        return True, "py_compile passed"
    except py_compile.PyCompileError as exc:
        return False, str(exc)


def run_manim(scene_file: Path, quality: str, timeout_seconds: int = 1800) -> Dict[str, Any]:
    quality_flag = f"-q{quality}"
    command = ["manim", quality_flag, str(scene_file), "EducationalVideo"]
    try:
        result = subprocess.run(
            command,
            cwd=scene_file.parent,
            text=True,
            capture_output=True,
            timeout=timeout_seconds,
            check=False,
        )
    except Exception as exc:
        return {
            "command": command,
            "returncode": -1,
            "accepted": False,
            "stdout_tail": "",
            "stderr_tail": f"{type(exc).__name__}: {exc}",
        }
    output = {
        "command": command,
        "returncode": result.returncode,
        "stdout_tail": result.stdout[-4000:],
        "stderr_tail": result.stderr[-4000:],
    }
    videos = sorted(
        scene_file.parent.glob("media/videos/**/EducationalVideo.mp4"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if videos:
        output["video_path"] = str(videos[0])
    output["accepted"] = result.returncode == 0 and bool(videos)
    return output


def validate_scene(scene_file: Path, render: bool, quality: str) -> Dict[str, Any]:
    source = scene_file.read_text(encoding="utf-8")
    safe, safety_issues = safety_scan(source)
    compile_ok, compile_output = compile_python(scene_file)
    result: Dict[str, Any] = {
        "accepted": safe and compile_ok,
        "safety": {"accepted": safe, "issues": safety_issues},
        "compile": {"accepted": compile_ok, "output": compile_output},
    }
    if render and result["accepted"]:
        render_result = run_manim(scene_file, quality)
        result["render"] = render_result
        result["accepted"] = bool(render_result.get("accepted"))
    return result
