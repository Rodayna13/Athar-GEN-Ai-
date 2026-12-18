# Student Marks Grader

Reads a CSV of student marks and prints each student's average and letter grade.

## Run
Requires Python 3.11 or newer. No extra libraries.

```
python grades.py marks.csv
```

Edge-case examples:
```
python grades.py samples/empty.csv
python grades.py samples/missing.csv
python grades.py samples/over100.csv
```

## Files
- `SPEC.md`: what the script must do, grade bands, edge cases, five checks
- `.github/copilot-instructions.md`: rules for the AI coding agent
- `grades.py`: the script
- `marks.csv`: synthetic data (made-up students)
- `REVIEW.md`: review of the generated code
