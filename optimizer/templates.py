"""Built-in prompt templates."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class PromptTemplate:
    name: str
    target_ai: str
    mode: str
    tone: str
    prompt: str


BUILT_IN_TEMPLATES: List[PromptTemplate] = [
    PromptTemplate(
        name="Marketing Brief",
        target_ai="ChatGPT",
        mode="DETAIL",
        tone="Professional",
        prompt="Create a high-converting marketing brief for a new product launch. Include audience, offer, key messages, channels, and success metrics.",
    ),
    PromptTemplate(
        name="Research Summary",
        target_ai="Claude",
        mode="DETAIL",
        tone="Concise",
        prompt="Summarize this research topic with key findings, risks, open questions, and a structured recommendation section.",
    ),
    PromptTemplate(
        name="Creative Brainstorm",
        target_ai="Gemini",
        mode="DETAIL",
        tone="Creative",
        prompt="Brainstorm 15 original ideas for this concept. Include multiple categories, surprising angles, and a short comparison of the best options.",
    ),
    PromptTemplate(
        name="General Task",
        target_ai="Other",
        mode="BASIC",
        tone="Direct",
        prompt="Turn this rough idea into a clear, actionable prompt with explicit instructions and a clean output format.",
    ),
]
