"""The assistant: RAG + tool calling + usage tracking.

Uses the Groq Chat Completions API when GROQ_API_KEY is set; otherwise a
rule-based offline MOCK mode runs so the whole app can be tested for free.
"""
import json
import re

import config
from rag import Retriever
from tools import TOOL_SCHEMAS, run_tool
from tracker import UsageTracker

SYSTEM_PROMPT = (
    "You are the Smart University Assistant. Answer student questions using ONLY the "
    "university documents provided in <context>. If the answer is not in the context, say you "
    "don't know and suggest contacting the Student Affairs Office. For questions about a "
    "student's marks, average, grade or pass status, call the provided tools. "
    "Be concise and mention the source document name."
)


# Convert tool schemas to the OpenAI/Groq function-calling format.
OPENAI_TOOLS = [{"type": "function",
                 "function": {"name": t["name"], "description": t["description"],
                              "parameters": t["input_schema"]}} for t in TOOL_SCHEMAS]


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


class Assistant:
    def __init__(self, use_mock: bool | None = None):
        self.retriever = Retriever(config.DOCS_DIR)
        self.tracker = UsageTracker()
        self.mock = (not config.API_KEY) if use_mock is None else use_mock
        self.client = None
        if not self.mock:
            from groq import Groq
            self.client = Groq(api_key=config.API_KEY)

    def ask(self, question: str) -> str:
        return self._ask_mock(question) if self.mock else self._ask_api(question)

    # ---------- real API (Groq, OpenAI-compatible chat completions) ----------
    def _ask_api(self, question: str) -> str:
        hits = self.retriever.search(question, config.TOP_K)
        context = "\n\n".join(h["text"] for h in hits) or "(no relevant documents found)"
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"<context>\n{context}\n</context>\n\nQuestion: {question}"},
        ]
        for _ in range(5):  # tool-calling loop
            resp = self.client.chat.completions.create(
                model=config.MODEL, messages=messages, tools=OPENAI_TOOLS,
                tool_choice="auto", max_tokens=500, temperature=0.2)
            self.tracker.add(resp.usage.prompt_tokens, resp.usage.completion_tokens)
            msg = resp.choices[0].message
            if not msg.tool_calls:
                return (msg.content or "").strip()
            messages.append({"role": "assistant", "content": msg.content or "",
                             "tool_calls": [{"id": c.id, "type": "function",
                                             "function": {"name": c.function.name,
                                                          "arguments": c.function.arguments}}
                                            for c in msg.tool_calls]})
            for c in msg.tool_calls:
                try:
                    args = json.loads(c.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}
                messages.append({"role": "tool", "tool_call_id": c.id,
                                 "content": json.dumps(run_tool(c.function.name, args))})
        return "Sorry, I could not complete the request."

    # ---------- offline mock ----------
    def _ask_mock(self, question: str) -> str:
        q = question.lower()
        sid = re.search(r"\bs\d{4}\b", q)
        answer = None
        if "summary" in q or "class average" in q or "how many students" in q:
            answer = f"Class summary: {json.dumps(run_tool('get_class_summary', {}))}"
        elif sid and any(w in q for w in ("pass", "fail")):
            answer = f"Pass status: {json.dumps(run_tool('check_pass_status', {'student': sid.group()}))}"
        elif sid and any(w in q for w in ("average", "grade", "marks")):
            answer = f"Student result: {json.dumps(run_tool('get_student_average', {'student': sid.group()}))}"
        if answer is None:
            hits = self.retriever.search(question, 1)
            answer = (f"(From {hits[0]['source']}) {hits[0]['text'].replace("## ", "")[:400]}" if hits
                      else "I don't know. Please contact the Student Affairs Office.")
        self.tracker.add(estimate_tokens(SYSTEM_PROMPT + question), estimate_tokens(answer))
        return answer
