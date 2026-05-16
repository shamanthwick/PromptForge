"""Optional OpenAI-backed optimization with retry and graceful fallback."""

from __future__ import annotations

import os
from typing import Optional

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from .analyzers import PromptAnalysis
from .prompts import PROMPTFORGE_SYSTEM_PROMPT


def optimize_with_openai(
    prompt: str,
    target_ai: str,
    mode: str,
    tone: str,
    analysis: PromptAnalysis,
) -> Optional[str]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    client = OpenAI(api_key=api_key)
    return _call_openai(client, model, prompt, target_ai, mode, tone, analysis)


@retry(wait=wait_exponential(min=1, max=8), stop=stop_after_attempt(3))
def _call_openai(client: OpenAI, model: str, prompt: str, target_ai: str, mode: str, tone: str, analysis: PromptAnalysis) -> str:
    response = client.responses.create(
        model=model,
        input=[
            {
                "role": "system",
                "content": PROMPTFORGE_SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": (
                    f"Target AI: {target_ai}\n"
                    f"Mode: {mode}\n"
                    f"Tone: {tone}\n"
                    f"Intent: {analysis.intent}\n"
                    f"Prompt: {prompt}\n"
                    "Return only the optimized prompt."
                ),
            },
        ],
    )
    return response.output_text.strip()
