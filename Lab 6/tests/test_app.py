import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import config
from analysis import load_students, summary, to_grade
from assistant import Assistant
from rag import Retriever
from tools import check_pass_status, get_student_average, run_tool
from tracker import UsageTracker


def test_grade_boundaries():
    assert [to_grade(x) for x in (95, 90, 89.9, 80, 70, 60, 59.9)] == ["A", "A", "B", "B", "C", "D", "F"]


def test_load_students_and_average():
    s = load_students(config.DATA_FILE)
    assert len(s) == 30
    first = s[0]
    assert first["average"] == round(sum(first["marks"].values()) / 4, 2)


def test_summary_counts():
    sm = summary(load_students(config.DATA_FILE))
    assert sm["passed"] + sm["failed"] == sm["students"]


def test_tool_by_id_and_name():
    assert get_student_average("S1001")["name"] == "Omar Said"
    assert get_student_average("omar said")["student_id"] == "S1001"


def test_tool_not_found():
    assert "error" in get_student_average("S9999")
    assert "error" in run_tool("nope", {})


def test_pass_requires_every_course():
    r = check_pass_status("S1001")  # avg 62.25 but programming 51
    assert r["passed"] is False and "programming" in r["failed_subjects"]


def test_tracker_cost():
    t = UsageTracker(price_in=1.0, price_out=5.0)
    t.add(1_000_000, 1_000_000)
    assert t.cost == 6.0 and t.calls == 1


def test_retrieval():
    r = Retriever(config.DOCS_DIR)
    assert r.search("passing mark for a course")[0]["source"] == "exam_regulations.md"
    assert r.search("when does registration open")[0]["source"] == "registration_procedures.md"
    assert r.search("xyzzy qwerty") == []


def test_assistant_mock_flow():
    bot = Assistant(use_mock=True)
    assert "75%" in bot.ask("What is the attendance policy?")
    assert "average" in bot.ask("What is the average of S1002?")
    assert "I don't know" in bot.ask("zzzz qqqq")
    assert bot.tracker.calls == 3 and bot.tracker.cost > 0


def test_plural_matching():
    r = Retriever(config.DOCS_DIR)
    assert r.search("how many absences are allowed")[0]["source"] == "student_guidelines.md"
    assert r.search("how much does a transcript cost")[0]["source"] == "registration_procedures.md"


class _Obj:
    def __init__(self, **kw): self.__dict__.update(kw)


def test_groq_tool_calling_loop_with_fake_client():
    """Simulates Groq: 1st reply asks for a tool, 2nd reply gives the final answer."""
    import json as _json
    calls = {"n": 0}

    def fake_create(**kw):
        calls["n"] += 1
        usage = _Obj(prompt_tokens=100, completion_tokens=20)
        if calls["n"] == 1:
            tc = _Obj(id="c1", function=_Obj(name="check_pass_status", arguments=_json.dumps({"student": "S1001"})))
            return _Obj(usage=usage, choices=[_Obj(message=_Obj(content=None, tool_calls=[tc]))])
        tool_msg = [m for m in kw["messages"] if m["role"] == "tool"][0]
        assert "programming" in tool_msg["content"]
        return _Obj(usage=usage, choices=[_Obj(message=_Obj(content="S1001 did not pass.", tool_calls=None))])

    bot = Assistant(use_mock=True)
    bot.mock = False
    bot.client = _Obj(chat=_Obj(completions=_Obj(create=fake_create)))
    assert bot.ask("Did S1001 pass?") == "S1001 did not pass."
    assert bot.tracker.input_tokens == 200 and bot.tracker.output_tokens == 40
