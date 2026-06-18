from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Dict

from .config import StudioConfig
from .logbook import LogBook
from .ollama_client import OllamaClient
from .prompts import (
    CODE_REVIEWER_SYSTEM,
    CONTINUITY_SYSTEM,
    DEBUGGER_SYSTEM,
    DESIGN_ARCHITECT_SYSTEM,
    DESIGN_CRITIC_SYSTEM,
    FACT_CHECKER_SYSTEM,
    MANIM_ENGINEER_SYSTEM,
    RELEASE_AUDITOR_SYSTEM,
    SCRIPT_CRITIC_SYSTEM,
    SCRIPT_WRITER_SYSTEM,
    VOICE_ADAPTER_SYSTEM,
    VOICE_CRITIC_SYSTEM,
    code_reviewer_prompt,
    continuity_prompt,
    debugger_prompt,
    design_critic_prompt,
    design_prompt,
    fact_checker_prompt,
    manim_engineer_prompt,
    release_prompt,
    script_critic_prompt,
    script_writer_prompt,
    voice_adapter_prompt,
    voice_critic_prompt,
)
from .renderer import extract_files, fallback_scene_source, mux_audio, write_files
from .tts import synthesize_voiceover
from .validators import validate_scene


class VideoStudio:
    def __init__(self, config: StudioConfig):
        self.config = config
        self.client = OllamaClient(config)

    def _run_id(self) -> str:
        return datetime.now().strftime("%Y%m%d-%H%M%S")

    def _ask(self, role: str, system: str, prompt: str, phase: str, log: LogBook, temperature: float = 0.2) -> Dict[str, Any]:
        try:
            response = self.client.generate_json(role=role, system=system, prompt=prompt, temperature=temperature)
        except Exception as exc:
            response = {
                "accepted": False,
                "problems": [f"{type(exc).__name__}: {exc}"],
                "revision_request": "Retry after fixing the local model/runtime issue.",
            }
        log.event(phase, {"role": role, "model": self.config.role_models[role], "response": response})
        return response

    def _accepted(self, response: Dict[str, Any]) -> bool:
        score_raw = response.get("score", 0) or 0
        try:
            score = int(float(score_raw))
        except (TypeError, ValueError):
            score = 0
        return bool(response.get("accepted")) or score >= 8

    def _script_loop(self, brief: Dict[str, Any], log: LogBook) -> Dict[str, Any]:
        feedback: Dict[str, Any] = {}
        script: Dict[str, Any] = {}
        for round_num in range(1, self.config.max_consensus_rounds + 1):
            script = self._ask(
                "script_writer",
                SCRIPT_WRITER_SYSTEM,
                script_writer_prompt(brief, feedback),
                f"script_writer_round_{round_num}",
                log,
            )
            critique = self._ask(
                "script_critic",
                SCRIPT_CRITIC_SYSTEM,
                script_critic_prompt(script, brief),
                f"script_critic_round_{round_num}",
                log,
            )
            facts = self._ask(
                "scientific_fact_checker",
                FACT_CHECKER_SYSTEM,
                fact_checker_prompt(script, brief),
                f"fact_checker_round_{round_num}",
                log,
            )
            if self._accepted(critique) and bool(facts.get("accepted")):
                return script
            feedback = {"critic": critique, "fact_checker": facts}
        return script

    def _voice_loop(self, script: Dict[str, Any], log: LogBook) -> Dict[str, Any]:
        feedback: Dict[str, Any] = {}
        voiceover: Dict[str, Any] = {}
        for round_num in range(1, self.config.max_consensus_rounds + 1):
            voiceover = self._ask(
                "voice_adapter",
                VOICE_ADAPTER_SYSTEM,
                voice_adapter_prompt(script, self.config.target_seconds, feedback),
                f"voice_adapter_round_{round_num}",
                log,
            )
            critique = self._ask(
                "voice_critic",
                VOICE_CRITIC_SYSTEM,
                voice_critic_prompt(voiceover, self.config.target_seconds),
                f"voice_critic_round_{round_num}",
                log,
            )
            if self._accepted(critique):
                return voiceover
            feedback = critique
        return voiceover

    def _design_loop(self, script: Dict[str, Any], voiceover: Dict[str, Any], audio_info: Dict[str, Any], log: LogBook) -> Dict[str, Any]:
        feedback: Dict[str, Any] = {}
        design: Dict[str, Any] = {}
        for round_num in range(1, self.config.max_consensus_rounds + 1):
            design = self._ask(
                "design_architect",
                DESIGN_ARCHITECT_SYSTEM,
                design_prompt(script, voiceover, audio_info, feedback),
                f"design_architect_round_{round_num}",
                log,
            )
            critique = self._ask(
                "design_critic",
                DESIGN_CRITIC_SYSTEM,
                design_critic_prompt(design, voiceover),
                f"design_critic_round_{round_num}",
                log,
            )
            continuity = self._ask(
                "continuity_editor",
                CONTINUITY_SYSTEM,
                continuity_prompt(design, voiceover, critique),
                f"continuity_round_{round_num}",
                log,
            )
            if self._accepted(critique) and bool(continuity.get("accepted")):
                return design
            feedback = {"design_critic": critique, "continuity": continuity}
        return design

    def _implementation_loop(self, design: Dict[str, Any], voiceover: Dict[str, Any], audio_info: Dict[str, Any], work_dir: Path, log: LogBook) -> Dict[str, Any]:
        generated = self._ask(
            "manim_engineer",
            MANIM_ENGINEER_SYSTEM,
            manim_engineer_prompt(design, voiceover, audio_info),
            "manim_engineer",
            log,
            temperature=0.1,
        )
        files = extract_files(generated)
        if "scene.py" not in files:
            files["scene.py"] = fallback_scene_source(design, audio_info)
            log.event("fallback_scene", {"reason": "Model did not return scene.py; used deterministic fallback."})

        for round_num in range(0, self.config.max_render_fix_rounds + 1):
            written = write_files(files, work_dir)
            scene_path = Path(written["scene.py"])
            review = self._ask(
                "code_reviewer",
                CODE_REVIEWER_SYSTEM,
                code_reviewer_prompt(files, design),
                f"code_review_round_{round_num}",
                log,
                temperature=0.1,
            )
            validator_output = validate_scene(scene_path, self.config.render, self.config.render_quality)
            log.event(f"local_validation_round_{round_num}", validator_output)
            if self._accepted(review) and bool(validator_output.get("accepted")):
                return {"files": written, "validation": validator_output}
            if round_num >= self.config.max_render_fix_rounds:
                return {"files": written, "validation": validator_output, "review": review}
            patch_instructions = str(review.get("patch_instructions") or review.get("blocking_issues") or "")
            fixed = self._ask(
                "render_debugger",
                DEBUGGER_SYSTEM,
                debugger_prompt(files, validator_output, patch_instructions),
                f"render_debugger_round_{round_num + 1}",
                log,
                temperature=0.1,
            )
            next_files = extract_files(fixed)
            if "scene.py" in next_files:
                files = next_files
            else:
                files["scene.py"] = fallback_scene_source(design, audio_info)
        return {"files": write_files(files, work_dir), "validation": {"accepted": False}}

    def run(self, topic: str, research_text: str = "") -> Path:
        run_dir = self.config.output_dir / self._run_id()
        log = LogBook(run_dir)
        work_dir = run_dir / "work"
        audio_dir = run_dir / "audio"

        brief = {
            "topic": topic,
            "language": self.config.language,
            "target_seconds": self.config.target_seconds,
            "target_minutes": self.config.target_minutes,
            "research_notes": research_text,
            "hard_requirements": [
                "all narration, on-screen text, labels, and reports intended for the video must be in English",
                "final video must be longer than 10 minutes",
                "script must be useful, scientific, and not padded with filler",
                "voice direction must not clone or impersonate any real person",
                "Manim code must be renderable in a clean environment",
            ],
        }
        log.event("brief", brief)

        script = self._script_loop(brief, log)
        voiceover = self._voice_loop(script, log)
        audio_info = synthesize_voiceover(voiceover, audio_dir, self.config.tts, self.config.target_seconds)
        log.event("tts", audio_info)
        design = self._design_loop(script, voiceover, audio_info, log)
        implementation = self._implementation_loop(design, voiceover, audio_info, work_dir, log)

        validation = implementation.get("validation", {})
        render_info = validation.get("render", {}) if isinstance(validation, dict) else {}
        mux_info: Dict[str, Any] = {"accepted": False}
        video_path = render_info.get("video_path")
        if video_path and audio_info.get("audio_path"):
            mux_info = mux_audio(Path(video_path), Path(audio_info["audio_path"]), run_dir / "final_video.mp4")
            log.event("mux_audio", mux_info)

        state = {
            "run_dir": str(run_dir),
            "brief": brief,
            "script": script,
            "voiceover": voiceover,
            "audio_info": audio_info,
            "design": design,
            "implementation": implementation,
            "mux": mux_info,
        }
        audit = self._ask("release_auditor", RELEASE_AUDITOR_SYSTEM, release_prompt(state), "release_audit", log)
        state["release_audit"] = audit
        log.state(state)
        return run_dir
