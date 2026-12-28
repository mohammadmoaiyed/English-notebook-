"""The database lab: runs SQL (real SQLite), relational algebra, domain calculus, QBE and functional-dependency
exercises on one small university database. Used by runner.py (in the browser) and tools/check_comp.py.

run(kind, code, opts)  -> (text, error)          kind: sql | ra | drc | qbe | fd
check(kind, code, part) -> (text, error, result)  part: sol, test, opts; result True or a message
Tables are printed as "| a | b |" lines, which ui.js draws as real tables.
"""
import itertools
import re
import sqlite3

LIMIT = 60


class Bad(Exception):
    """A mistake in the learner's text; the message is shown as it is."""


# ---------- the sample database ----------
DDL = """
CREATE TABLE CLG(Clgno INTEGER PRIMARY KEY, Clgname TEXT NOT NULL UNIQUE, City TEXT, Pname TEXT REFERENCES PROF(Pname) DEFERRABLE INITIALLY DEFERRED);
CREATE TABLE PROF(Pname TEXT PRIMARY KEY NOT NULL, Office INTEGER, Esp TEXT, Degree TEXT, Clgno INTEGER REFERENCES CLG(Clgno) DEFERRABLE INITIALLY DEFERRED);
CREATE TABLE STUD(Sno INTEGER PRIMARY KEY, Sname TEXT NOT NULL, City TEXT, Avg REAL CHECK(Avg BETWEEN 0 AND 20), Clgno INTEGER REFERENCES CLG(Clgno));
CREATE TABLE CRS(Cno INTEGER PRIMARY KEY, Cname TEXT NOT NULL UNIQUE, Unit INTEGER NOT NULL CHECK(Unit > 0 AND Unit < 5), Clgno INTEGER REFERENCES CLG(Clgno));
CREATE TABLE SEC(Secno INTEGER, Cno INTEGER NOT NULL REFERENCES CRS(Cno) ON DELETE CASCADE ON UPDATE CASCADE, Sno INTEGER NOT NULL REFERENCES STUD(Sno) ON DELETE CASCADE ON UPDATE CASCADE, Term INTEGER NOT NULL, Pname TEXT REFERENCES PROF(Pname), Score REAL CHECK(Score BETWEEN 0 AND 20), PRIMARY KEY(Cno, Sno, Term));
"""
DATA = {
    "CLG": [(1, "Math", "Tehran", "Rahimi"), (2, "Physics", "Shiraz", "Karami"), (3, "Languages", "Tabriz", "Moradi"),
            (4, "Computer", "Tehran", "Azad"), (5, "Chemistry", "Isfahan", "Sohrabi"), (6, "Music", "Shiraz", None)],
    "PROF": [("Rahimi", 101, "Algebra", "PhD", 1), ("Karami", 204, "Optics", "PhD", 2), ("Nouri", 204, "Mechanics", "MSc", 2),
             ("Moradi", 110, "Linguistics", "MSc", 3), ("Azad", 301, "Databases", "PhD", 4), ("Navid", 301, "Networks", "MSc", 4),
             ("Bahar", 305, "AI", "PhD", 4), ("Sohrabi", 105, "Organic", "PhD", 5)],
    "STUD": [(1001, "Arman", "Tehran", 17.5, 4), (1002, "Nika", "Shiraz", 18.25, 4), (1003, "Kian", "Tabriz", 14.0, 4),
             (1004, "Sahar", "Isfahan", 16.4, 1), (1005, "Omid", "Tehran", 11.5, 1), (1006, "Laleh", "Shiraz", 17.0, 2),
             (1007, "Bahar", "Tehran", 15.75, 5), (1008, "Pouya", "Mashhad", 9.5, 2), (1009, "Arman", "Tabriz", 13.2, 3),
             (1010, "Dina", "Yazd", None, 4)],
    "CRS": [(101, "Calculus", 4, 1), (102, "Linear Algebra", 3, 1), (201, "Mechanics", 4, 2), (301, "Academic Writing", 2, 3),
            (401, "Databases", 3, 4), (402, "Programming", 4, 4), (403, "Logic Circuits", 3, 4), (501, "Organic Chemistry", 3, 5)],
    "SEC": [(11, 401, 1001, 4041, "Azad", 18.0), (11, 401, 1002, 4041, "Azad", 19.5), (11, 401, 1003, 4041, "Azad", 13.0),
            (12, 402, 1001, 4041, "Navid", 17.0), (12, 402, 1003, 4041, "Navid", 12.5), (13, 403, 1001, 4042, "Azad", 16.0),
            (13, 403, 1002, 4042, "Azad", 20.0), (14, 101, 1004, 4041, "Rahimi", 15.0), (14, 101, 1005, 4041, "Rahimi", 9.0),
            (14, 101, 1002, 4041, "Rahimi", 17.5), (15, 101, 1005, 4042, "Rahimi", 11.0), (16, 102, 1004, 4042, "Rahimi", 18.0),
            (17, 201, 1006, 4041, "Karami", 16.5), (17, 201, 1008, 4041, "Karami", 8.0), (18, 301, 1009, 4042, "Moradi", 14.0),
            (18, 301, 1001, 4042, "Moradi", 19.0), (19, 501, 1007, 4041, "Sohrabi", 15.5), (20, 402, 1010, 4042, "Bahar", None)],
}
ORDER = ["CLG", "PROF", "STUD", "CRS", "SEC"]


def second():
    """Other data with the same shape: an answer that only fits the visible rows fails here."""
    swap = {1: 4, 4: 1}
    d = {t: [list(r) for r in rows] for t, rows in DATA.items()}
    for t, i in (("CLG", 0), ("PROF", 4), ("STUD", 4), ("CRS", 3)):
        for r in d[t]:
            r[i] = swap.get(r[i], r[i])
    s = {r[0]: r for r in d["STUD"]}
    s[1005][3], s[1003][3], s[1001][3], s[1006][2], s[1004][2] = 18.0, 9.0, 12.0, "Tehran", "Tehran"
    d["STUD"] += [[1011, "Navid", "Shiraz", 17.0, 1], [1012, "Nika", "Tehran", 19.0, 4], [1013, "Rahimi", None, 14.0, 3]]
    d["PROF"] += [["Dina", 101, "Statistics", "PhD", 4]]
    d["CRS"] += [[601, "Statistics", 4, 4], [602, "Data Mining", 3, 1]]
    d["SEC"] = [r for r in d["SEC"] if (r[1], r[2]) not in {(403, 1002), (301, 1001)}] + [
        [21, 403, 1003, 4042, "Azad", 19.0], [22, 601, 1012, 4042, "Dina", 19.5], [22, 601, 1005, 4042, "Dina", 14.0],
        [23, 201, 1012, 4042, "Nouri", 10.0], [24, 602, 1011, 4041, "Bahar", 16.0], [14, 101, 1011, 4041, "Rahimi", 12.0],
        [25, 402, 1002, 4042, "Bahar", 18.5]]
    return d


def connect(which=1, blank=False):
    con = sqlite3.connect(":memory:", isolation_level=None)
    for flag in (sqlite3.SQLITE_DBCONFIG_DQS_DML, sqlite3.SQLITE_DBCONFIG_DQS_DDL):
        con.setconfig(flag, False)  # "x" is a name, never a text
    con.execute("PRAGMA foreign_keys=ON")
    if not blank:
        con.executescript(DDL)
        con.execute("BEGIN")
        for t in ORDER:
            rows = (DATA if which == 1 else second())[t]
            con.executemany(f"INSERT INTO {t} VALUES ({','.join('?' * len(rows[0]))})", rows)
        con.execute("COMMIT")
    return con


# ---------- printing ----------
def cell(v):
    if v is None:
        return "NULL"
    if isinstance(v, float):
        return f"{v:.4f}".rstrip("0").rstrip(".")
    return str(v).replace("|", "¦").replace("\n", " ")


def table(cols, rows, name=None, limit=LIMIT):
    out = [f"[{name}]"] if name else []
    out.append("| " + " | ".join(cols) + " |")
    out += ["| " + " | ".join(map(cell, r)) + " |" for r in rows[:limit]]
    if len(rows) > limit:
        out.append("| " + " | ".join("…" for _ in cols) + " |")
    out.append(f"({len(rows)} rows)" if len(rows) != 1 else "(1 row)")
    return "\n".join(out)


class Result:
    """What one run left behind: printed parts, the last table and the state of the database."""

    def __init__(self):
        self.out, self.last, self.state = [], None, None

    def show(self, cols, rows, name=None, limit=LIMIT):
        self.last = (list(cols), [tuple(r) for r in rows])
        self.out.append(table(cols, rows, name, limit))


# ---------- SQL ----------
HINT = [
    (r"no such column: \"?([^\"]+)\"?", "ستونی به اسم {0} پیدا نشد. اگر منظورت یک متن است، آن را بین کوتیشن تکی بگذار: '{0}'"),
    (r"no such table: (\S+)", "جدولی به اسم {0} نیست. املای اسم جدول را نگاه کن."),
    (r"ambiguous column name: (\S+)", "ستون {0} در بیشتر از یک جدول هست. بنویس مال کدام جدول است، مثل STUD.{0}"),
    (r"UNIQUE constraint failed: (.+)", "مقدار تکراری برای کلید یا ستون یکتا: {0}"),
    (r"NOT NULL constraint failed: (.+)", "{0} نباید خالی (NULL) باشد."),
    (r"FOREIGN KEY constraint failed", "جامعیت ارجاعی نقض شد: مقدار کلید خارجی در جدول مرجع نیست، یا سطری را حذف می‌کنی که جای دیگری به آن اشاره شده."),
    (r"CHECK constraint failed: (.+)", "شرط CHECK برقرار نیست: {0}"),
    (r"misuse of aggregate", "تابع محاسباتی مثل MAX یا COUNT در WHERE مجاز نیست. از HAVING یا زیرپرس‌وجو استفاده کن."),
    (r"no such function: (\w+)", "تابع {0} در این پایگاه داده (SQLite) نیست."),
    (r"near \"?(.+?)\"?: syntax error", "ساختار دستور نزدیک {0} غلط است. ترتیب بخش‌ها، ویرگول‌ها و پرانتزها را نگاه کن."),
    (r"incomplete input", "دستور نصفه مانده. شاید یک پرانتز بسته نشده."),
    (r"unrecognized token: (.+)", "نشانه‌ی {0} شناخته نشد. کوتیشن باز مانده یا علامت # در اسم گذاشته‌ای؟"),
    (r"table (\S+) already exists", "جدول {0} از قبل هست."),
    (r"(\d+) values for (\d+) columns|has (\d+) columns but (\d+) values", "تعداد مقدارها با تعداد ستون‌ها یکی نیست."),
    (r"SELECTs to the left and right of (\w+)", "دو طرف {0} باید تعداد ستون برابر داشته باشند."),
    (r"no transaction is active", "تراکنشی باز نیست. اول BEGIN بزن."),
    (r"within a transaction", "یک تراکنش باز داری. اول COMMIT یا ROLLBACK بزن."),
]


def explain(e):
    msg = str(e)
    for pat, fa in HINT:
        m = re.search(pat, msg)
        if m:
            return f"{msg}\n{fa.format(*(g or '' for g in m.groups()))}"
    return msg


def statements(code):
    buf, out = "", []
    for piece in re.findall(r"--[^\n]*|/\*.*?\*/|'(?:[^']|'')*'|\"[^\"]*\"|;|[^;'\"/-]+|.", code, flags=re.S):
        buf += piece
        if piece == ";" and (sqlite3.complete_statement(buf)):
            out.append(buf)
            buf = ""
    return [s for s in out + [buf] if re.sub(r"--[^\n]*|/\*.*?\*/|[;\s]", "", s, flags=re.S)]


def first_word(sql):
    m = re.match(r"(?:\s|--[^\n]*\n|/\*.*?\*/)*(\w+)", sql, flags=re.S)
    return m.group(1).upper() if m else ""


def run_sql(code, con, res):
    for sql in statements(code):
        word = first_word(sql)
        try:
            cur = con.execute(sql)
            if cur.description:
                rows = cur.fetchall()
                if word == "EXPLAIN" and cur.description[-1][0] == "detail":
                    res.show(["plan"], [r[-1:] for r in rows])
                else:
                    res.show([c[0] for c in cur.description], rows)
            elif word in ("INSERT", "UPDATE", "DELETE"):
                res.out.append(f"{word}: {cur.rowcount} row{'s' * (cur.rowcount != 1)}")
            else:
                res.out.append(f"{word}: OK")
        except sqlite3.Error as e:
            raise Bad(explain(e))
    if con.in_transaction:
        res.out.append("(open transaction: no COMMIT yet)")


# ---------- shared small parser ----------
TOK = re.compile(r"""\s*(?:(?P<num>\d+(?:\.\d+)?)|(?P<str>'[^']*'|"[^"]*")|(?P<name>[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)?)|(?P<op><-|->|>=|<=|<>|!=|[^\s\w]))""")
SAME = {"<-": "←", "->": "→", ">=": "≥", "<=": "≤", "<>": "≠", "!=": "≠", "^": "∧", "&": "∧", "~": "¬", "∞": "⋈", "α": "⋉", "Π": "π", "∏": "π", "Σ": "σ", "∑": "σ", "-": "−", "–": "−", "→": "→", "∣": "|", "∊": "∈", "⟨": "<", "⟩": ">", "⇒": "→", "*": "*"}
WORD = {"AND": "∧", "OR": "∨", "NOT": "¬", "IN": "∈", "EXISTS": "∃", "FORALL": "∀"}
CMP = {"=": lambda a, b: a == b, "≠": lambda a, b: a != b, "<": lambda a, b: a < b, ">": lambda a, b: a > b, "≤": lambda a, b: a <= b, "≥": lambda a, b: a >= b}
FLIP = {"=": "≠", "≠": "=", "<": "≥", "≥": "<", ">": "≤", "≤": ">"}
GREEK = re.compile(r"([σπρδΠΣα])(?=[A-Za-z_])")


def tokens(text):
    text = GREEK.sub(r"\1 ", re.sub(r"--[^\n]*", "", text)).replace("“", '"').replace("”", '"')
    out, i = [], 0
    while text[i:].strip():
        greek = re.match(r"\s*([σπρδΠΣα])", text[i:])
        if greek:
            out.append(("op", SAME.get(greek[1], greek[1])))
            i += greek.end()
            continue
        m = TOK.match(text, i)
        if not m:
            raise Bad(f"این بخش خوانده نشد: {text[i:i + 15].strip()}")
        k, v = m.lastgroup, m.group(m.lastgroup)
        if k == "name" and v.upper() in WORD:
            k, v = "op", WORD[v.upper()]
        elif k == "op":
            v = SAME.get(v, v)
        elif k == "num":
            v = float(v) if "." in v else int(v)
        elif k == "str":
            v = v[1:-1]
        out.append((k, v))
        i = m.end()
    return out


class P:
    """Reads values and conditions; ('and'|'or'|'imp', a, b), ('not', a), ('cmp', op, x, y), values ('val'|'ref'|'ari')."""

    def __init__(self, text):
        self.t, self.i = tokens(text), 0

    def peek(self, v=None, k="op"):
        if self.i >= len(self.t):
            return None if v is None else False
        return self.t[self.i] if v is None else self.t[self.i] == (k, v)

    def take(self, v=None):
        if self.i >= len(self.t):
            raise Bad("عبارت نصفه مانده" + (f"؛ اینجا «{v}» لازم بود." if v else "."))
        tok = self.t[self.i]
        if v is not None and tok != ("op", v):
            raise Bad(f"اینجا «{v}» لازم بود، ولی «{tok[1]}» آمده.")
        self.i += 1
        return tok

    def eat(self, v):
        if self.peek(v):
            self.i += 1
            return True
        return False

    def name(self):
        k, v = self.take()
        if k != "name":
            raise Bad(f"اینجا یک اسم لازم بود، ولی «{v}» آمده.")
        return v

    def names(self):
        out = [self.name()]
        while self.eat(","):
            out.append(self.name())
        return out

    def value(self):
        left = self.term()
        while self.peek("+") or self.peek("−"):
            op = self.take()[1]
            left = ("ari", op, left, self.term())
        return left

    def term(self):
        left = self.unit()
        while self.peek("*") or self.peek("/"):
            op = self.take()[1]
            left = ("ari", op, left, self.unit())
        return left

    def unit(self):
        if self.eat("("):
            v = self.value()
            self.take(")")
            return v
        if self.eat("−"):
            return ("ari", "−", ("val", 0), self.unit())
        k, v = self.take()
        if k in ("num", "str"):
            return ("val", v)
        if k == "name":
            return ("val", None) if v.upper() == "NULL" else ("ref", v)
        raise Bad(f"اینجا یک مقدار یا اسم ستون لازم بود، ولی «{v}» آمده.")

    def cond(self):
        left = self.disj()
        return ("imp", left, self.cond()) if self.eat("→") else left

    def disj(self):
        left = self.conj()
        while self.eat("∨"):
            left = ("or", left, self.conj())
        return left

    def conj(self):
        left = self.atom()
        while self.eat("∧"):
            left = ("and", left, self.atom())
        return left

    def atom(self):
        if self.eat("¬"):
            return ("not", self.atom())
        if self.peek("("):
            at = self.i
            try:
                return self.compare()
            except Bad:
                self.i = at
            self.take("(")
            c = self.cond()
            self.take(")")
            return c
        return self.compare()

    def compare(self):
        a = self.value()
        k, op = self.take()
        if k != "op" or op not in CMP:
            raise Bad(f"اینجا یک علامت مقایسه (= < > ≤ ≥ ≠) لازم بود، ولی «{op}» آمده.")
        return ("cmp", op, a, self.value())


def compute(v, look):
    if v[0] == "val":
        return v[1]
    if v[0] == "ref":
        return look(v[1])
    a, b = compute(v[2], look), compute(v[3], look)
    if a is None or b is None:
        return None
    try:
        return {"+": a.__add__, "−": a.__sub__, "*": a.__mul__, "/": a.__truediv__}[v[1]](b)
    except (AttributeError, TypeError, ZeroDivisionError):
        raise Bad("این حساب روی این مقدارها ممکن نیست.")


def compare(op, a, b):
    """True, False or None (unknown, when one side is NULL)."""
    if a is None or b is None:
        return None
    if isinstance(a, str) != isinstance(b, str):
        if op in "=≠":
            return op == "≠"
        raise Bad(f"متن را با عدد مقایسه کرده‌ای: {cell(a)} {op} {cell(b)}")
    return CMP[op](a, b)


def truth(c, look):
    k = c[0]
    if k == "cmp":
        return compare(c[1], compute(c[2], look), compute(c[3], look))
    if k == "not":
        v = truth(c[1], look)
        return None if v is None else not v
    a, b = truth(c[1], look), truth(c[2], look)
    if k == "imp":
        a, k = (None if a is None else not a), "or"
    if k == "and":
        return False if a is False or b is False else None if a is None or b is None else True
    return True if a or b else None if a is None or b is None else False


def unique(rows):
    return list(dict.fromkeys(map(tuple, rows)))


def load(con):
    """{NAME: (name, columns, rows)} for the algebra, calculus and QBE engines."""
    out = {}
    for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY rowid").fetchall():
        cur = con.execute(f'SELECT * FROM "{t}"')
        out[t.upper()] = (t, [c[0] for c in cur.description], cur.fetchall())
    return out


def base(tabs, name):
    if name.upper() not in tabs:
        raise Bad(f"جدولی به اسم {name} نیست.")
    return tabs[name.upper()]


# ---------- relational algebra ----------
class Rel:
    def __init__(self, cols, rows):  # cols: [(names of the tables it comes from, column name)]
        self.cols, self.rows = cols, unique(rows)

    def find(self, ref):
        tab, _, col = ref.rpartition(".")
        hit = [i for i, (q, c) in enumerate(self.cols) if c.upper() == col.upper() and (not tab or tab.upper() in q)]
        if not hit:
            raise Bad(f"ستون {ref} در این رابطه نیست. ستون‌ها: {', '.join(c for _, c in self.cols)}")
        if len(hit) > 1:
            raise Bad(f"ستون {ref} مبهم است چون در دو جدول هست. با نقطه مشخص کن، مثل STUD.{col}")
        return hit[0]

    def tag(self, name):
        return Rel([(frozenset([name.upper()]), c) for _, c in self.cols], self.rows)

    def names(self):
        plain = [c for _, c in self.cols]
        return [c if plain.count(c) == 1 else f"{'/'.join(sorted(q))}.{c}" if q else c for q, c in self.cols]


class Algebra(P):
    def __init__(self, text, tabs):
        super().__init__(text)
        self.tabs = tabs

    def union(self):
        left = self.inter()
        while self.peek("∪") or self.peek("−"):
            left = self.sets(self.take()[1], left, self.inter())
        return left

    def inter(self):
        left = self.join()
        while self.eat("∩"):
            left = self.sets("∩", left, self.join())
        return left

    def sets(self, op, a, b):
        if len(a.cols) != len(b.cols):
            raise Bad(f"دو طرف {op} همتا نیستند: یکی {len(a.cols)} ستون دارد و دیگری {len(b.cols)}.")
        for i in range(len(a.cols)):
            kinds = {isinstance(r[i], str) for rel in (a, b) for r in rel.rows if r[i] is not None}
            if len(kinds) > 1:
                raise Bad(f"دو طرف {op} همتا نیستند: ستون {i + 1} در یکی متن است و در دیگری عدد.")
        bs = set(b.rows)
        rows = a.rows + b.rows if op == "∪" else [r for r in a.rows if (r in bs) == (op == "∩")]
        return Rel(a.cols, rows)

    def join(self):
        left = self.one()
        while any(self.peek(x) for x in "⋈×⋉÷"):
            op = self.take()[1]
            cond = None
            if op in "⋈×" and self.eat("["):
                cond = self.cond()
                self.take("]")
            right = self.one()
            if op == "÷":
                left = self.divide(left, right)
            elif op == "×" or cond:
                both = {(q, c.upper()) for q, c in left.cols} & {(q, c.upper()) for q, c in right.cols if q}
                if both:
                    raise Bad("یک جدول را دو بار آورده‌ای. با ρ به هر کدام یک اسم بده.")
                r = Rel(left.cols + right.cols, [x + y for x in left.rows for y in right.rows])
                left = self.where(r, cond) if cond else r
            else:
                left = self.natural(left, right, op == "⋉")
        return left

    @staticmethod
    def where(r, cond):
        return Rel(r.cols, [x for x in r.rows if truth(cond, lambda n: x[r.find(n)])])

    @staticmethod
    def natural(a, b, semi):
        pairs = []
        for j, (q, c) in enumerate(b.cols):
            hit = [i for i, (_, d) in enumerate(a.cols) if d.upper() == c.upper()]
            if len(hit) > 1:
                raise Bad(f"ستون {c} در سمت چپ دو بار آمده؛ پیوند طبیعی مبهم است.")
            pairs += [(hit[0], j)] if hit else []
        same = {j for _, j in pairs}
        rows, keep = [], [j for j in range(len(b.cols)) if j not in same]
        for x in a.rows:
            for y in b.rows:
                if all(x[i] is not None and x[i] == y[j] for i, j in pairs):
                    rows.append(x if semi else x + tuple(y[j] for j in keep))
        cols = [(q | frozenset().union(*(b.cols[j][0] for i2, j in pairs if i2 == i)), c) for i, (q, c) in enumerate(a.cols)]
        return Rel(a.cols, rows) if semi else Rel(cols + [b.cols[j] for j in keep], rows)

    @staticmethod
    def divide(a, b):
        idx = []
        for _, c in b.cols:
            hit = [i for i, (_, d) in enumerate(a.cols) if d.upper() == c.upper()]
            if not hit:
                raise Bad(f"پیش‌شرط تقسیم برقرار نیست: ستون {c} از جدول دوم در جدول اول نیست.")
            idx.append(hit[0])
        rest = [i for i in range(len(a.cols)) if i not in idx]
        if not rest:
            raise Bad("بعد از تقسیم هیچ ستونی نمی‌ماند. جدول اول باید ستون غیرمشترک هم داشته باشد.")
        groups = {}
        for r in a.rows:
            groups.setdefault(tuple(r[i] for i in rest), set()).add(tuple(r[i] for i in idx))
        return Rel([a.cols[i] for i in rest], [k for k, v in groups.items() if v >= set(b.rows)])

    def one(self):
        if self.eat("("):
            r = self.union()
            self.take(")")
            return r
        if self.eat("{"):
            rows = [self.row()]
            while self.eat(","):
                rows.append(self.row())
            self.take("}")
            return Rel([(frozenset(), f"c{i + 1}") for i in range(len(rows[0]))], rows)
        if self.eat("σ"):
            self.take("[")
            if self.i + 1 < len(self.t) and self.t[self.i + 1] == ("op", "←"):
                raise Bad("به‌روزرسانی (σ با ←) باید خودش یک دستور جدا باشد، نه داخل عبارت دیگر.")
            c = self.cond()
            self.take("]")
            return self.where(self.arg(), c)
        if self.eat("π"):
            self.take("[")
            names = self.names()
            self.take("]")
            r = self.arg()
            idx = [r.find(n) for n in names]
            return Rel([r.cols[i] for i in idx], [tuple(x[i] for i in idx) for x in r.rows])
        if self.eat("ρ"):
            self.take("[")
            n = self.name()
            self.take("]")
            return self.arg().tag(n)
        k, v = self.take()
        if k != "name":
            raise Bad(f"اینجا اسم جدول یا یک عملگر لازم بود، ولی «{v}» آمده.")
        t, cols, rows = base(self.tabs, v)
        return Rel([(frozenset([t.upper()]), c) for c in cols], rows)

    def arg(self):
        self.take("(")
        r = self.union()
        self.take(")")
        return r

    def row(self):
        close = ")" if self.eat("(") else ">" if self.eat("<") else None
        if not close:
            raise Bad("هر سطر ثابت را بین < و > بنویس، مثل {<1, 'a'>}")
        vals = [compute(self.value(), lambda n: self.nope(n))]
        while self.eat(","):
            vals.append(compute(self.value(), lambda n: self.nope(n)))
        self.take(close)
        return tuple(vals)

    @staticmethod
    def nope(n):
        raise Bad(f"{n} مقدار نیست. متن را بین کوتیشن بنویس: '{n}'")

    def update(self):
        """σ[Col ← value](σ[cond](TABLE)): changes the rows of the base table itself."""
        self.take("σ")
        self.take("[")
        sets = []
        while True:
            c = self.name()
            self.take("←")
            sets.append((c, self.value()))
            if not self.eat(","):
                break
        self.take("]")
        rest = [v for k, v in self.t[self.i:] if k == "name" and v.upper() in self.tabs]
        r = self.arg()
        if not rest or [c for _, c in r.cols] != base(self.tabs, rest[-1])[1]:
            raise Bad("داخل پرانتز به‌روزرسانی باید فقط یک جدول، یا σ روی یک جدول باشد.")
        t, cols, rows = base(self.tabs, rest[-1])
        hit = set(r.rows)

        def new(x):
            y = list(x)
            for c, v in sets:
                y[r.find(c)] = compute(v, lambda n: x[r.find(n)])
            return tuple(y)
        self.tabs[t.upper()] = (t, cols, [new(x) if x in hit else x for x in rows])
        return t, len([x for x in rows if x in hit])


def run_ra(code, con, res):
    tabs = load(con)
    lines, buf, deep = [], "", 0
    for line in re.sub(r"--[^\n]*", "", code).split("\n"):  # a statement goes on while a bracket is open or an operator hangs
        buf += " " + line
        deep = sum(buf.count(x) for x in "([{") - sum(buf.count(x) for x in ")]}")
        if buf.strip() and deep <= 0 and not re.search(r"[∪∩−×⋈⋉÷←∧∨∞α-]\s*$", buf):
            if re.match(r"\s*([∪∩−×⋈⋉÷∞]|-(?!-))", line) and lines:
                buf = lines.pop() + buf
            lines.append(buf)
            buf = ""
    if buf.strip():
        lines.append(buf)
    if not lines:
        raise Bad("هنوز عبارتی ننوشته‌ای.")
    for n, line in enumerate(lines):
        p = Algebra(line, tabs)
        end = n == len(lines) - 1
        if p.peek("σ") and len(p.t) > 3 and p.t[3] == ("op", "←"):
            t, k = p.update()
            res.out.append(f"{t}: {k} row{'s' * (k != 1)} changed")
            if end:
                res.show(tabs[t.upper()][1], tabs[t.upper()][2], t)
        elif len(p.t) > 1 and p.t[0][0] == "name" and p.t[1] == ("op", "←"):
            name = p.name()
            p.take("←")
            r = p.union()
            old = tabs.get(name.upper())
            if old and name.upper() in ORDER:
                if len(old[1]) != len(r.cols):
                    raise Bad(f"ستون‌های سمت راست با جدول {old[0]} همتا نیست.")
                name, cols = old[0], old[1]
            else:
                cols = [c.split(".")[-1] for c in r.names()]
                if len(set(cols)) < len(cols):
                    cols = [c.replace(".", "_") for c in r.names()]
            tabs[name.upper()] = (name, cols, r.rows)
            res.show(cols, r.rows, name, LIMIT if end else 6)
        else:
            r = p.union()
            res.show(r.names(), r.rows)
        if p.i < len(p.t):
            raise Bad(f"بعد از پایان عبارت، «{p.t[p.i][1]}» اضافه است.")
    res.state = tabs


# ---------- domain relational calculus ----------
class Calculus(P):
    """{<x, y> | formula} with ∃ x, y (…), ∀ x (…), <x, …> ∈ TABLE, comparisons, ∧ ∨ ¬ →."""

    def __init__(self, text, tabs):
        super().__init__(text)
        self.tabs = tabs
        self.taken = {t for t in tabs} | {c.upper() for t in tabs.values() for c in t[1]}

    def var(self):
        v = self.name()
        if v.upper() in self.taken:
            raise Bad(f"{v} اسم یک جدول یا ستون است و نمی‌تواند اسم متغیر باشد. اسم دیگری بگذار.")
        return v

    def vars(self):
        out = [self.var()]
        while self.eat(","):
            out.append(self.var())
        return out

    def query(self):
        self.take("{")
        self.take("<")
        head = self.vars()
        self.take(">")
        self.take("|")
        f = self.cond()
        self.take("}")
        return head, f

    def atom(self):
        if self.eat("¬"):
            return ("not", self.atom())
        for q, k in (("∃", "ex"), ("∀", "all")):
            if self.eat(q):
                vs = self.vars()
                if not (self.peek("(") or self.peek("∃") or self.peek("∀")):
                    raise Bad(f"بعد از متغیرهای {q} یک پرانتز باز کن.")
                return (k, vs, self.atom())
        if self.eat("<"):
            items = [self.value()]
            while self.eat(","):
                items.append(self.value())
            self.take(">")
            self.take("∈")
            t = base(self.tabs, self.name())
            if len(t[1]) != len(items):
                raise Bad(f"جدول {t[0]} {len(t[1])} ستون دارد ({', '.join(t[1])}) ولی چندتایی تو {len(items)} جزء دارد.")
            return ("in", items, t)
        if self.peek("("):
            self.take("(")
            c = self.cond()
            self.take(")")
            return c
        return self.compare()


def neg(f):
    k = f[0]
    if k == "not":
        return f[1]
    if k == "cmp":
        return ("cmp", FLIP[f[1]], f[2], f[3])
    if k == "and":
        return ("or", neg(f[1]), neg(f[2]))
    if k == "or":
        return ("and", neg(f[1]), neg(f[2]))
    if k == "imp":
        return ("and", f[1], neg(f[2]))
    if k == "all":
        return ("ex", f[1], neg(f[2]))
    return ("not", f)


def refs(v):
    return {v[1]} if v[0] == "ref" else set() if v[0] == "val" else refs(v[2]) | refs(v[3])


def free(f):
    k = f[0]
    if k == "cmp":
        return refs(f[2]) | refs(f[3])
    if k == "in":
        return set().union(*map(refs, f[1]))
    if k in ("ex", "all"):
        return free(f[2]) - set(f[1])
    if k == "not":
        return free(f[1])
    return free(f[1]) | free(f[2])


class Unsafe(Bad):
    pass


def unsafe(vs):
    return Unsafe(f"متغیر {', '.join(sorted(vs))} به هیچ جدولی وصل نیست، پس بی‌نهایت مقدار می‌تواند بگیرد. آن را با ∈ به یک جدول وصل کن. (برای «همه» از شکل ∀ x (… ∈ T → شرط) استفاده کن.)")


def conjuncts(f):
    return conjuncts(f[1]) + conjuncts(f[2]) if f[0] == "and" else [f]


def solve(f, env):
    """All ways to extend env (a dict of variables) that make f true."""
    k = f[0]
    if k == "and":
        parts = conjuncts(f)
        ready = None
        for want in (lambda p: p[0] == "cmp" and free(p) <= env.keys(), lambda p: p[0] == "in",
                     lambda p: p[0] == "cmp" and p[1] == "=" and any(a[0] == "ref" and refs(b) <= env.keys() for a, b in ((p[2], p[3]), (p[3], p[2]))),
                     lambda p: p[0] in ("ex", "or"), lambda p: free(p) <= env.keys()):
            ready = next((p for p in parts if want(p)), None)
            if ready:
                break
        if not ready:
            raise unsafe(set().union(*map(free, parts)) - env.keys())
        rest = [p for p in parts if p is not ready]
        for e in solve(ready, env):
            if rest:
                yield from solve(rest[0] if len(rest) == 1 else _and(rest), e)
            else:
                yield e
    elif k == "or":
        yield from solve(f[1], env)
        yield from solve(f[2], env)
    elif k == "imp":
        yield from solve(("or", neg(f[1]), f[2]), env)
    elif k == "in":
        for row in f[2][2]:
            e = dict(env)
            for v, x in zip(f[1], row):
                if v[0] == "ref" and v[1] not in e:
                    e[v[1]] = x
                elif refs(v) - e.keys():
                    raise unsafe(refs(v) - e.keys())
                elif not compare("=", compute(v, e.get), x):
                    break
            else:
                yield e
    elif k == "cmp":
        for a, b in ((f[2], f[3]), (f[3], f[2])):
            if f[1] == "=" and a[0] == "ref" and a[1] not in env and refs(b) <= env.keys():
                yield {**env, a[1]: compute(b, env.get)}
                return
        if free(f) - env.keys():
            raise unsafe(free(f) - env.keys())
        if compare(f[1], compute(f[2], env.get), compute(f[3], env.get)):
            yield env
    elif k == "ex":
        inner = {v: x for v, x in env.items() if v not in f[1]}
        seen = set()
        for e in solve(f[2], inner):
            out = {**env, **{v: x for v, x in e.items() if v not in f[1]}}
            key = tuple(sorted(out.items(), key=lambda p: p[0]))
            if key not in seen:
                seen.add(key)
                yield out
    else:  # "not", "all": only a test, every free variable must already have a value
        if free(f) - env.keys():
            raise unsafe(free(f) - env.keys())
        g = ("ex", f[1], neg(f[2])) if k == "all" else f[1]
        if next(solve(g, env), None) is None:
            yield env


def _and(parts):
    out = parts[0]
    for p in parts[1:]:
        out = ("and", out, p)
    return out


def run_drc(code, con, res):
    tabs = load(con)
    for part in re.findall(r"\{.*?\}|[^{}\s][^{}]*", re.sub(r"--[^\n]*", "", code), flags=re.S) or [""]:
        p = Calculus(part, tabs)
        head, f = p.query()
        extra = free(f) - set(head)
        if extra:
            raise Bad(f"متغیر {', '.join(sorted(extra))} نه در خروجی است و نه با ∃ یا ∀ معرفی شده.")
        rows = []
        for e in solve(f, {}):
            if set(head) - e.keys():
                raise unsafe(set(head) - e.keys())
            rows.append(tuple(e[v] for v in head))
        res.show(head, unique(rows))
    res.state = tabs


# ---------- query by example ----------
def qbe_cell(text, col):
    """(command, order, test, value): test is a condition on the column, value the thing after U. or a bare variable or constant."""
    text = text.strip()
    m = re.match(r"([PIDUpidu])\s*\.\s*", text)
    cmd = m.group(1).upper() if m else ""
    text = text[m.end():] if m else text
    if not text:
        return cmd, None, None
    p = P(text)
    if p.peek() and p.peek()[0] == "op" and p.peek()[1] in CMP:
        op = p.take()[1]
        return cmd, ("cmp", op, ("ref", col), p.value()), None
    v = p.value()
    if p.peek() and p.peek()[1] in CMP:
        op = p.take()[1]
        return cmd, ("cmp", op, v, p.value()), v
    if p.i < len(p.t):
        raise Bad(f"خانه‌ی «{text}» خوانده نشد.")
    return cmd, None, v


def run_qbe(code, con, res):
    tabs = load(con)
    grids = []
    for block in re.split(r"\n\s*\n", re.sub(r"--[^\n]*", "", code).strip()):
        lines = [[c.strip() for c in l.strip("\r").split("|")] for l in block.split("\n") if l.strip()]
        if lines:
            grids.append((lines[0][0], [c for c in lines[0][1:]], lines[1:]))
    rows, conds, output = [], [], None
    for name, cols, body in grids:
        while cols and not cols[-1]:
            cols.pop()
        if name.upper() in ("CONDITIONS", "CONDITION"):
            conds += [P(c).cond() for line in ([cols] if cols else []) + body for c in line if c]
            continue
        known = tabs.get(name.upper())
        if known and [c.upper() for c in cols] != [c.upper() for c in known[1]]:
            raise Bad(f"سرستون‌های {name} باید این باشند: {' | '.join(known[1])}")
        for line in body:
            line = line + [""] * (len(cols) + 1 - len(line))
            if len(line) > len(cols) + 1 and any(line[len(cols) + 1:]):
                raise Bad(f"یک سطر از {name} خانه‌ی اضافه دارد. هر خانه با | جدا می‌شود.")
            if not any(line):
                continue
            head = line[0].strip().upper().replace(" ", "")
            minus = head.startswith("¬")
            head = head.lstrip("¬")
            if head not in ("", "P.", "I.", "D."):
                raise Bad(f"زیر اسم جدول فقط P. یا I. یا D. (یا ¬) می‌آید، نه «{line[0]}».")
            cells = [qbe_cell(c, f"@{len(rows)}.{col}") for c, col in zip(line[1:], cols)]
            for (cmd, _, _), col in zip(cells, cols):
                if cmd in ("I", "D"):
                    raise Bad(f"{cmd}. روی کل سطر کار می‌کند و باید زیر اسم جدول بیاید، نه زیر {col}.")
            if not known:
                if output or head != "P.":
                    raise Bad(f"جدول {name} در پایگاه داده نیست. اگر جدول خروجی است، زیر اسمش P. بگذار و فقط یکی داشته باش.")
                output = (cols, [c[2] for c in cells])
                continue
            rows.append(dict(t=known, cols=cols, head=head, minus=minus, cells=cells, n=len(rows)))
    if not rows:
        raise Bad("هنوز چیزی در جدول‌ها ننوشته‌ای.")

    def row_vars(r):
        return {v for _, t, x in r["cells"] for v in ((free(t) if t else set()) | (refs(x) if x else set())) if not v.startswith("@")}
    comps = []  # rows that share a variable belong together (AND); separate groups are OR
    for r in rows:
        r["vars"] = row_vars(r)
        join = [c for c in comps if any(r["vars"] & x["vars"] for x in c)]
        comps = [c for c in comps if c not in join] + [sum(join, []) + [r]]
    if output:
        comps = [rows]

    def envs(group):
        found = [{}]
        inserts = [r for r in group if r["head"] == "I."]
        order = sorted((r for r in group if r not in inserts), key=lambda r: r["minus"])
        mine = set().union(*(r["vars"] for r in group))
        tests = [t for r in order if not r["minus"] for _, t, _ in r["cells"] if t] + [c for c in conds if free(c) & mine]

        def match(r, env):
            for row in r["t"][2]:
                e = dict(env)
                e["@row", r["n"]] = row
                for (cmd, test, v), x, col in zip(r["cells"], row, r["cols"]):
                    e[f"@{r['n']}.{col}"] = x
                    if cmd == "U" or v is None:
                        continue
                    if v[0] == "ref" and v[1] not in e:
                        e[v[1]] = x
                    elif not compare("=", compute(v, lambda n: look(e, n)), x):
                        break
                else:
                    yield e
        for r in order:
            if r["minus"]:
                bad = [t for _, t, _ in r["cells"] if t]
                found = [e for e in found if not any(all(truth(t, lambda n: look(m, n)) for t in bad) for m in match(r, e))]
            else:
                found = [m for e in found for m in match(r, e)]
        return [e for e in found if all(truth(t, lambda n: look(e, n)) for t in tests)]

    def look(e, n):
        if n not in e:
            raise Bad(f"متغیر {n} در هیچ ستونی از جدول‌ها مقدار نگرفته. اگر متن است، بین کوتیشن بگذار.")
        return e[n]

    printed, changes = None, []
    for group in comps:
        if output:
            cols, vals = output
            if any(v is None for v in vals):
                raise Bad("هر ستون جدول خروجی باید یک متغیر داشته باشد.")
            printed = (cols, [tuple(compute(v, lambda n: look(e, n)) for v in vals) for e in envs(group)])
            continue
        picks = [(r["n"], c) for r in group for c, (cmd, _, _) in zip(r["cols"], r["cells"]) if cmd == "P" or r["head"] == "P."]
        writes = [r for r in group if r["head"] in ("I.", "D.") or any(c[0] == "U" for c in r["cells"])]
        if picks:
            if len({n for n, _ in picks}) > 1 and len({r["t"][0] for r in group for n, _ in picks if r["n"] == n}) > 1:
                raise Bad("خروجی از دو جدول است. یک جدول خروجی بساز و متغیرها را آنجا P. کن.")
            cols = [c for _, c in picks]
            if printed and printed[0] != cols:
                raise Bad("سطرهای P. ستون‌های یکسان ندارند.")
            got = [tuple(e[f"@{n}.{c}"] for n, c in picks) for e in envs(group)]
            printed = (cols, (printed[1] if printed else []) + got)
        elif writes:
            changes.append((group, writes, envs(group)))
        else:
            raise Bad("هیچ دستوری (P. یا I. یا D. یا U.) برای این سطر نگذاشته‌ای، یا متغیر مشترکی آن را به بقیه وصل نمی‌کند.")
    if printed:
        res.show(printed[0], unique(printed[1]))
    touched = {}
    for group, writes, found in changes:
        for r in writes:
            t = r["t"][0]
            ch = touched.setdefault(t.upper(), dict(new=[], gone=set(), sets={}, n=0))
            for e in found:
                if r["head"] == "I.":
                    ch["new"].append(tuple(None if v is None else compute(v, lambda n: look(e, n)) for _, _, v in r["cells"]))
                elif r["head"] == "D.":
                    ch["gone"].add(e["@row", r["n"]])
                else:
                    for i, (cmd, _, v) in enumerate(r["cells"]):
                        if cmd == "U":
                            if v is None:
                                raise Bad("بعد از U. مقدار تازه را بنویس.")
                            ch["sets"].setdefault(e["@row", r["n"]], {})[i] = compute(v, lambda n: look(e, n))
    for key, ch in touched.items():
        t, cols, old = tabs[key]
        new = [tuple(ch["sets"].get(r, {}).get(i, x) for i, x in enumerate(r)) for r in old if r not in ch["gone"]] + ch["new"]
        tabs[key] = (t, cols, new)
        res.out.append(f"{t}: {len(ch['new'])} inserted, {len(ch['gone'])} deleted, {len(ch['sets'])} updated")
        res.show(cols, new, t)
    res.state = tabs


# ---------- functional dependencies and normal forms ----------
def attrs(s):
    s = s.strip().strip("(){}")
    return frozenset(x for x in (re.split(r"[\s,]+", s) if re.search(r"[\s,]", s) else [s] if re.search(r"[a-z]", s) else list(s)) if x)


def fds(text):
    out = []
    for part in re.split(r"[;\n]|,(?=[^,;\n]*(?:->|→))", text.strip().strip("{}")):
        if part.strip():
            a, arrow, b = part.replace("→", "->").partition("->")
            if not arrow or not attrs(a) or not attrs(b):
                raise Bad(f"وابستگی «{part.strip()}» خوانده نشد. شکل درست: AB -> C")
            out.append((attrs(a), attrs(b)))
    return out


def F(x):
    return fds(x) if isinstance(x, str) else x


def A(x):
    return attrs(x) if isinstance(x, str) else frozenset(x)


def closure(x, f, steps=None):
    have, f = set(A(x)), F(f)
    while True:
        for a, b in f:
            if a <= have and not b <= have:
                if steps is not None:
                    steps.append((a, b, frozenset(have | b)))
                have |= b
                break
        else:
            return frozenset(have)


def keys(r, f):
    r, f, out = A(r), F(f), []
    for n in range(1, len(r) + 1):
        for c in itertools.combinations(sorted(r), n):
            if not any(k <= set(c) for k in out) and closure(c, f) >= r:
                out.append(frozenset(c))
    return out


def cover(f):
    """A minimal cover: one attribute on the right, nothing extra on the left, no dependency that follows from the others."""
    g = list(dict.fromkeys((a, frozenset([x])) for a, b in F(f) for x in sorted(b) if x not in a))
    for i, (a, b) in enumerate(g):
        for x in sorted(a):
            if len(a) > 1 and b <= closure(a - {x}, g):
                a = a - {x}
                g[i] = (a, b)
    g = list(dict.fromkeys(g))
    for d in list(g):
        rest = [x for x in g if x != d]
        if d[1] <= closure(d[0], rest):
            g = rest
    return g


def project(s, f):
    s, out = A(s), []
    for n in range(1, len(s)):
        for c in itertools.combinations(sorted(s), n):
            b = (closure(c, f) & s) - set(c)
            if b:
                out.append((frozenset(c), b))
    return out


def nf(r, f):
    """The highest normal form of r (1NF, 2NF, 3NF or BCNF) and the dependencies that stop it."""
    r = A(r)
    g = project(r, F(f))
    ks = keys(r, g)
    small = lambda ds: [(a, x) for a, x in ds if not any(b < a and y == x for b, y in ds)]
    prime = frozenset().union(*ks)
    single = [(a, x) for a, b in g for x in sorted(b)]
    part = [(a, x) for a, x in single if x not in prime and any(a < k for k in ks)]
    if part:
        return "1NF", small(part)
    third = [(a, x) for a, x in single if x not in prime and not closure(a, g) >= r]
    if third:
        return "2NF", small(third)
    bc = [(a, x) for a, x in single if not closure(a, g) >= r]
    return ("3NF", small(bc)) if bc else ("BCNF", [])


def lossless(r, parts, f):
    """The chase test."""
    r, parts, f = sorted(A(r)), [A(p) for p in parts], F(f)
    t = [{x: x if x in p else f"{x}{i}" for x in r} for i, p in enumerate(parts)]
    changed = True
    while changed:
        changed = False
        for a, b in f:
            for u, v in itertools.combinations(t, 2):
                if all(u[x] == v[x] for x in a):
                    for x in b:
                        if x in u and u[x] != v[x]:
                            old, new = (u[x], v[x]) if v[x] == x else (v[x], u[x])
                            for row in t:
                                if row[x] == old:
                                    row[x] = new
                            changed = True
    return any(all(row[x] == x for x in r) for row in t)


def keeps(parts, f):
    g = [d for p in parts for d in project(p, F(f))]
    return all(b <= closure(a, g) for a, b in F(f))


def equal(f, g):
    f, g = F(f), F(g)
    return all(b <= closure(a, g) for a, b in f) and all(b <= closure(a, f) for a, b in g)


def S(x):
    x = sorted(x)
    return ("" if all(len(i) == 1 for i in x) else ",").join(x)


def D(d):
    return f"{S(d[0])} -> {S(d[1])}"


LEVEL = ["1NF", "2NF", "3NF", "BCNF"]


def run_fd(code, con, res):
    """R(A,B,…) and F: … first, then: closure X | keys | cover | nf | split R1(…) R2(…) | equal: other set"""
    r, f = None, []
    res.split = res.equal = None
    for line in re.sub(r"(--(?!>)|#)[^\n]*", "", code).split("\n"):
        line = line.strip()
        if not line:
            continue
        m = re.match(r"R\s*(?:=\s*)?\((.*)\)$", line)
        word = line.split()[0].rstrip(":=").lower()
        if m:
            r = attrs(m.group(1))
            continue
        if word == "f":
            f = fds(line.split(":" if ":" in line else "=", 1)[-1])
            r = r or frozenset().union(*(a | b for a, b in f))
            continue
        if not f:
            raise Bad("اول وابستگی‌ها را بنویس، مثل F: A -> B, B -> C")
        extra = frozenset().union(*(a | b for a, b in f)) - r
        if extra:
            raise Bad(f"صفت {S(extra)} در F هست ولی در R نیست.")
        rest = line[len(word):].strip(" :")
        if word == "closure":
            steps = []
            end = closure(rest, f, steps)
            res.out.append(f"start: {S(attrs(rest))}")
            res.out += [f"use {D((a, b))}  =>  {S(h)}" for a, b, h in steps]
            res.out.append(f"{S(attrs(rest))}+ = {S(end)}" + ("  (all of R: a superkey)" if end >= r else f"  (missing: {S(r - end)})"))
        elif word == "keys":
            res.out.append("candidate keys: " + ", ".join(map(S, keys(r, f))))
        elif word == "cover":
            res.out.append("minimal cover: " + ", ".join(map(D, cover(f))))
        elif word == "equal":
            res.equal = fds(rest)
            res.out.append("equivalent: " + ("yes" if equal(f, rest) else "no"))
        elif word == "nf":
            level, why = nf(r, f)
            res.out.append(f"highest normal form: {level}" + ("   problem: " + ", ".join(f"{S(a)} -> {x}" for a, x in why[:4]) if why else ""))
        elif word == "split":
            named = re.findall(r"(\w*)\s*\(([^)]*)\)", rest)
            parts = [attrs(x) for _, x in named]
            if not parts:
                raise Bad("جدول‌ها را این‌طور بنویس: split R1(A,B) R2(B,C)")
            for p in parts:
                if p - r:
                    raise Bad(f"صفت {S(p - r)} در R نیست.")
            res.split = (r, f, parts)
            for (name, cols), p in zip(named, parts):
                res.out.append(f"{name}({', '.join(sorted(p, key=cols.index))})  key: {', '.join(map(S, keys(p, project(p, f))))}  {nf(p, f)[0]}")
            miss = r - frozenset().union(*parts)
            res.out.append(("missing attributes: " + S(miss)) if miss else "lossless join: " + ("yes" if lossless(r, parts, f) else "NO"))
            res.out.append("dependencies kept: " + ("yes" if keeps(parts, f) else "NO"))
        else:
            raise Bad(f"دستور «{word}» را نمی‌شناسم. دستورها: closure، keys، cover، nf، equal، split")
    res.r, res.f = r, f


# ---------- running and checking ----------
ENGINE = dict(sql=run_sql, ra=run_ra, drc=run_drc, qbe=run_qbe, fd=run_fd)


def go(kind, code, opts="", which=1):
    con, res = connect(which, "blank" in opts.split()), Result()
    err = None
    try:
        ENGINE[kind](code, con, res)
    except Bad as e:
        err = str(e)
    except RecursionError:
        err = "عبارت خیلی تودرتو است."
    return res, con, err


def run(kind, code, opts=""):
    res, _, err = go(kind, code, opts)
    return "\n".join(res.out), err


def flat(rows):
    return [tuple(round(x, 6) if isinstance(x, float) else x for x in r) for r in rows]


def differ(mine, want, ordered, named):
    """None when two tables agree, else what is wrong."""
    if want is None:
        return None
    if mine is None:
        return "کدت هیچ جدولی نشان نداد."
    (mc, mr), (wc, wr) = mine, want
    if len(mc) != len(wc):
        return f"تعداد ستون‌ها باید {len(wc)} باشد ({', '.join(wc)})، ولی {len(mc)} است."
    mr, wr = flat(mr), flat(wr)
    if named and [c.upper() for c in mc] != [c.upper() for c in wc] and sorted(c.upper() for c in mc) == sorted(c.upper() for c in wc):
        idx = [[c.upper() for c in mc].index(c.upper()) for c in wc]
        mr = [tuple(r[i] for i in idx) for r in mr]
    key = lambda r: [(x is None, isinstance(x, str), x if x is not None else 0) for x in r]
    if sorted(mr, key=key) == sorted(wr, key=key):
        return "سطرها درست‌اند ولی ترتیبشان نه. ORDER BY را نگاه کن." if ordered and mr != wr else None
    if len(mr) != len(wr):
        if set(mr) == set(wr):
            return "سطرها درست‌اند ولی تعداد تکرارشان نه. به DISTINCT فکر کن."
        return f"جواب باید {len(wr)} سطر داشته باشد، ولی مال تو {len(mr)} سطر دارد."
    return "تعداد سطرها درست است ولی مقدارها فرق دارند. ستون‌ها و ترتیبشان را هم نگاه کن."


def check(kind, code, part):
    """Same result as the sample answer, on the visible data and on second(). Extra lines in "test":
    "? query" compare after running; "ok stmt" must work, "no stmt" must fail; "uses WORD"; "not WORD"; "level 3NF" and "single 3" (fd)."""
    opts, tests = part.get("opts", ""), [t for t in (part.get("test") or "").strip().split("\n") if t.strip()]
    res, con, err = go(kind, code, opts)
    out = "\n".join(res.out)
    if err:
        return out, err, None
    plain = re.sub(r"--[^\n]*|'[^']*'", " ", code).upper()
    for t in tests:
        word, _, arg = t.partition(" ")
        if word == "uses" and not re.search(rf"(?<!\w){re.escape(arg.upper())}(?!\w)", plain):
            return out, None, f"در این تمرین باید از {arg} استفاده کنی."
        if word == "not" and re.search(rf"(?<!\w){re.escape(arg.upper())}(?!\w)", plain):
            return out, None, f"این بار بدون {arg} حلش کن."
    if kind == "fd":
        level = next((t.split()[1] for t in tests if t.startswith("level")), None)
        single = next((int(t.split()[1]) for t in tests if t.startswith("single")), None)
        if not level:
            want, _, _ = go(kind, part["sol"], opts)
            if (res.r, True) != (want.r, equal(res.f, want.f)):
                return out, None, "R یا وابستگی‌های F با صورت سؤال نمی‌خواند. هر جمله‌ی داستان را دوباره با F مقایسه کن."
            if single and (not res.equal or len(res.equal) > single or any(len(b) > 1 for _, b in res.equal)):
                return out, None, f"جلوی equal: حداکثر {single} وابستگی بنویس و سمت راست هر کدام فقط یک صفت باشد."
            have = {x.split("  (")[0] for x in res.out}
            miss = [x for x in want.out if not x.startswith(("use ", "start")) and x.split("  (")[0] not in have]
            return out, None, True if not miss else "هنوز همه‌ی خواسته‌ها در خروجی نیست."
        if not res.split:
            return out, None, "جدول‌هایت را با split بنویس."
        sol, _, _ = go(kind, part["sol"], opts)
        r, f, parts = res.split
        if r != sol.split[0] or not equal(f, sol.split[1]):
            return out, None, "R یا وابستگی‌های F با صورت سؤال نمی‌خواند."
        if r - frozenset().union(*parts):
            return out, None, f"صفت {S(r - frozenset().union(*parts))} در هیچ جدولی نیست."
        for p in parts:
            if LEVEL.index(nf(p, f)[0]) < LEVEL.index(level):
                return out, None, f"جدول ({', '.join(sorted(p))}) هنوز {level} نیست."
        if not lossless(r, parts, f):
            return out, None, "این شکستن اطلاعات را خراب می‌کند: با پیوند دوباره‌ی جدول‌ها سطر اضافه ساخته می‌شود. ستون مشترک باید در یکی از دو جدول کلید باشد."
        if level != "BCNF" and not keeps(parts, f):
            return out, None, "یکی از وابستگی‌ها در هیچ جدولی نمانده."
        return out, None, True
    probes = [t[2:] for t in tests if t.startswith("? ")]
    for which in (1,) if "blank" in opts.split() else (1, 2):
        mine, mcon, err = (res, con, None) if which == 1 else go(kind, code, opts, 2)
        want, wcon, werr = go(kind, part["sol"], opts, which)
        if werr:
            raise RuntimeError(werr)
        note = "" if which == 1 else "\nروی داده‌ی نمونه درست بود، ولی با داده‌ی دیگری نه. نکند چیزی را از روی جدولِ جلوی چشمت نوشته‌ای، نه از روی صورت سؤال؟"
        if err:
            return out, None, err + note
        pairs = []
        for q in probes:
            if kind == "sql":
                one, two = Result(), Result()
                try:
                    run_sql(q, mcon, one)
                except Bad as e:
                    return out, None, f"بعد از اجرای کدت، این دستور کار نکرد: {q}\n{e}{note}"
                run_sql(q, wcon, two)
                pairs.append((one.last, two.last, "ORDER BY" in q.upper()))
            else:
                a, b = mine.state.get(q.strip().upper()), want.state[q.strip().upper()]
                pairs.append((a and a[1:], b[1:], False))
        if not probes and not any(t.startswith(("ok ", "no ")) for t in tests):
            pairs.append((mine.last, want.last, kind == "sql" and "ORDER BY" in re.sub(r"\([^()]*\)", "", part["sol"].upper())))
        for a, b, ordered in pairs:
            wrong = differ(a, b, ordered, kind != "sql")
            if wrong:
                return out, None, wrong + note
        for t in tests:
            word, _, sql = t.partition(" ")
            if word in ("ok", "no"):
                try:
                    run_sql(sql, mcon, Result())
                    if word == "no":
                        return out, None, f"این دستور باید رد شود، ولی پذیرفته شد: {sql}"
                except Bad as e:
                    if word == "ok":
                        return out, None, f"این دستور باید پذیرفته شود، ولی رد شد: {sql}\n{e}"
    return out, None, True
