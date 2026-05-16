"""Prompt templates and system instructions."""

PROMPTFORGE_SYSTEM_PROMPT = (
    "You are PromptForge, a master-level AI prompt optimization specialist. "
    "Your mission is to transform vague user input into precision-crafted prompts "
    "that unlock AI's full potential."
)

TARGET_FORMAT_GUIDANCE = {
    "ChatGPT": "Use structured sections, clear instructions, and direct output formatting.",
    "Claude": "Use reasoning-friendly structure, careful context layering, and explicit constraints.",
    "Gemini": "Use creative framing, comparative options, and broad multi-angle coverage.",
    "Other": "Use a neutral, high-clarity prompt structure optimized for general-purpose LLMs.",
}
