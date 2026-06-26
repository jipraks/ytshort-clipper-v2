"""AI highlight detection from a transcript via OpenAI-compatible API."""

import json
import re
from typing import Any, Callable

from .helpers import debug_log
from .prompts import DEFAULT_HIGHLIGHT_PROMPT
from .srt_parser import parse_timestamp

LogFn = Callable[[str], None]


def find_highlights(
    transcript: str,
    video_info: dict[str, Any],
    num_clips: int,
    api_key: str,
    base_url: str,
    model: str,
    system_prompt: str | None = None,
    temperature: float = 1.0,
    log: LogFn | None = None,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Call the AI model and return (highlights, token_usage).

    Each highlight has: start_time, end_time, title, description,
    virality_score, hook_text, duration_seconds.
    """
    log = log or debug_log
    system_prompt = system_prompt or DEFAULT_HIGHLIGHT_PROMPT

    # Request a few extra clips so we can drop invalid-duration ones
    request_clips = num_clips + 3

    video_context = ""
    if video_info:
        video_context = (
            "INFO VIDEO:\n"
            f"- Judul: {video_info.get('title', 'Unknown')}\n"
            f"- Channel: {video_info.get('channel', 'Unknown')}\n"
            f"- Deskripsi: {(video_info.get('description', '') or '')[:500]}"
        )

    prompt = system_prompt.replace("{num_clips}", str(request_clips))
    prompt = prompt.replace("{video_context}", video_context)
    prompt = prompt.replace("{transcript}", transcript)

    from openai import OpenAI

    client = OpenAI(
        api_key=api_key,
        base_url=base_url,
        timeout=180.0,
        max_retries=4,
    )
    log(f"Finding highlights using {model} at {base_url}")

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
        )
    except Exception as e:
        msg = str(e)
        log(f"AI request failed: {msg[:300]}")
        if "500" in msg or "InternalServerError" in msg or "Connection error" in msg:
            raise RuntimeError(
                "The AI provider returned a server error (HTTP 500) while processing "
                f"model '{model}'.\n\n"
                "This is an upstream/provider issue, not a problem with your input. "
                "The proxy could not reach the model (no fallback configured).\n\n"
                "Try:\n"
                "1. Retry in a moment\n"
                "2. Switch to a different model in AI Models settings\n"
                "3. Use a shorter video (this transcript was large)\n\n"
                f"Raw error: {msg}"
            )
        raise RuntimeError(f"AI request failed: {msg}")

    if not response or not getattr(response, "choices", None):
        raise RuntimeError(
            "API response missing 'choices'. Check your provider is OpenAI-compatible, "
            "the API key is valid, and the model name is supported."
        )

    message = response.choices[0].message
    if not message or not message.content:
        raise RuntimeError(
            "API returned empty content. The model may have refused the request "
            "or your quota is exceeded."
        )

    usage = getattr(response, "usage", None)
    token_usage = {
        "prompt_tokens": getattr(usage, "prompt_tokens", 0) if usage else 0,
        "completion_tokens": getattr(usage, "completion_tokens", 0) if usage else 0,
    }

    result = message.content.strip()
    if result.startswith("```"):
        result = re.sub(r"```json?\n?", "", result)
        result = re.sub(r"```\n?", "", result)

    try:
        raw_highlights = json.loads(result)
    except json.JSONDecodeError as e:
        log(f"JSON parse error: {e}")
        raise RuntimeError(f"Failed to parse AI response as JSON: {e}")

    valid = _validate_highlights(raw_highlights, num_clips, log)
    return valid, token_usage


def _validate_highlights(
    highlights: list[dict[str, Any]],
    num_clips: int,
    log: LogFn,
) -> list[dict[str, Any]]:
    valid: list[dict[str, Any]] = []

    for h in highlights:
        if "reason" in h and "description" not in h:
            h["description"] = h.pop("reason")

        try:
            duration = parse_timestamp(h["end_time"]) - parse_timestamp(h["start_time"])
        except (KeyError, ValueError, IndexError):
            log(f"Skipping highlight with invalid timestamps: {h.get('title', 'Unknown')}")
            continue

        h["duration_seconds"] = round(duration, 1)

        if "virality_score" not in h:
            h["virality_score"] = 5
        if "description" not in h:
            h["description"] = h.get("title", "No description")

        if 58 <= duration <= 120:
            valid.append(h)
            log(f"OK {h.get('title', 'Untitled')} ({duration:.0f}s) [score {h['virality_score']}/10]")
        else:
            log(f"Skip {h.get('title', 'Untitled')} ({duration:.0f}s) - outside 58-120s")

        if len(valid) >= num_clips:
            break

    return valid[:num_clips]
