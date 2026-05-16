"""Streamlit UI for PromptForge Prompt Optimizer."""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

import streamlit as st

from database.storage import load_history, load_templates, save_result, save_template
from optimizer.engine import optimize_prompt
from optimizer.templates import BUILT_IN_TEMPLATES
from ui.exporters import export_pdf, render_markdown


def main() -> None:
    st.set_page_config(page_title="PromptForge Prompt Optimizer", page_icon="✨", layout="wide")
    _inject_styles()
    st.markdown(
        """
        <div class="hero">
          <div class="hero-kicker">PromptForge Prompt Optimizer</div>
          <h1>Transform rough prompts into precise AI instructions.</h1>
          <p>Analyze, score, optimize, and compare prompts across ChatGPT, Claude, Gemini, and more.</p>
          <div class="hero-credit">Created by SHAMANTH R</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([1.08, 0.92], gap="large")
    with col1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        if "prompt_text" not in st.session_state:
            st.session_state.prompt_text = ""
        if "selected_template" not in st.session_state:
            st.session_state.selected_template = "None"
        template_options = ["None"] + [f"Built-in: {t.name}" for t in BUILT_IN_TEMPLATES] + [f"Saved: {t['name']}" for t in load_templates()]
        selected_template = st.selectbox("Templates", template_options, key="selected_template")
        prompt = st.text_area("Prompt input", height=240, placeholder="Paste a rough prompt here...", key="prompt_text")
        control1, control2 = st.columns(2)
        with control1:
            if "target_ai" not in st.session_state:
                st.session_state.target_ai = "ChatGPT"
            if "tone" not in st.session_state:
                st.session_state.tone = "Professional"
            target_ai = st.selectbox("Target AI", ["ChatGPT", "Claude", "Gemini", "Other"], key="target_ai")
            tone = st.selectbox("Tone selector", ["Professional", "Concise", "Creative", "Direct"], key="tone")
        with control2:
            if "mode" not in st.session_state:
                st.session_state.mode = "BASIC"
            if "comparison_mode" not in st.session_state:
                st.session_state.comparison_mode = "Quick compare"
            mode = st.selectbox("Optimization mode", ["BASIC", "DETAIL"], key="mode")
            comparison_mode = st.selectbox("Comparison depth", ["Quick compare", "Full compare"], key="comparison_mode")
        template_controls = st.columns(2)
        with template_controls[0]:
            apply_template = st.button("Apply template", use_container_width=True)
        with template_controls[1]:
            save_current_template = st.button("Save as template", use_container_width=True)
        optimize = st.button("Optimize prompt", type="primary", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    if "result" not in st.session_state:
        st.session_state.result = None

    with col2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Output")
        if st.session_state.result:
            _render_result(st.session_state.result, comparison_mode)
        else:
            st.info("Your optimized prompt will appear here.")
        st.markdown("</div>", unsafe_allow_html=True)

    if optimize:
        prompt = st.session_state.prompt_text
        if not prompt.strip():
            st.error("Please enter a prompt first.")
            return
        with st.spinner("Optimizing prompt..."):
            result = optimize_prompt(prompt, target_ai, mode, tone)
            payload = result.__dict__
            payload["tone"] = tone
            save_result(payload)
            st.session_state.result = payload
            st.rerun()

    if apply_template and selected_template != "None":
        template_prompt, template_target, template_mode, template_tone = _resolve_template(selected_template)
        st.session_state.prompt_text = template_prompt
        st.session_state.selected_template = selected_template
        st.session_state.target_ai = template_target
        st.session_state.mode = template_mode
        st.session_state.tone = template_tone
        st.rerun()

    if save_current_template:
        template_name = f"Custom Template {datetime.utcnow().strftime('%Y%m%d-%H%M%S')}"
        save_template(
            {
                "name": template_name,
                "target_ai": target_ai,
                "mode": mode,
                "tone": tone,
                "template_prompt": st.session_state.prompt_text.strip(),
                "created_at": datetime.utcnow().isoformat(timespec="seconds") + "Z",
            }
        )
        st.success(f"Saved template: {template_name}")

    st.divider()
    _render_history()
    _render_templates()


def _render_result(result: dict, comparison_mode: str) -> None:
    metrics = st.columns(3)
    metrics[0].metric("Prompt score", f"{result['prompt_score']}/100")
    metrics[1].metric("Grade", result["prompt_grade"])
    metrics[2].metric("Variants", len(result.get("model_comparisons", [])))

    st.markdown("### Your Optimized Prompt")
    st.code(result["optimized_prompt"], language="text")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Copy output", use_container_width=True):
            st.session_state.clipboard_text = result["optimized_prompt"]
            st.success("Copy the text from the output block.")
    with c2:
        md = render_markdown(result)
        st.download_button("Export markdown", md, file_name="promptforge-optimized-prompt.md", use_container_width=True)
    pdf_path = export_pdf(result, Path(os.getenv("PROMPTFORGE_EXPORT_DIR", "exports")) / "promptforge-optimized-prompt.pdf")
    with open(pdf_path, "rb") as f:
        st.download_button("Export PDF", f, file_name="promptforge-optimized-prompt.pdf", use_container_width=True)
    st.markdown("### What Changed")
    for item in result["key_improvements"]:
        st.write(f"- {item}")
    st.markdown("### Techniques Applied")
    for item in result["techniques_used"]:
        st.write(f"- {item}")
    st.markdown("### Analysis")
    st.json(result["analysis"])
    if comparison_mode == "Full compare":
        st.markdown("### Multi-Model Comparison")
        for variant in result.get("model_comparisons", []):
            with st.expander(f"{variant['target_ai']} · {variant['summary']}"):
                st.code(variant["optimized_prompt"], language="text")
    if result["implementation_tips"]:
        st.markdown("### Pro Tip")
        st.write(result["implementation_tips"][0])


def _render_history() -> None:
    st.subheader("Prompt History")
    rows = load_history(10)
    if not rows:
        st.caption("No history yet.")
        return
    for row in rows:
        with st.expander(f"{row['created_at']} · {row['target_ai']} · {row['mode']}"):
            st.write(row["original_prompt"])
            st.code(row["optimized_prompt"], language="text")


def _render_templates() -> None:
    st.subheader("Saved Templates")
    templates = load_templates()
    if not templates:
        st.caption("No saved templates yet.")
        return
    for template in templates:
        with st.expander(f"{template['name']} · {template['target_ai']} · {template['mode']}"):
            st.write(template["template_prompt"])


def _resolve_template(selection: str) -> tuple[str, str, str, str]:
    if selection.startswith("Built-in: "):
        name = selection.replace("Built-in: ", "", 1)
        template = next((t for t in BUILT_IN_TEMPLATES if t.name == name), None)
        if template:
            return template.prompt, template.target_ai, template.mode, template.tone
    if selection.startswith("Saved: "):
        name = selection.replace("Saved: ", "", 1)
        template = next((t for t in load_templates() if t["name"] == name), None)
        if template:
            return template["template_prompt"], template["target_ai"], template["mode"], template["tone"]
    return "", "ChatGPT", "BASIC", "Professional"


def _inject_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            --bg: #070b14;
            --bg-elevated: rgba(15, 23, 42, 0.82);
            --border: rgba(148, 163, 184, 0.16);
            --text: #e5e7eb;
            --muted: #94a3b8;
            --accent: #7c8cff;
            --accent-2: #34d399;
        }
        .stApp {
            background:
                radial-gradient(circle at 20% 15%, rgba(124, 140, 255, 0.18), transparent 26%),
                radial-gradient(circle at 80% 10%, rgba(52, 211, 153, 0.12), transparent 22%),
                linear-gradient(180deg, #050814 0%, #0b1120 52%, #050814 100%);
            color: var(--text);
        }
        .block-container { padding-top: 1.6rem; padding-bottom: 2.2rem; max-width: 1250px; }
        .hero {
            padding: 1.25rem 1.4rem 1.35rem;
            margin-bottom: 1rem;
            border: 1px solid var(--border);
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.9), rgba(15, 23, 42, 0.55));
            border-radius: 22px;
            box-shadow: 0 24px 80px rgba(0, 0, 0, 0.32);
        }
        .hero-kicker {
            color: var(--accent-2);
            text-transform: uppercase;
            letter-spacing: 0.18em;
            font-size: 0.74rem;
            margin-bottom: 0.55rem;
        }
        .hero h1 {
            margin: 0;
            font-size: 2.25rem;
            line-height: 1.05;
            color: var(--text);
        }
        .hero p {
            margin: 0.75rem 0 0;
            color: var(--muted);
            max-width: 62ch;
        }
        .hero-credit {
            margin-top: 0.85rem;
            color: #cbd5e1;
            font-size: 0.82rem;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }
        .panel {
            padding: 1rem;
            border: 1px solid var(--border);
            border-radius: 20px;
            background: var(--bg-elevated);
            box-shadow: 0 18px 60px rgba(0, 0, 0, 0.22);
        }
        .stMarkdown, .stCaption, .stSubheader, .stTextInput, .stTextArea, .stSelectbox { color: var(--text); }
        .stMetric {
            background: rgba(15, 23, 42, 0.72);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 0.5rem 0.75rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
