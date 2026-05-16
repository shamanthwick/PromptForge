"""Core optimization engine."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Dict, List, Optional

from .openai_client import optimize_with_openai

from .analyzers import PromptAnalysis, analyze_prompt
from .prompts import TARGET_FORMAT_GUIDANCE
from .strategies import build_strategy_notes, build_techniques


@dataclass
class OptimizationResult:
    original_prompt: str
    optimized_prompt: str
    key_improvements: List[str]
    techniques_used: List[str]
    implementation_tips: List[str]
    analysis: Dict[str, object]
    prompt_score: int
    prompt_grade: str
    target_ai: str
    mode: str
    created_at: str
    model_comparisons: List[Dict[str, str]]


def optimize_prompt(prompt: str, target_ai: str, mode: str, tone: str = "Professional") -> OptimizationResult:
    analysis = analyze_prompt(prompt)
    api_result = optimize_with_openai(prompt, target_ai, mode, tone, analysis)
    optimized = api_result or _compose_prompt(prompt, analysis, target_ai, mode, tone)
    key_improvements = _build_key_improvements(analysis, target_ai, mode)
    techniques = build_techniques(mode, analysis)
    tips = _build_tips(target_ai, mode, analysis)
    comparisons = build_model_comparisons(prompt, mode, tone, analysis)
    return OptimizationResult(
        original_prompt=prompt,
        optimized_prompt=optimized,
        key_improvements=key_improvements,
        techniques_used=techniques,
        implementation_tips=tips,
        analysis=asdict(analysis),
        prompt_score=analysis.prompt_score,
        prompt_grade=analysis.prompt_grade,
        target_ai=target_ai,
        mode=mode,
        created_at=datetime.utcnow().isoformat(timespec="seconds") + "Z",
        model_comparisons=comparisons,
    )


def _compose_prompt(prompt: str, analysis: PromptAnalysis, target_ai: str, mode: str, tone: str) -> str:
    style = TARGET_FORMAT_GUIDANCE.get(target_ai, TARGET_FORMAT_GUIDANCE["Other"])
    base_sections = [
        f"Role: You are an expert assistant optimized for {target_ai}.",
        f"Tone: {tone}.",
        f"Target style: {style}",
        f"Task: {prompt.strip()}",
    ]
    if analysis.constraints:
        base_sections.append("Constraints: " + "; ".join(analysis.constraints[:5]))
    if analysis.outputs:
        base_sections.append("Desired output: " + "; ".join(analysis.outputs[:5]))
    if analysis.missing_context and mode == "DETAIL":
        base_sections.append("Clarify or assume carefully: " + "; ".join(analysis.missing_context))
    if mode == "DETAIL":
        base_sections.extend([
            "Process: deconstruct the request, identify gaps, then produce the best possible response.",
            "Deliverables: optimized answer, concise rationale, and any needed assumptions.",
        ])
    else:
        base_sections.append("Respond with a polished, ready-to-use answer.")
    return "\n".join(f"- {section}" for section in base_sections)


def _build_key_improvements(analysis: PromptAnalysis, target_ai: str, mode: str) -> List[str]:
    improvements = [
        f"Customized the structure for {target_ai}.",
        f"Clarified the intent as: {analysis.intent}.",
    ]
    if analysis.missing_context:
        improvements.append("Added placeholders for missing context instead of leaving ambiguity unresolved.")
    if analysis.ambiguities:
        improvements.append("Replaced vague language with more operational instructions.")
    if mode == "DETAIL":
        improvements.append("Expanded the prompt into a deeper instruction hierarchy.")
    return improvements


def _build_tips(target_ai: str, mode: str, analysis: PromptAnalysis) -> List[str]:
    notes = build_strategy_notes(analysis, mode, target_ai)
    notes.append("Test the optimized prompt with a small sample before using it at scale.")
    return notes


def build_model_comparisons(prompt: str, mode: str, tone: str, analysis: PromptAnalysis) -> List[Dict[str, str]]:
    variants = {}
    for target_ai in ["ChatGPT", "Claude", "Gemini"]:
        variants[target_ai] = _compose_prompt(prompt, analysis, target_ai, mode, tone)
    return [
        {
            "target_ai": name,
            "optimized_prompt": text,
            "summary": _comparison_summary(name, analysis),
        }
        for name, text in variants.items()
    ]


def _comparison_summary(target_ai: str, analysis: PromptAnalysis) -> str:
    if target_ai == "Claude":
        return "More reasoning-oriented and context-heavy."
    if target_ai == "Gemini":
        return "More exploratory and comparison-friendly."
    return f"More structured and execution-focused with score {analysis.prompt_score}/100."
