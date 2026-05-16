"""Export helpers for optimized prompts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def render_markdown(result: Dict[str, Any]) -> str:
    return "\n".join([
        "# PromptForge Prompt Optimizer Export",
        "",
        f"## Target AI: {result['target_ai']}",
        f"## Mode: {result['mode']}",
        "",
        "### Optimized Prompt",
        "```text",
        result["optimized_prompt"],
        "```",
        "",
        "### Key Improvements",
        *[f"- {item}" for item in result["key_improvements"]],
        "",
        "### Techniques Used",
        *[f"- {item}" for item in result["techniques_used"]],
        "",
        "### Analysis",
        "```json",
        json.dumps(result["analysis"], indent=2),
        "```",
    ])


def export_pdf(result: Dict[str, Any], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(path), pagesize=letter)
    width, height = letter
    y = height - 48
    c.setFont("Helvetica-Bold", 16)
    c.drawString(40, y, "PromptForge Prompt Optimizer Export")
    y -= 24
    c.setFont("Helvetica", 10)
    lines = [
        f"Target AI: {result['target_ai']}",
        f"Mode: {result['mode']}",
        "Optimized Prompt:",
        result["optimized_prompt"],
        "Key Improvements:",
        *[f"- {item}" for item in result["key_improvements"]],
    ]
    for line in lines:
        for chunk in _wrap_line(line, 90):
            if y < 60:
                c.showPage()
                y = height - 48
                c.setFont("Helvetica", 10)
            c.drawString(40, y, chunk)
            y -= 14
    c.save()
    return path


def _wrap_line(text: str, width: int) -> list[str]:
    words = text.split()
    lines = []
    current = []
    for word in words:
        if sum(len(w) + 1 for w in current + [word]) > width:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    return lines or [""]
