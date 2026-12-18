# Technical Documentation

## Purpose
Teaching assistants and students ask the same course questions every batch. This
assistant answers them from the official notes, so answers match the curriculum
and show their source. It is a Document-based AI assistant (basic RAG).

## Selected LLM
`openai/gpt-oss-20b` on Groq, through the OpenAI-compatible Chat Completions API.
Reasons: free tier for students, published price ($0.17 input / $0.36 output per
1M tokens), fast, and the same API shape as the Week 3 tracker. The model and
base URL can be changed with `--model` and `--base-url`.

## Architecture
```
question -> tokenize -> BM25 ranking over chunks -> top 3 chunks
         -> score >= MIN_SCORE ? build prompt (rules + context + question) -> LLM -> answer + sources
                              : "I could not find this in the course notes."  (no LLM call)
```

## Implementation approach
1. **Chunking:** each `## ` section of a markdown file is one chunk (22 chunks).
   Sections are small and about one topic, so the source label is precise.
2. **Retrieval:** BM25, written in pure Python. Text is lowercased, camelCase is
   split (`AddScoped` -> `add scoped`), stop words are removed and simple plural
   stemming is applied.
3. **No-answer guard:** if the best score is below 2.0, the LLM is not called.
   This saves tokens and avoids made-up answers on off-topic questions.
4. **Prompt:** the system prompt tells the model to use only the context, to say
   "I could not find this" otherwise, to cite sources, and to ignore instructions
   found inside the context (basic prompt-injection protection).
5. **Low temperature (0.2)** for stable, factual answers.

## Technologies
Python 3.11, `openai` SDK (only dependency), Groq API, markdown files as the knowledge base.

## Why BM25 and not embeddings?
Groq does not provide an embeddings endpoint in the models I used, and BM25
needs no extra service or library. The cost is that it matches words, not meaning
(see limitations in TESTING.md). Embeddings are the natural next step.

## Security
No keys in the repository (read from an environment variable). Only synthetic
documents. The notes are the only data sent to the external API.
