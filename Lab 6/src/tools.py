"""Functions the AI assistant can call (tool calling)."""
from analysis import load_students, summary
from config import DATA_FILE, PASS_MARK

_students = None


def _data():
    global _students
    if _students is None:
        _students = load_students(DATA_FILE)
    return _students


def _find(identifier: str):
    key = identifier.strip().lower()
    for s in _data():
        if s["student_id"].lower() == key or s["name"].lower() == key:
            return s
    return None


def get_student_average(student: str) -> dict:
    s = _find(student)
    if not s:
        return {"error": f"Student '{student}' not found."}
    return {"student_id": s["student_id"], "name": s["name"], "marks": s["marks"],
            "average": s["average"], "grade": s["grade"]}


def check_pass_status(student: str) -> dict:
    s = _find(student)
    if not s:
        return {"error": f"Student '{student}' not found."}
    failed = [k for k, v in s["marks"].items() if v < PASS_MARK]
    return {"name": s["name"], "average": s["average"], "passed": s["passed"],
            "failed_subjects": failed,
            "rule": f"Pass requires at least {PASS_MARK} in every course."}


def get_class_summary() -> dict:
    return summary(_data())


TOOL_FUNCTIONS = {
    "get_student_average": get_student_average,
    "check_pass_status": check_pass_status,
    "get_class_summary": get_class_summary,
}

TOOL_SCHEMAS = [
    {"name": "get_student_average",
     "description": "Get a student's subject marks, average and letter grade by student ID or full name.",
     "input_schema": {"type": "object",
                      "properties": {"student": {"type": "string", "description": "Student ID (e.g. S1001) or full name"}},
                      "required": ["student"]}},
    {"name": "check_pass_status",
     "description": "Check whether a student passed (needs >= 60 in every course) and list failed subjects.",
     "input_schema": {"type": "object",
                      "properties": {"student": {"type": "string", "description": "Student ID or full name"}},
                      "required": ["student"]}},
    {"name": "get_class_summary",
     "description": "Get overall statistics: class average, top student, pass/fail counts, grade distribution.",
     "input_schema": {"type": "object", "properties": {}}},
]


def run_tool(name: str, args: dict) -> dict:
    fn = TOOL_FUNCTIONS.get(name)
    if fn is None:
        return {"error": f"Unknown tool {name}"}
    try:
        return fn(**args)
    except Exception as exc:  # never crash the chat loop
        return {"error": str(exc)}
