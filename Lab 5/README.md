# Course Notes Assistant (RAG)

A small command-line assistant that answers student questions from course notes
(OOP, SQL, ASP.NET Core, Angular, course policies). It retrieves the most relevant
sections from `docs/` and asks an LLM to answer **only** from them, with sources.
All documents are synthetic sample notes written for this lab.

## Setup (Windows)
1. Install Python 3.11+ and open a terminal in this folder.
2. `pip install -r requirements.txt`
3. Get a free key from https://console.groq.com/keys and set it in the same terminal:
   - CMD: `set GROQ_API_KEY=your_key`
   - PowerShell: `$env:GROQ_API_KEY="your_key"`

Never commit your key. `.env` is in `.gitignore` and `.env.example` shows the format.

## Run
```
python rag_assistant.py                                  # interactive chat
python rag_assistant.py --ask "What is Scoped in DI?"    # one question
python rag_assistant.py --ask "..." --retrieve-only      # no API key needed
python run_tests.py                                      # sample queries -> TEST_RESULTS.md
```

## Files
- `rag_assistant.py`: the application
- `docs/`: the knowledge base (5 markdown files)
- `run_tests.py`: runs the sample queries and saves `TEST_RESULTS.md`
- `TECHNICAL_DOC.md`: purpose, architecture, technical decisions
- `TESTING.md`: test queries, observations and limitations
