# Manim Video Studio

Local multi-agent studio for producing a 10+ minute educational Manim video from a topic.
It uses Ollama for local LLM roles, Piper for optional local TTS, Manim for animation,
and ffmpeg for muxing audio with the rendered video.

## Model plan

Default preset is `github`, built to fit a small CPU runner:

| Role | Default model | Why |
| --- | --- | --- |
| Script writer, script critic, fact checker, voice adapter, design architect, design critic, continuity editor | `qwen3:4b` | Good multilingual reasoning for a small runner, large context, low memory. |
| Manim engineer, code reviewer, render debugger, release auditor | `qwen2.5-coder:3b` | Small code model that is much cheaper than a 7B/14B model on CPU runners. |
| Voice synthesis | Piper voice `en_GB-northern_english_male-medium` | Free local TTS, British scientific-narrator direction without imitating a real person. |

For a stronger self-hosted server, set `MODEL_PRESET=strong`:

| Role group | Strong model |
| --- | --- |
| Writing, critique, design, continuity | `qwen3:8b` |
| Code, review, debugging | `qwen2.5-coder:7b` |

You can override any role with env vars such as `MODEL_SCRIPT_WRITER=qwen3:8b`.

## Pipeline

1. Script writer creates a 10+ minute educational script.
2. Script critic asks likely viewer questions, removes fluff, and requests revisions.
3. Fact checker flags unsupported or suspicious scientific claims. For best accuracy, pass a research file.
4. Voice adapter turns the final script into natural narration segments.
5. Voice critic reviews pacing, pronunciation traps, and awkward phrasing.
6. Piper creates a local WAV voiceover, or the studio creates timed silence if Piper is unavailable.
7. Design architect maps narration to Manim scenes and transitions.
8. Design critic reviews visual clarity, comfort, clutter, and readability.
9. Continuity editor checks scene transitions and audio continuity.
10. Manim engineer writes the Manim scene.
11. Code reviewer and local validators check safety, imports, syntax, and render errors.
12. Render debugger applies fixes immediately when validation fails.
13. Release auditor writes a final report.

## Quick start

Install system tools:

```bash
sudo apt-get update
sudo apt-get install -y ffmpeg libcairo2-dev libpango1.0-dev fonts-dejavu fonts-noto-core
```

Install Python dependencies:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

Install Ollama, then pull the default models:

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama serve
python3 -m studio.cli pull-models --preset github
```

Optional local TTS setup:

```bash
bash scripts/install_piper_linux.sh
bash scripts/download_piper_voice.sh
```

Run the studio:

```bash
./run.sh "Explain black holes for curious high-school students" --target-minutes 10.5
```

Outputs are written under `outputs/<run_id>/`.

On GitHub Actions, download the finished video from the artifact named
`final-video-ready`. The full logs, generated scene code, voiceover text, and
debug files are uploaded separately as `manim-video-studio-output`.

## Accuracy note

Local LLMs can still hallucinate. The pipeline includes critic and fact-checker roles, but the
best way to reduce hallucination is to provide a trusted research file:

```bash
./run.sh "Quantum tunneling" --research-file examples/sample_research_notes.md
```

## Featured Topic

The recommended ready-to-render topic is:

```text
Did James Webb Really Find Signs of Life? The K2-18 b Debate Explained
```

Why this topic: it has a strong public hook, works beautifully with Manim diagrams
of transits and spectra, and can stay scientifically honest by explaining both the
claim and the skepticism.

Run it in English:

```bash
./run.sh "Did James Webb Really Find Signs of Life? The K2-18 b Debate Explained" \
  --research-file examples/k2_18b_research_notes.md \
  --target-minutes 10.5
```

## Voice note

The prompts ask for a calm British science-narrator style. They do not clone or impersonate
Brian Cox or any other real person's voice.
