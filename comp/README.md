# Computer section

- `ui.js` draws the section; `shell.py` is the pretend Linux/Git terminal; `py-worker.js` runs Python (Pyodide, in `../lib/pyodide`) and `runner.py` runs learner code and checks exercises.
- `db.py` is the engine of the database course: real SQLite plus relational algebra, domain calculus, QBE and functional dependencies, with the sample university (`DATA`) and a second hidden data set (`second()`) that exercises are also checked on. In Python lessons `from db import connect` opens the sample university.
- `ui.js` has two courses in `COURSES`: `p` (the step-by-step path, `s1/`) and `db` (the database course, `db/u1.txt … u9.txt`, link `#database`). The first page (`C="h"`, `pHome`) shows the 8 steps of `ROAD`; a topic that starts with `@course` opens that course in its step, the others are empty titles until they are built. Chapters 1-7 cover a 233-slide university handout page by page (each lesson names its pages), 8 has the exams and the handout's mistakes, 9 is extra material. `db/tables.txt` is written by the check tool.
- `s1/u1.txt … u11.txt` hold step 1. Run `python3 tools/check_comp.py --fill` after every change: it runs all examples, writes their real output, and proves every answer and solution.
- The page `C="e"` (link `#computer-mistakes`) lists every question last answered wrong and every exercise whose last check failed (`bad` in the lesson record), across all courses.
- Saved progress uses the lesson id, the question's position and the exercise id: **append** questions, never reorder them, and never rename ids.
- To add step 2: put files in `s2/`, then list them in `STEPS` in `ui.js` and in `FILES` in `sw.js`.

## Lesson file format

```
# unit name fa | unit title fa | unit title en          (first line of the file)
@@ id | py/st/alg/tool/db/ref/proj/test/exam | title fa | title en | minutes
body: # headings, - lists, | tables |, :::tip title … :::, :::warn, `code`, **bold**
      ```py [err] [in=a|b]   runnable example (err: it must fail; in: ready inputs), then an ```out block (written by the tool)
      ```sh  practice-terminal example: "% cmd" hidden preparation, "$ cmd" shown; outputs are written by the tool
      ```sql/ra/drc/qbe/fd [blank] [err]  runnable database example (blank: without the sample tables), then ```out; ```code = SQL shown but not run
      ```dia caption | width height   diagram: "n id shape x y label_with_underscores" (rect weak oval multi derived dia assoc box none, * before the label underlines), "e from to style label" (- = . > ()
      ```txt, ```math, ```bars title / ```scatter title / ```normal mean sd from to | caption
@en    short English summary
@terms word | meaning fa | /ipa/ | meaning en
@quiz  "? question", then "- wrong" / "* right" options or "= answer|other form", "! why", "~ python proof" (tool only)
@code id | title, then text, "--- start [in=a|b]", "--- test", "--- hint", "--- sol"
@db sql/ra/drc/qbe/fd id | title, then text, "--- start [blank]", "--- test" (optional lines: "? query", "ok stmt", "no stmt", "uses WORD", "not WORD", "level 3NF", "single 3"; without them the result is compared with the solution's), "--- hint", "--- sol"
@term id | title, then text, "--- setup" (commands), "--- test" (a Python expression, see `session()` in shell.py), "--- hint", "--- sol" (commands)
```

Test helpers are defined in `check()` in `runner.py`: `t(expr, want, near)`, `r(inputs, *parts, no=)`, `o(*parts)`, `oeq(text)`, `raises(expr, exc)`, `uses(ast_node, message)`.
