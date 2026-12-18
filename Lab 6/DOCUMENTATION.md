# Documentation

## Idea
Administration spends time answering repeated questions. The assistant answers them from official documents and analyzes marks, so staff and students get fast, consistent answers.

## Architecture
```
Question -> Retriever (TF-IDF over doc sections) -> top 3 chunks
         -> LLM (system prompt + context + tool schemas)
              -> tool_use? -> run_tool() -> result back to LLM (loop, max 5)
         -> Answer; UsageTracker records input/output tokens and cost
CSV -> analysis.py (averages, grades, summary) -> tools.py
```
- **RAG:** each `## section` of `docs/*.md` is a chunk; scored with TF-IDF and light plural stemming. Pure Python, no vector database.
- **Tool calling:** `get_student_average`, `check_pass_status`, `get_class_summary`.
- **Tracking:** reads `usage.prompt_tokens/completion_tokens` from each API response; cost = tokens x price per million.
- **Mock mode:** with no API key, rules route questions to tools/RAG and tokens are estimated (chars/4), so everything is testable offline.

## Tools used
Python 3, Groq Chat Completions API (`groq` SDK, model `openai/gpt-oss-120b`), pytest, an AI coding agent (Claude Code) to write and review the code.

## Limitations
- The live Groq API path was **not executed during development** (no key available); it was tested only with a simulated client. Run it once with your key. Test it with your key before submission.
- Keyword retrieval can miss paraphrases (e.g. "fee" vs "cost" synonyms); embeddings would improve it.
- Mock mode returns raw document text/JSON, not natural-language answers.
- Mock token counts are estimates. Prices are configurable estimates.
- English only; no authentication, so any user can query any student ID (fine for fictional data, not for production).
- Small CSV (30 students, 4 subjects, equal weights).
