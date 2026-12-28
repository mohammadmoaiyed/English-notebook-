"""Runs learner code and checks exercises. Used by comp/py-worker.js (in the browser) and tools/check_comp.py."""
import ast
import builtins
import io
import json
import math
import sys
import traceback

LIMIT = 60000


class Fail(Exception):
    """A check that did not pass; the message is shown to the learner."""


class TooMuch(Exception):
    pass


class Out(io.StringIO):
    def write(self, s):
        if self.tell() + len(s) > LIMIT:
            raise TooMuch()
        return super().write(s)


def execute(code, inputs=(), ns=None):
    """Run code with ready-made inputs. Returns (output, namespace, error or None)."""
    ns = {"__name__": "__main__"} if ns is None else ns
    left = list(inputs)
    buf = Out()

    def fake_input(prompt=""):
        buf.write(str(prompt))
        if not left:
            raise EOFError("ENB_NO_INPUT")
        value = left.pop(0)
        buf.write(value + "\n")
        return value

    old = sys.stdout, builtins.input
    sys.stdout, builtins.input = buf, fake_input
    err = None
    try:
        exec(compile(code, "<code>", "exec"), ns)
    except SystemExit:
        pass
    except BaseException as e:
        err = e
    finally:
        sys.stdout, builtins.input = old
    return buf.getvalue(), ns, err


def describe(e):
    line = None
    if isinstance(e, SyntaxError):
        line = e.lineno
    else:
        for f in traceback.extract_tb(e.__traceback__):
            if f.filename == "<code>":
                line = f.lineno
    msg = e.msg if isinstance(e, SyntaxError) else str(e)
    names = [c.__name__ for c in type(e).__mro__]
    return {"type": type(e).__name__, "base": names, "msg": msg or "", "line": line}


def show(v):
    s = repr(v)
    return s if len(s) < 200 else s[:200] + "…"


def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-9)
    if type(a) is type(b) and isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    return a == b


def norm(s):
    return "\n".join(" ".join(x.split()) for x in str(s).strip().split("\n") if x.strip())


def check(code, test, inputs=()):
    out, ns, err = execute(code, inputs)
    if err is not None:
        return out, err, None
    tree = ast.parse(code)

    def t(expr, want, near=None):
        """The expression, evaluated with the learner's names, must equal want."""
        try:
            got = eval(expr, ns)
        except NameError as e:
            raise Fail(f"اسم «{getattr(e, 'name', '') or e}» پیدا نشد. دقیقاً همین اسم را که در صورت تمرین آمده بساز.")
        except Exception as e:
            raise Fail(f"وقتی {expr} اجرا شد خطا داد: {type(e).__name__}: {e}")
        ok = math.isclose(got, want, abs_tol=near) if near and isinstance(got, (int, float)) else same(got, want)
        if not ok:
            extra = " (تابعت چیزی return نمی‌کند.)" if got is None and want is not None else ""
            raise Fail(f"برای {expr} باید {show(want)} بیاید، ولی {show(got)} آمد.{extra}")

    def raises(expr, exc):
        try:
            eval(expr, ns)
        except exc:
            return
        except Exception as e:
            raise Fail(f"{expr} باید خطای {exc.__name__} بدهد، ولی {type(e).__name__} داد.")
        raise Fail(f"{expr} باید خطای {exc.__name__} بدهد، ولی هیچ خطایی نداد.")

    def o(*parts, text=None):
        """Each part must be in the printed output."""
        have = norm(out if text is None else text)
        for p in parts:
            if norm(p) not in have:
                raise Fail(f"در خروجی باید «{p}» دیده شود. خروجی تو:\n{have[:300] or '(خالی)'}")

    def oeq(want):
        """The whole output must equal want (spaces at the ends do not matter)."""
        if norm(out) != norm(want):
            raise Fail(f"خروجی باید این باشد:\n{norm(want)}\nولی خروجی تو این است:\n{norm(out)[:300] or '(خالی)'}")

    def r(ins, *parts, no=None):
        """Run the program again with other inputs; "no" must not be printed."""
        o2, _, e2 = execute(code, ins)
        if e2 is not None:
            raise Fail(f"با ورودی {ins} خطا داد: {type(e2).__name__}: {e2 if str(e2) != 'ENB_NO_INPUT' else 'بیشتر از حد لازم input گرفتی'}")
        if no and norm(no) in norm(o2):
            raise Fail(f"با ورودی {ins} نباید «{no}» چاپ شود.")
        for p in parts:
            if norm(p) not in norm(o2):
                raise Fail(f"با ورودی {ins} باید «{p}» چاپ شود. خروجی تو:\n{norm(o2)[:300] or '(خالی)'}")

    def uses(node, msg):
        if not any(type(n).__name__ == node for n in ast.walk(tree)):
            raise Fail(msg)

    env = dict(t=t, o=o, oeq=oeq, r=r, uses=uses, raises=raises, out=out, src=code, ns=ns, Fail=Fail)
    try:
        exec(compile(test, "<test>", "exec"), env)
    except Fail as e:
        return out, None, str(e)
    except AssertionError as e:
        return out, None, str(e) or "هنوز درست نیست."
    except Exception as e:
        return out, None, f"هنوز کامل نیست ({type(e).__name__}: {e})."
    return out, None, True


def job(payload):
    p = json.loads(payload)
    if "db" in p:
        import db
        out, err, res = db.check(p["db"], p["code"], p) if p.get("sol") else (*db.run(p["db"], p["code"], p.get("opts", "")), None)
        return json.dumps({"db": p["db"], "out": out, "err": {"msg": err} if err else None, "check": res}, ensure_ascii=False)
    if "term" in p:
        from shell import session
        return json.dumps(session(p["setup"], p["term"], p["test"]), ensure_ascii=False)
    if p.get("test"):
        out, err, res = check(p["code"], p["test"], p.get("inputs", []))
    else:
        out, _, err = execute(p["code"], p.get("inputs", []))
        res = None
    return json.dumps({"out": out, "err": describe(err) if err is not None else None, "check": res}, ensure_ascii=False)
