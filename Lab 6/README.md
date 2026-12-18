# Smart University Assistant

AI-powered assistant for a (fictional) university. Students ask questions and get answers grounded in university documents (RAG); the assistant can also call tools to analyze student marks. Token usage and estimated cost are tracked.

## Features
| Requirement | Where |
|---|---|
| Student questions (Chat Completion API) | `src/assistant.py` |
| Document search (RAG) | `src/rag.py`, `docs/` |
| Student data analysis (averages + grades) | `src/analysis.py`, `data/students.csv` |
| Token / cost tracking | `src/tracker.py` |
| AI tools (tool calling) | `src/tools.py` |

## Setup
```bash
pip install -r requirements.txt
cp .env.example .env      # add your GROQ_API_KEY (never commit .env)
python app.py             # chat (uses the API if a key is set, else offline MOCK mode)
python app.py --mock      # force offline mock mode (free, no key)
python app.py --report    # marks analysis report
python -m pytest -q       # run tests
```
In chat: type `usage` to see tokens/cost, `exit` to quit.

## Example
```
You: How much does a transcript cost?
Assistant: (From registration_procedures.md) ... The fee is 50 EGP per copy.
You: Did S1001 pass?
Assistant: Pass status: {"name": "Omar Said", "average": 62.25, "passed": false, ...}
```

## Rules used
- Grades: A 90+, B 80+, C 70+, D 60+, F below 60 (average of 4 subjects).
- A student **passes only if every course is >= 60** (per exam regulations), so a student can have a D average and still fail.
- Default prices ($0.15 in / $0.60 out per 1M tokens) are Groq's list price for openai/gpt-oss-120b at time of writing; check groq.com/pricing.

## Security
All student data is fictional. API keys are read from environment variables only; `.env` is in `.gitignore`.

See `DOCUMENTATION.md`, `SAMPLE_QA.md`, `TEST_RESULTS.md`.
