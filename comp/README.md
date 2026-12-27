# Computer section

- `ui.js` draws the section; `shell.py` is the pretend Linux/Git terminal; `py-worker.js` runs Python (Pyodide, in `../lib/pyodide`) and `runner.py` runs learner code and checks exercises.
- `s1/u1.txt … u11.txt` hold step 1. Run `python3 tools/check_comp.py --fill` after every change: it runs all examples, writes their real output, and proves every answer and solution.
- Saved progress uses the lesson id, the question's position and the exercise id: **append** questions, never reorder them, and never rename ids.
- To add step 2: put files in `s2/`, then list them in `STEPS` in `ui.js` and in `FILES` in `sw.js`.

## Lesson file format

```
# unit name fa | unit title fa | unit title en          (first line of the file)
@@ id | py/st/alg/tool/proj/test/exam | title fa | title en | minutes
body: # headings, - lists, | tables |, :::tip title … :::, :::warn, `code`, **bold**
      ```py [err] [in=a|b]   runnable example (err: it must fail; in: ready inputs), then an ```out block (written by the tool)
      ```sh  practice-terminal example: "% cmd" hidden preparation, "$ cmd" shown; outputs are written by the tool
      ```txt, ```math, ```bars title / ```scatter title / ```normal mean sd from to | caption
@en    short English summary
@terms word | meaning fa | /ipa/ | meaning en
@quiz  "? question", then "- wrong" / "* right" options or "= answer|other form", "! why", "~ python proof" (tool only)
@code id | title, then text, "--- start [in=a|b]", "--- test", "--- hint", "--- sol"
@term id | title, then text, "--- setup" (commands), "--- test" (a Python expression, see `session()` in shell.py), "--- hint", "--- sol" (commands)
```

Test helpers are defined in `check()` in `runner.py`: `t(expr, want, near)`, `r(inputs, *parts, no=)`, `o(*parts)`, `oeq(text)`, `raises(expr, exc)`, `uses(ast_node, message)`.
