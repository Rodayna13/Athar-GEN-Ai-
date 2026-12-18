import csv
import sys

BANDS = [(90, "A"), (80, "B"), (70, "C"), (60, "D"), (0, "F")]


def letter_grade(average):
    for cutoff, letter in BANDS:
        if average >= cutoff:
            return letter
    return "F"


def parse_mark(text):
    """Return (mark, problem). mark is None when the cell is unusable."""
    text = (text or "").strip()
    if text == "":
        return None, "missing"
    try:
        value = float(text)
    except ValueError:
        return None, "not a number"
    if not 0 <= value <= 100:
        return None, "out of range"
    return value, None


def grade_student(row):
    """Return (name, average or None, letter, notes) for one CSV row."""
    name = (row.get("name") or "").strip() or "(no name)"
    marks, notes = [], []
    for subject, text in row.items():
        if subject == "name" or subject is None:
            continue
        mark, problem = parse_mark(text)
        if mark is None:
            notes.append(f"{subject}: {problem}")
        else:
            marks.append(mark)
    if not marks:
        return name, None, "N/A", notes
    average = sum(marks) / len(marks)
    return name, average, letter_grade(average), notes


def main(path):
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or "name" not in reader.fieldnames:
                print(f"Error: {path} is empty or has no 'name' column.")
                return 1
            rows = list(reader)
    except FileNotFoundError:
        print(f"Error: file not found: {path}")
        return 1
    if not rows:
        print(f"Error: {path} has no student rows.")
        return 1

    print(f"{'Name':<12}{'Average':>8}  Grade  Notes")
    for row in rows:
        name, average, letter, notes = grade_student(row)
        shown = "-" if average is None else f"{average:.2f}"
        print(f"{name:<12}{shown:>8}  {letter:<5}  {'; '.join(notes)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "marks.csv"))
