#!/usr/bin/env python3
"""Checks the computer-section lessons (comp/s*/*.txt and comp/db/u*.txt).

  python3 tools/check_comp.py          check everything
  python3 tools/check_comp.py --fill   also (re)write the ```out block under every runnable example

Every example is run, every exercise's solution must pass its test, every starter must fail it,
every multiple-choice question needs one right option, and "~ expression" lines prove number answers.
The file format is described in comp/README.md.
"""
import glob, math, os, re, sys, tempfile, statistics, random, itertools
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, "comp"))
import runner, shell, db

FILL = "--fill" in sys.argv
bad = []
count = dict(lessons=0, examples=0, quiz=0, code=0, term=0, lab=0)
LABS = "sql|ra|drc|qbe|fd"
os.chdir(tempfile.mkdtemp())


def num(s):
    s = s.strip().rstrip("%")
    return eval(s) if re.fullmatch(r"[-\d./ ]+", s) else None


def terminal(m, where):
    """A ```sh example: "$ command" lines, checked in the practice terminal; lines before the first $ after "setup:" prepare it."""
    lines = m.group(2).split("\n")
    setup = [x[2:] for x in lines if x.startswith("% ")]
    r = shell.session(setup, [x[2:] for x in lines if x.startswith("$ ")])
    out = [f"% {x}" for x in setup]
    for _, cmd, text in r["log"]:
        out += [f"$ {cmd}", *text.rstrip("\n").split("\n")] if text.strip() else [f"$ {cmd}"]
    count["examples"] += 1
    return "```sh" + m.group(1) + "\n" + "\n".join(out) + "\n```"


def example(m, where):
    opts, code = m.group(1).strip(), m.group(2)
    count["examples"] += 1
    ins = re.search(r"in=(.*)", opts)
    out, _, err = runner.execute(code, ins.group(1).split("|") if ins else [])
    if (err is not None) != ("err" in opts.split("in=")[0]):
        bad.append(f"{where}: example error={err!r}\n{code}")
    if err is not None:
        d = runner.describe(err)
        out += f"{d['type']}: {d['msg']}\n"
    return out.rstrip("\n")


def lab(m, where):
    """A ```sql, ```ra, ```drc, ```qbe or ```fd example: run on the sample database (words after the kind are options; err: it must fail)."""
    kind, opts, code = m.group(1), m.group(2).split(), m.group(3)
    count["examples"] += 1
    out, err = db.run(kind, code, " ".join(x for x in opts if x != "err"))
    if (err is not None) != ("err" in opts):
        bad.append(f"{where}: {kind} example error={err!r}\n{code}")
    text = "\n".join(x for x in (out, err.split("\n")[0] if err else "") if x)
    return f"```{' '.join([kind, *opts])}\n{code}\n```\n```out\n{text}\n```"


tables = []
for t in db.ORDER:
    con, res = db.connect(), db.Result()
    cur = con.execute(f"SELECT * FROM {t}")
    res.show([c[0] for c in cur.description], cur.fetchall(), t)
    tables += res.out
tables = "\n".join(tables) + "\n"
tpath = os.path.join(root, "comp", "db", "tables.txt")
if not os.path.exists(tpath) or open(tpath, encoding="utf-8").read() != tables:
    if FILL:
        open(tpath, "w", encoding="utf-8").write(tables)
    else:
        bad.append("db/tables.txt is not the sample database (run with --fill)")


def ask(sql):
    """For "~" lines: the single value, or the list of rows, that a query gives on the sample database."""
    rows = db.connect().execute(sql).fetchall()
    return rows[0][0] if len(rows) == 1 and len(rows[0]) == 1 else rows


def ra(text):
    """For "~" lines: the rows of a relational algebra expression."""
    res, _, err = db.go("ra", text)
    assert not err, err
    return res.last[1]


ids = {}
for path in sorted(glob.glob(os.path.join(root, "comp", "s*", "*.txt")) + glob.glob(os.path.join(root, "comp", "db", "u*.txt"))):
    text = open(path, encoding="utf-8").read()
    name = os.path.basename(path)

    def fix(m):
        out = example(m, name)
        return f"```py{m.group(1)}\n{m.group(2)}\n```\n```out\n{out}\n```" if out else f"```py{m.group(1)}\n{m.group(2)}\n```"
    new = re.sub(r"```py([^\n]*)\n(.*?)\n```(?:\n```out\n.*?\n```)?", fix, text, flags=re.S)
    new = re.sub(r"```sh([^\n]*)\n(.*?)\n```", lambda m: terminal(m, name), new, flags=re.S)
    new = re.sub(rf"```({LABS})\b([^\n]*)\n(.*?)\n```(?:\n```out\n.*?\n```)?", lambda m: lab(m, name), new, flags=re.S)
    if new != text:
        if FILL:
            open(path, "w", encoding="utf-8").write(new)
            text = new
        else:
            bad.append(f"{name}: an ```out block is not what the code prints (run with --fill)")
    if text.count("```") % 2:
        bad.append(f"{name}: odd number of fences")
    seen = set()
    for les in re.split(r"^@@ (?=\w+ \|)", text, flags=re.M)[1:]:
        lid = les.split("|")[0].strip()
        count["lessons"] += 1
        if lid in seen:
            bad.append(f"{name}: id {lid} twice")
        seen.add(lid)
        if ids.setdefault(lid, name) != name:
            bad.append(f"id {lid} in {name} and {ids[lid]}")
        if len(set(re.findall(r"^@(?:code|term|db \w+) (\w+) \|", les, flags=re.M))) != len(re.findall(r"^@(?:code|term|db) ", les, flags=re.M)):
            bad.append(f"{lid}: exercise id repeated or missing")
        for l in re.findall(r"^@(?:en|terms|quiz|code|term|db)\b.*", les, flags=re.M):
            if not re.match(r"@(en|terms|quiz)$|@(code|term) \w+ \| .|@db (sql|ra|drc|qbe|fd) \w+ \| .", l):
                bad.append(f"{lid}: bad line {l}")
        for sec in re.split(r"^@(?=quiz|code|terms|term |db |en\b)", les, flags=re.M)[1:]:
            if sec.startswith("quiz"):
                for q in re.split(r"^\? ", sec, flags=re.M)[1:]:
                    count["quiz"] += 1
                    right = re.findall(r"^\* (.+)", q, flags=re.M)
                    opts = re.findall(r"^[-*] (.+)", q, flags=re.M)
                    typed = re.findall(r"^= (.+)", q, flags=re.M)
                    if not (len(right) == 1 and len(opts) >= 3 and not typed or len(typed) == 1 and not opts):
                        bad.append(f"{lid}: question options wrong: {q[:80]}")
                    if len(set(opts)) != len(opts):
                        bad.append(f"{lid}: repeated option: {q[:80]}")
                    if not re.search(r"^! ", q, flags=re.M):
                        bad.append(f"{lid}: no explanation: {q[:80]}")
                    for ex in re.findall(r"^~ (.+)", q, flags=re.M):
                        env = dict(vars(math), math=math, st=statistics, N=statistics.NormalDist, it=itertools, q=ask, ask=ask, ra=ra, db=db)
                        got, ans = eval(ex, env), (typed or right)[0].split("|")[0]
                        want = num(ans)
                        ok = str(got) == ans.strip().strip("`") if want is None or isinstance(got, str) else abs(got - want) <= max(0.0051 * abs(want), 1e-9)
                        if not ok:
                            bad.append(f"{lid}: {ex} = {got}, but the answer says {ans}")
            elif sec.startswith("term "):
                count["term"] += 1
                head = sec.split("\n")[0]
                part = dict(re.findall(r"^--- (\w+)[^\n]*\n(.*?)(?=^--- |\Z)", sec, flags=re.S | re.M))
                setup, sol = part["setup"].strip().split("\n") if part.get("setup", "").strip() else [], part["sol"].strip().split("\n")
                test = part["test"].strip()
                if not shell.session(setup, sol, test)["done"]:
                    bad.append(f"{lid} {head}: solution fails: {shell.session(setup, sol, test)['log']}")
                if shell.session(setup, ["pwd"], test)["done"]:
                    bad.append(f"{lid} {head}: already done at the start")
                if "hint" not in part:
                    bad.append(f"{lid} {head}: no hint")
            elif sec.startswith("db "):
                count["lab"] += 1
                head = sec.split("\n")[0]
                kind = head.split()[1]
                part = dict(re.findall(r"^--- (\w+)[^\n]*\n(.*?)(?=^--- |\Z)", sec, flags=re.S | re.M))
                opts = re.search(r"^--- start (.+)", sec, flags=re.M)
                part["opts"] = opts.group(1).strip() if opts else ""
                if not {"start", "sol", "hint"} <= part.keys():
                    bad.append(f"{lid} {head}: missing part {part.keys()}")
                    continue
                out, err, res = db.check(kind, part["sol"], part)
                if err is not None or res is not True:
                    bad.append(f"{lid} {head}: solution fails: {err!r} {res}\n{out}")
                try:
                    if db.check(kind, part["start"], part)[2] is True:
                        bad.append(f"{lid} {head}: starter already passes")
                except Exception as e:
                    bad.append(f"{lid} {head}: starter breaks the checker: {e!r}")
                if kind not in ("fd",) and "?" not in part.get("test", "") and "ok " not in part.get("test", "") and "no " not in part.get("test", ""):
                    if not db.go(kind, part["sol"], part["opts"])[0].last[1]:
                        bad.append(f"{lid} {head}: the right answer is an empty table")
            elif sec.startswith("code"):
                count["code"] += 1
                head = sec.split("\n")[0]
                part = dict(re.findall(r"^--- (\w+)[^\n]*\n(.*?)(?=^--- |\Z)", sec, flags=re.S | re.M))
                ins = re.search(r"^--- start in=(.*)", sec, flags=re.M)
                ins = ins.group(1).split("|") if ins else []
                if not {"start", "test", "sol", "hint"} <= part.keys():
                    bad.append(f"{lid} {head}: missing part {part.keys()}")
                    continue
                out, err, res = runner.check(part["sol"], part["test"], ins)
                if err is not None or res is not True:
                    bad.append(f"{lid} {head}: solution fails: {err!r} {res}")
                out, err, res = runner.check(part["start"], part["test"], ins)
                if res is True:
                    bad.append(f"{lid} {head}: starter already passes")

print(count)
print("\n".join(bad) if bad else "all good")
sys.exit(bool(bad))
