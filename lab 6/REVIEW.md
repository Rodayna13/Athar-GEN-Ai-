# REVIEW: Problems and Doubts in the Generated Code

I ran the script on `marks.csv` and on extra test files, and compared the
output with hand calculations. The three points below are real behaviours I
reproduced. I have not fixed them yet.

## 1. The shown average and the grade can disagree (wrong-looking result)
**What it is:** Hana's marks are 89.99, 90, 90, 90. The real average is 89.9975,
so the grade is B. But the script prints the average with 2 decimals, so the
line reads `90.00  B`.

**Why it matters:** A reader sees 90.00 and expects an A. The grade is correct
by the spec (the band is applied to the exact average), but the report looks
wrong, and a student could dispute it.

**How I checked:** I added Hana to `marks.csv` and ran
`python grades.py marks.csv`. Then I calculated (89.99 + 90 + 90 + 90) / 4 by
hand and got 89.9975.

**Possible fix:** Decide one rule in the spec: either grade the rounded
average, or show more decimals, or add a note when rounding crosses a band.

## 2. Extra values in a row are dropped silently (silent assumption)
**What it is:** If a row has more values than the header has columns, the
extra values are ignored with no warning.

**Why it matters:** A typo such as an extra comma can hide a mark. The student
gets an average from fewer marks and nobody is told.

**How I checked:** I made a CSV with header `name,math,science` and a row
`F,90,80,70,60`. The output was `F  85.00  B` with an empty Notes column.
The average comes from 90 and 80 only. (A row with too few values does show
`missing` notes, so only the "too many" case is silent.)

**Possible fix:** Detect the extra values and add a note such as `extra values ignored`.

## 3. `float()` accepts text I did not expect (silent assumption)
**What it is:** The script reads marks with Python's `float()`. It accepts
Arabic-Indic digits and underscores, so `١٠٠` is read as 100 and `1_0` is read
as 10, with no note.

**Why it matters:** `1_0` is probably a typo for 10 or 100, but it is accepted
silently. The Arabic digits case is a nice surprise, but it was never in the
spec, so the behaviour was not chosen by me.

**How I checked:** I ran `python -c "print(float('١٠٠'), float('1_0'))"` and got
`100.0 10.0`. I also ran the script on a CSV containing these values and no
note was printed.

**Possible fix:** Validate each cell with a strict pattern (digits and one
optional dot) before calling `float()`.

## Also worth knowing
- A missing mark is skipped, not counted as 0. This follows my spec, but it
  can raise a student's average (50, 50, 50 and blank gives 50, not 37.5).
- Checks 1 to 5 in `SPEC.md` pass.
