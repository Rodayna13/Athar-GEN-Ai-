"""Student data analysis: read CSV, compute averages and grades."""
import csv
from pathlib import Path

from config import GRADE_SCALE, PASS_MARK, SUBJECTS


def to_grade(avg: float) -> str:
    for cutoff, letter in GRADE_SCALE:
        if avg >= cutoff:
            return letter
    return "F"


def load_students(path: Path) -> list[dict]:
    students = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            marks = {s: float(row[s]) for s in SUBJECTS}
            avg = sum(marks.values()) / len(marks)
            students.append({
                "student_id": row["student_id"],
                "name": row["name"],
                "department": row["department"],
                "marks": marks,
                "average": round(avg, 2),
                "grade": to_grade(avg),
                "passed": avg >= PASS_MARK and all(m >= PASS_MARK for m in marks.values()),
            })
    return students


def summary(students: list[dict]) -> dict:
    avgs = [s["average"] for s in students]
    grades: dict[str, int] = {}
    for s in students:
        grades[s["grade"]] = grades.get(s["grade"], 0) + 1
    best = max(students, key=lambda s: s["average"])
    return {
        "students": len(students),
        "class_average": round(sum(avgs) / len(avgs), 2),
        "highest": {"name": best["name"], "average": best["average"]},
        "passed": sum(s["passed"] for s in students),
        "failed": sum(not s["passed"] for s in students),
        "grade_distribution": dict(sorted(grades.items())),
    }


def print_report(students: list[dict]) -> str:
    lines = [f"{'ID':<7}{'Name':<20}{'Avg':>7}  Grade  Result"]
    for s in students:
        lines.append(f"{s['student_id']:<7}{s['name']:<20}{s['average']:>7}  {s['grade']:^5}  "
                     f"{'Pass' if s['passed'] else 'Fail'}")
    sm = summary(students)
    lines.append(f"\nClass average: {sm['class_average']} | Passed: {sm['passed']} | Failed: {sm['failed']}")
    lines.append(f"Grade distribution: {sm['grade_distribution']}")
    return "\n".join(lines)
