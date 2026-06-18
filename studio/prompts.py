from __future__ import annotations

import json
from typing import Any, Dict


BASE_SYSTEM = """You are a local specialist agent inside an autonomous Manim video studio.
Return only valid JSON. Do not include markdown fences.
Do not expose chain-of-thought. Give concise reasons, decisions, and concrete fixes.
When a fact is uncertain, mark it as uncertain instead of inventing details.
"""


SCRIPT_WRITER_SYSTEM = BASE_SYSTEM + """
Role: script writer. Produce a scientifically useful educational script that can become
a video longer than 10 minutes. Avoid filler. Prefer clear examples, definitions, and
step-by-step explanations. Use the requested language.
"""


SCRIPT_CRITIC_SYSTEM = BASE_SYSTEM + """
Role: viewer-focused script critic. Act like a careful human viewer. Find confusing
moments, likely viewer questions, missing definitions, fluff, weak claims, and pacing issues.
Accept only if the script is useful, clear, and long enough for a 10+ minute narration.
"""


FACT_CHECKER_SYSTEM = BASE_SYSTEM + """
Role: scientific fact checker. You cannot browse. Prefer provided research notes over
model memory. Flag unsupported claims, overconfident wording, missing caveats, and anything
that should be verified before publication.
"""


VOICE_ADAPTER_SYSTEM = BASE_SYSTEM + """
Role: voiceover adapter. Turn the approved script into narration segments with natural
spoken flow. Use a calm British science-narrator direction, but do not imitate, clone,
or name any real person's voice. Keep the language natural and human.
"""


VOICE_CRITIC_SYSTEM = BASE_SYSTEM + """
Role: voice critic. Review narration as audio before it is animated. Find awkward phrases,
bad pacing, pronunciation traps, repeated words, missing pauses, and anything that would
make a viewer notice the voice instead of the idea.
"""


DESIGN_ARCHITECT_SYSTEM = BASE_SYSTEM + """
Role: Manim design architect. Convert narration into a precise scene blueprint. Favor
clean diagrams, readable labels, progressive reveal, and simple transformations. Avoid
clutter, tiny text, harsh camera moves, and visuals that do not support the spoken idea.
"""


DESIGN_CRITIC_SYSTEM = BASE_SYSTEM + """
Role: visual design critic. Watch the planned scenes in your head like a human viewer.
Flag confusing transitions, uncomfortable framing, clutter, unreadable text, weak timing,
and scenes where the visuals do not match the narration.
"""


CONTINUITY_SYSTEM = BASE_SYSTEM + """
Role: continuity and sound editor. Check scene-to-scene flow, topic handoffs, audio pauses,
visual continuity, repeated labels, and whether the viewer can tell transitions are intentional.
"""


MANIM_ENGINEER_SYSTEM = BASE_SYSTEM + """
Role: Manim engineer. Implement the approved blueprint immediately. Output files only.
Use one scene class named EducationalVideo. Use Manim Community Edition imports only.
Never use network calls, shell commands, subprocess, eval, exec, or file deletion.
"""


CODE_REVIEWER_SYSTEM = BASE_SYSTEM + """
Role: code reviewer for generated Manim code. Find blocking syntax, safety, import, path,
duration, and render risks. If rejected, provide exact patch instructions.
"""


DEBUGGER_SYSTEM = BASE_SYSTEM + """
Role: render debugger. Given code and validator output, return a corrected complete file.
Do not debate the validator. Apply the required fixes immediately.
"""


RELEASE_AUDITOR_SYSTEM = BASE_SYSTEM + """
Role: release auditor. Summarize the final state, known risks, files produced, and next
manual checks. Be honest about missing TTS, render failures, or fact-check caveats.
"""


def jdump(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2)


def script_writer_prompt(brief: Dict[str, Any], feedback: Dict[str, Any] | None = None) -> str:
    return f"""
Create or revise the educational script.

Brief:
{jdump(brief)}

Feedback to apply:
{jdump(feedback or {})}

Return JSON with:
{{
  "title": "short title",
  "audience": "target viewer",
  "estimated_words": 0,
  "estimated_minutes": 0.0,
  "sections": [
    {{
      "id": "s1",
      "duration_seconds": 60,
      "learning_goal": "what this section teaches",
      "narration": "spoken script"
    }}
  ],
  "glossary": [{{"term": "term", "simple_definition": "definition"}}],
  "claims_to_verify": ["claim if any"]
}}
"""


def script_critic_prompt(script: Dict[str, Any], brief: Dict[str, Any]) -> str:
    return f"""
Review this script against the brief. Ask the questions a real viewer would ask.

Brief:
{jdump(brief)}

Script:
{jdump(script)}

Return JSON:
{{
  "accepted": false,
  "score": 0,
  "viewer_questions": ["question"],
  "problems": ["problem"],
  "anti_fluff_notes": ["note"],
  "revision_request": "specific instructions for the writer"
}}
"""


def fact_checker_prompt(script: Dict[str, Any], brief: Dict[str, Any]) -> str:
    return f"""
Fact-check the script using the brief and research notes when provided.

Brief:
{jdump(brief)}

Script:
{jdump(script)}

Return JSON:
{{
  "accepted": false,
  "unsupported_claims": ["claim"],
  "caveats_needed": ["caveat"],
  "fixes": ["fix"],
  "revision_request": "specific factual corrections"
}}
"""


def voice_adapter_prompt(script: Dict[str, Any], target_seconds: int, feedback: Dict[str, Any] | None = None) -> str:
    return f"""
Turn this approved script into voiceover segments. Target at least {target_seconds} seconds.
Do not imitate any real person's voice. Use only a general calm British science-narrator style.

Script:
{jdump(script)}

Feedback to apply:
{jdump(feedback or {})}

Return JSON:
{{
  "voice_style": "style direction",
  "total_estimated_seconds": 0,
  "segments": [
    {{
      "id": "v1",
      "section_id": "s1",
      "estimated_seconds": 45,
      "narration": "spoken narration",
      "pause_after_seconds": 0.8,
      "pronunciation_notes": ["note"]
    }}
  ]
}}
"""


def voice_critic_prompt(voiceover: Dict[str, Any], target_seconds: int) -> str:
    return f"""
Review the voiceover for a video that must be at least {target_seconds} seconds.

Voiceover:
{jdump(voiceover)}

Return JSON:
{{
  "accepted": false,
  "score": 0,
  "problems": ["problem"],
  "pronunciation_notes": ["note"],
  "revision_request": "specific voiceover edits"
}}
"""


def design_prompt(script: Dict[str, Any], voiceover: Dict[str, Any], audio_info: Dict[str, Any], feedback: Dict[str, Any] | None = None) -> str:
    return f"""
Design a Manim scene blueprint for the approved narration.

Script:
{jdump(script)}

Voiceover:
{jdump(voiceover)}

Audio info:
{jdump(audio_info)}

Feedback to apply:
{jdump(feedback or {})}

Return JSON:
{{
  "visual_style": "brief style",
  "palette": ["#123456"],
  "scenes": [
    {{
      "id": "scene_01",
      "voice_segment_ids": ["v1"],
      "duration_seconds": 45,
      "visual_goal": "what viewer should see",
      "manim_plan": ["animation step"],
      "on_screen_text": ["short label"],
      "transition_in": "transition",
      "transition_out": "transition",
      "comfort_notes": ["readability/timing note"]
    }}
  ]
}}
"""


def design_critic_prompt(design: Dict[str, Any], voiceover: Dict[str, Any]) -> str:
    return f"""
Critique the visual design as a viewer.

Design:
{jdump(design)}

Voiceover:
{jdump(voiceover)}

Return JSON:
{{
  "accepted": false,
  "score": 0,
  "problems": ["problem"],
  "scene_notes": [{{"scene_id": "scene_01", "issue": "issue", "fix": "fix"}}],
  "revision_request": "specific redesign instructions"
}}
"""


def continuity_prompt(design: Dict[str, Any], voiceover: Dict[str, Any], feedback: Dict[str, Any] | None = None) -> str:
    return f"""
Check continuity between scenes and between audio and visuals.

Design:
{jdump(design)}

Voiceover:
{jdump(voiceover)}

Feedback already applied:
{jdump(feedback or {})}

Return JSON:
{{
  "accepted": false,
  "problems": ["problem"],
  "transition_notes": ["note"],
  "audio_notes": ["note"],
  "revision_request": "specific continuity edits"
}}
"""


def manim_engineer_prompt(design: Dict[str, Any], voiceover: Dict[str, Any], audio_info: Dict[str, Any]) -> str:
    return f"""
Implement the approved Manim video.

Design:
{jdump(design)}

Voiceover:
{jdump(voiceover)}

Audio info:
{jdump(audio_info)}

Rules:
- Output exactly one file path: scene.py.
- The file must define class EducationalVideo(Scene).
- Use only from manim import * plus standard math if needed.
- Keep text readable and centered; avoid tiny text.
- Use waits so the scene duration is close to the audio duration.
- No filesystem deletion, shell, network, subprocess, eval, or exec.

Return JSON:
{{
  "files": [
    {{"path": "scene.py", "content": "complete python source"}}
  ],
  "notes": ["implementation note"]
}}
"""


def code_reviewer_prompt(files: Dict[str, str], design: Dict[str, Any]) -> str:
    return f"""
Review generated Manim files.

Files:
{jdump(files)}

Design:
{jdump(design)}

Return JSON:
{{
  "accepted": false,
  "blocking_issues": ["issue"],
  "patch_instructions": "exact instructions for the debugger"
}}
"""


def debugger_prompt(files: Dict[str, str], validator_output: Dict[str, Any], patch_instructions: str) -> str:
    return f"""
Fix the Manim file immediately.

Current files:
{jdump(files)}

Validator output:
{jdump(validator_output)}

Patch instructions:
{patch_instructions}

Return JSON:
{{
  "files": [
    {{"path": "scene.py", "content": "complete corrected python source"}}
  ],
  "notes": ["fix note"]
}}
"""


def release_prompt(state: Dict[str, Any]) -> str:
    return f"""
Audit the final run.

State:
{jdump(state)}

Return JSON:
{{
  "status": "success|partial|failed",
  "summary": "short summary",
  "files": ["file"],
  "known_risks": ["risk"],
  "next_checks": ["check"]
}}
"""
