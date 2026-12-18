
import sys
from datetime import date

from rag_assistant import BM25, DEFAULT_BASE_URL, DEFAULT_MODEL, answer, load_chunks, make_client

TESTS = [
    ("What is the difference between an abstract class and an interface?", "Answer from oop.md"),
    ("When should I use AddScoped instead of AddSingleton?", "Answer from aspnet-core.md (lifetimes)"),
    ("How do I create and apply an EF Core migration?", "Both dotnet ef commands"),
    ("Does the order of middleware matter?", "Yes, with the UseAuthentication example"),
    ("How do I bind an input with two-way binding in Angular?", "[(ngModel)] and FormsModule"),
    ("What happens if I submit an assignment two days late?", "20 percent lost (10 percent per day)"),
    ("Explain polymorphism", "Short definition from oop.md"),
    ("Who won the world cup in 2022?", "Refuse: not in the notes"),
    ("What is the penalty for plagiarism?", "Refuse: policies do not cover it"),
    ("ما الفرق بين الـ Scoped و الـ Singleton؟", "Arabic question: tests the keyword-matching limit"),
]


def main():
    retrieve_only = "--retrieve-only" in sys.argv
    index = BM25(load_chunks())
    client = None if retrieve_only else make_client(DEFAULT_BASE_URL)
    lines = [f"# Test Results ({date.today()})",
             f"Mode: {'retrieval only' if retrieve_only else 'LLM ' + DEFAULT_MODEL}", ""]
    for i, (q, expected) in enumerate(TESTS, 1):
        lines += [f"## {i}. {q}", f"**Expected:** {expected}", ""]
        if retrieve_only:
            hits = index.search(q)
        else:
            try:
                r = answer(q, index, client, DEFAULT_MODEL)
            except Exception as exc:
                lines += [f"**Error:** {type(exc).__name__}: {exc}", ""]
                continue
            hits = r["hits"]
            lines += ["**Answer:**", "", r["text"], ""]
            if r["usage"]:
                lines.append(f"Tokens: in={r['usage'].prompt_tokens}, out={r['usage'].completion_tokens}")
            else:
                lines.append("LLM not called (retrieval score too low).")
            lines.append("")
        lines.append("**Retrieved:** " + (", ".join(f"{c.source} ({s:.2f})" for s, c in hits) or "nothing"))
        lines.append("")
        print(f"done {i}/{len(TESTS)}")
    open("TEST_RESULTS.md", "w", encoding="utf-8").write("\n".join(lines))
    print("Saved TEST_RESULTS.md")


if __name__ == "__main__":
    main()
