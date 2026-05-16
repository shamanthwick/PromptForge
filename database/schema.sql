CREATE TABLE IF NOT EXISTS prompt_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    target_ai TEXT NOT NULL,
    mode TEXT NOT NULL,
    tone TEXT NOT NULL,
    original_prompt TEXT NOT NULL,
    optimized_prompt TEXT NOT NULL,
    key_improvements TEXT NOT NULL,
    techniques_used TEXT NOT NULL,
    analysis_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS prompt_templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    target_ai TEXT NOT NULL,
    mode TEXT NOT NULL,
    tone TEXT NOT NULL,
    template_prompt TEXT NOT NULL,
    created_at TEXT NOT NULL
);
