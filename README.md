# DeepSesh

**AI-powered pair programming session tracker** — capture decisions, generate summaries, build a searchable knowledge base from your coding sessions.

## What it does

- **Log coding sessions** with a start/end timestamp
- **Capture events** in real-time: decisions, code snippets, blockers, breakthroughs
- **AI-powered summaries** via OpenRouter free models
- **Searchable history** — past sessions, decisions, and tags
- **Team knowledge base** — sessions become institutional memory

## How to Run (from zero)

### Prerequisites
- Python 3.9+
- `pip`

### Setup

```bash
git clone https://github.com/sundaiclaw/deepsesh.git
cd deepsesh
pip install -r requirements.txt
```

### Run locally

```bash
export OPENROUTER_API_KEY=your_key_here
export OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
export OPENROUTER_MODEL=anthropic/claude-3-haiku
python app.py
```

Then open [http://localhost:8080](http://localhost:8080)

## Limitations / Known Gaps

- No authentication (single-user for now)
- SQLite not suitable for multi-instance production
- AI summaries depend on OpenRouter free model availability
- No export/import of session data yet

---

Build on Sundai Club on March 22, 2026  
Sundai Project: https://www.sundai.club/projects/deepsesh
