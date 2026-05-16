"""Optimization strategies for PromptForge."""

from __future__ import annotations

from typing import List

from .analyzers import PromptAnalysis


def build_strategy_notes(analysis: PromptAnalysis, mode: str, target_ai: str) -> List[str]:
    notes = []
    if analysis.ambiguities:
        notes.append("Resolve ambiguity with explicit, measurable instructions.")
    if analysis.missing_context:
        notes.append("Add inferred missing context and placeholders for user confirmation.")
    if mode == "DETAIL":
        notes.append("Use deeper task decomposition and a stronger role definition.")
        notes.append("Include clarification prompts when the task is underspecified.")
    else:
        notes.append("Keep the prompt concise and immediately usable.")
    if target_ai == "Claude":
        notes.append("Favor reasoning framework language and calm, high-context phrasing.")
    elif target_ai == "Gemini":
        notes.append("Allow comparative or creative alternatives where useful.")
    elif target_ai == "ChatGPT":
        notes.append("Prefer crisp sections and direct instructions.")
    return notes


def build_techniques(mode: str, analysis: PromptAnalysis) -> List[str]:
    techniques = ["Role prompting", "Context layering", "Output specification", "Constraint optimization"]
    if mode == "DETAIL":
        techniques.extend(["Task decomposition", "Multi-perspective prompting", "Few-shot prompting placeholder"])
    if analysis.ambiguities:
        techniques.append("Clarification prompting")
    return list(dict.fromkeys(techniques))
