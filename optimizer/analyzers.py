"""Prompt analysis helpers."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List


@dataclass
class PromptAnalysis:
    intent: str
    entities: List[str] = field(default_factory=list)
    constraints: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)
    missing_context: List[str] = field(default_factory=list)
    ambiguities: List[str] = field(default_factory=list)
    structure_issues: List[str] = field(default_factory=list)
    completeness_score: int = 0
    prompt_score: int = 0
    prompt_grade: str = "C"


_ENTITY_PATTERNS = [
    r"\b[A-Z][a-zA-Z0-9_+-]{2,}\b",
    r"\b\d+(?:\.\d+)?\b",
]


def _split_phrases(text: str) -> List[str]:
    return [p.strip() for p in re.split(r"[,\n;]| and | with ", text) if p.strip()]


def analyze_prompt(prompt: str) -> PromptAnalysis:
    normalized = prompt.strip()
    lower = normalized.lower()

    intent = _infer_intent(lower, normalized)
    entities = _extract_entities(normalized)
    constraints = _extract_constraints(lower, normalized)
    outputs = _extract_outputs(lower, normalized)
    missing_context = _infer_missing_context(lower, normalized)
    ambiguities = _detect_ambiguity(lower, normalized)
    structure_issues = _detect_structure_issues(normalized)
    completeness_score = _score_completeness(constraints, outputs, missing_context, ambiguities, structure_issues)
    prompt_score = _score_prompt(constraints, outputs, missing_context, ambiguities, structure_issues, entities)

    return PromptAnalysis(
        intent=intent,
        entities=entities,
        constraints=constraints,
        outputs=outputs,
        missing_context=missing_context,
        ambiguities=ambiguities,
        structure_issues=structure_issues,
        completeness_score=completeness_score,
        prompt_score=prompt_score,
        prompt_grade=_score_to_grade(prompt_score),
    )


def _infer_intent(lower: str, original: str) -> str:
    if any(word in lower for word in ["write", "create", "build", "generate"]):
        return "Generate content or an artifact"
    if any(word in lower for word in ["analyze", "review", "diagnose"]):
        return "Analyze and explain"
    if any(word in lower for word in ["plan", "strategy", "optimize"]):
        return "Plan or optimize an approach"
    return original[:120] or "General assistance"


def _extract_entities(text: str) -> List[str]:
    found = []
    for pattern in _ENTITY_PATTERNS:
        found.extend(re.findall(pattern, text))
    return list(dict.fromkeys(found))[:8]


def _extract_constraints(lower: str, original: str) -> List[str]:
    items = []
    for keyword in ["must", "should", "avoid", "no ", "without", "include", "limit", "only"]:
        if keyword in lower:
            items.extend(_split_phrases(original))
            break
    return items[:6]


def _extract_outputs(lower: str, original: str) -> List[str]:
    outputs = []
    for marker in ["output", "format", "return", "deliver", "provide"]:
        if marker in lower:
            outputs.extend(_split_phrases(original))
            break
    return outputs[:6]


def _infer_missing_context(lower: str, original: str) -> List[str]:
    missing = []
    if len(original.split()) < 12:
        missing.append("Desired depth and scope")
    if not any(k in lower for k in ["audience", "tone", "style"]):
        missing.append("Audience or tone")
    if not any(k in lower for k in ["example", "sample", "format"]):
        missing.append("Example output format")
    return missing


def _detect_ambiguity(lower: str, original: str) -> List[str]:
    issues = []
    ambiguous_terms = ["things", "stuff", "good", "best", "better", "optimize", "improve", "nice"]
    if any(term in lower for term in ambiguous_terms):
        issues.append("Uses vague or subjective language")
    if len(original.split()) < 8:
        issues.append("Too brief to infer reliable specifics")
    return issues


def _detect_structure_issues(original: str) -> List[str]:
    issues = []
    if "\n" not in original and len(original.split(".")) < 2:
        issues.append("Single-block input with limited structure")
    if not any(ch in original for ch in [":", "-", "•"]):
        issues.append("Could benefit from headings or bullets")
    return issues


def _score_completeness(constraints: List[str], outputs: List[str], missing: List[str], ambiguities: List[str], structure: List[str]) -> int:
    score = 100
    score -= len(missing) * 12
    score -= len(ambiguities) * 10
    score -= len(structure) * 5
    score += len(constraints) * 2
    score += len(outputs) * 2
    return max(0, min(100, score))


def _score_prompt(constraints: List[str], outputs: List[str], missing: List[str], ambiguities: List[str], structure: List[str], entities: List[str]) -> int:
    score = 55
    score += min(15, len(entities) * 2)
    score += min(10, len(constraints) * 3)
    score += min(10, len(outputs) * 3)
    score -= len(missing) * 9
    score -= len(ambiguities) * 8
    score -= len(structure) * 4
    return max(0, min(100, score))


def _score_to_grade(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    if score >= 45:
        return "D"
    return "E"
