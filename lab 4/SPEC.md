# SPEC: Student Marks Grader

## Goal
A small Python script that reads a CSV of student marks and prints each student's
average and letter grade.

## Input
`marks.csv` (path can be given as the first argument; default `marks.csv`).
- Header row: `name,math,science,english,programming`
- One row per student, marks are numbers from 0 to 100.
- Synthetic data only (8 made-up students).

## Output
One line per student: name, average (2 decimals), letter grade, and notes about
any mark that was not used.

## Grade bands (applied to the average)
| Average | Grade |
|---|---|
| 90 and above | A |
| 80 to below 90 | B |
| 70 to below 80 | C |
| 60 to below 70 | D |
| below 60 | F |

## Edge cases
1. **Empty file:** print an error message and exit with code 1. No crash.
2. **Missing mark (empty cell):** skip it, average the remaining marks, and
   show a note `subject: missing`. If all marks are missing, average is `-`
   and grade is `N/A`.
3. **Mark above 100** (also below 0 or not a number): do not use it, and show
   a note such as `math: out of range`.

## Five checks
1. `python grades.py` prints 8 lines, one per student, for `marks.csv`.
2. Sara (90, 90, 90, 90) gets 90.00 and grade A. Omar (80 x4) gets 80.00 and B.
3. Adam (79, 80, 80, 80) gets 79.75 and C, not B.
4. `python grades.py samples/empty.csv` prints an error and the exit code is 1.
5. `samples/missing.csv` and `samples/over100.csv` run without crashing and
   show the notes from edge cases 2 and 3.
