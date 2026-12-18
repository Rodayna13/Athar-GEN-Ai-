# Testing and Validation

Run `python run_tests.py` to execute the 10 queries below against the real LLM.
It saves answers, sources and token counts to `TEST_RESULTS.md`
(commit that file). `python run_tests.py --retrieve-only` checks retrieval without a key.

## Retrieval results (measured, top-ranked chunk)
| # | Query | Top chunk | Correct? |
|---|---|---|---|
| 1 | Abstract class vs interface | oop > Abstract class vs interface (11.46) | Yes |
| 2 | AddScoped instead of AddSingleton | aspnet-core > Dependency injection (10.14) | Yes |
| 3 | Create and apply an EF Core migration | aspnet-core > Entity Framework Core (15.22) | Yes |
| 4 | Order of middleware | aspnet-core > Middleware pipeline (9.87) | Yes |
| 5 | Two-way binding in Angular | angular > Data binding (9.14) | Yes |
| 6 | Assignment two days late | course-policies > Late submissions (9.33) | Yes |
| 7 | Explain polymorphism | course-policies > Use of AI tools (2.94) | **No**, the right chunk is 2nd (2.41) |
| 8 | Who won the world cup in 2022 | nothing retrieved | Yes, refused without calling the LLM |
| 9 | Penalty for plagiarism | nothing retrieved | Yes, refused without calling the LLM |
| 10 | Arabic: Scoped vs Singleton | aspnet-core > Dependency injection (7.08) | Yes, but only because "Scoped" and "Singleton" are English |

## Observations from testing
- **Bug found and fixed:** query 2 first returned `angular > Components` as the
  top result because `AddScoped` was one token. Splitting camelCase fixed it
  (top score went from 2.81 on the wrong chunk to 10.14 on the right one).
- Query 7 shows the keyword weakness: "explain" also appears in the AI policy
  section ("explain every line of their code"). The correct chunk is still in the
  top 3, so the LLM can answer, but ranking is not reliable.
- Out-of-scope questions are stopped before the LLM, which saves tokens.

## Limitations
- **Keyword matching only:** synonyms and paraphrases are missed. A pure Arabic
  question with no English technical words would return nothing, because the notes are in English.
- **Tiny knowledge base:** 5 files, 22 chunks, written for the demo.
- **Fixed threshold:** `MIN_SCORE = 2.0` was chosen from a few queries and may
  reject valid short questions or accept weak matches.
- **No conversation memory:** each question is answered independently.
- **Answer quality depends on the LLM**, which can still add outside details
  despite the prompt. Always compare answers against the cited source.
