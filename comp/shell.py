"""A small practice terminal (Linux commands and Git) for the computer section. Nothing real is touched."""
import fnmatch, hashlib, posixpath, re, shlex

HOME = "/home/student"
USER = "student"


class Err(Exception):
    pass


class Git:
    def __init__(self):
        self.commits, self.branches, self.head = {}, {}, "main"
        self.index, self.remote, self.remote_refs, self.merging = {}, None, {}, None

    @property
    def tip(self):
        return self.branches.get(self.head)

    def tree(self, cid=None):
        cid = cid or self.tip
        return dict(self.commits[cid]["tree"]) if cid else {}

    def commit(self, msg):
        parents = [p for p in (self.tip, self.merging) if p]
        cid = hashlib.sha1(repr((msg, parents, sorted(self.index.items()), len(self.commits))).encode()).hexdigest()[:7]
        self.commits[cid] = {"msg": msg, "parents": parents, "tree": dict(self.index), "n": len(self.commits)}
        self.branches[self.head], self.merging = cid, None
        return cid

    def history(self, cid=None):
        seen, todo = set(), [cid or self.tip]
        while todo:
            c = todo.pop()
            if c and c not in seen:
                seen.add(c)
                todo += self.commits[c]["parents"]
        return sorted(seen, key=lambda c: -self.commits[c]["n"])

    @property
    def messages(self):
        return [self.commits[c]["msg"] for c in self.history()]


class Shell:
    def __init__(self):
        self.files, self.dirs, self.mode = {}, {"/", "/home", HOME, "/etc", "/tmp"}, {}
        self.files["/etc/hostname"] = "practice\n"
        self.cwd, self.history, self.repos = HOME, [], {}

    # ---- paths ----
    def path(self, p):
        if p == "~" or p.startswith("~/"):
            p = HOME + p[1:]
        return posixpath.normpath(posixpath.join(self.cwd, p))

    def read(self, p):
        q = self.path(p)
        if q in self.dirs:
            raise Err(f"{p}: Is a directory")
        if q not in self.files:
            raise Err(f"{p}: No such file or directory")
        return self.files[q]

    def write(self, p, text):
        q = self.path(p)
        if q in self.dirs:
            raise Err(f"{p}: Is a directory")
        if posixpath.dirname(q) not in self.dirs:
            raise Err(f"{p}: No such file or directory")
        self.files[q] = text

    def children(self, d):
        base = d.rstrip("/") + "/"
        return sorted({x[len(base):].split("/")[0] for x in [*self.files, *self.dirs] if x.startswith(base) and x != base})

    def under(self, d):
        return [x for x in [*self.files, *self.dirs] if x == d or x.startswith(d.rstrip("/") + "/")]

    # ---- running ----
    def prompt(self):
        where = "~" + self.cwd[len(HOME):] if (self.cwd + "/").startswith(HOME + "/") else self.cwd
        g = self.repo(False)
        return f"{where}{' (' + g[1].head + ')' if g else ''} $"

    def run(self, line):
        line = line.strip()
        if not line or line.startswith("#"):
            return ""
        self.history.append(line)
        out = ""
        for part, op in re.findall(r"((?:[^&\"']|\"[^\"]*\"|'[^']*'|&(?!&))+)(&&)?", line):
            try:
                out += self.pipeline(part.strip())
            except Err as e:
                return out + str(e) + "\n"
        return out

    def pipeline(self, line):
        try:
            lex = shlex.shlex(line, posix=True, punctuation_chars="|<>")
            lex.whitespace_split = True
            lex.commenters = ""
            words = list(lex)
        except ValueError:
            raise Err("bash: a quotation mark is not closed")
        quoted = {w for _, w in re.findall(r"(['\"])(.*?)\1", line)}
        stages, data = [[]], ""
        for w in words:
            stages.append([]) if w == "|" else stages[-1].append(w)
        for n, words in enumerate(stages):
            target = mode = None
            args, i = [], 0
            while i < len(words):
                if words[i] in (">", ">>", "<"):
                    if i + 1 >= len(words):
                        raise Err("bash: syntax error near unexpected token `newline'")
                    if words[i] == "<":
                        data = self.read(words[i + 1])
                    else:
                        mode, target = words[i], words[i + 1]
                    i += 2
                    continue
                w = words[i]
                hits = []
                if ("*" in w or "?" in w) and w not in quoted:
                    d = posixpath.dirname(w)
                    hits = [posixpath.join(d, c) for c in self.children(self.path(d or ".")) if fnmatch.fnmatchcase(c, posixpath.basename(w)) and not c.startswith(".")]
                args += hits or [w]
                i += 1
            if not args:
                raise Err("bash: syntax error near `|'")
            f = getattr(self, "c_" + args[0].replace("-", "_"), None)
            if args[0].startswith("./"):
                f = self.script
            if not f:
                raise Err(f"{args[0]}: command not found")
            try:
                data = f(args[1:] if f != self.script else args, data) or ""
            except Err as e:
                raise Err(f"{args[0]}: {e}" if args[0] != "git" else str(e))
            if target:
                old = self.files.get(self.path(target), "") if mode == ">>" else ""
                self.write(target, old + data)
                data = ""
        return data

    def script(self, args, data):
        q = self.path(args[0])
        text = self.read(args[0])
        if "x" not in self.mode.get(q, "rw-r--r--"):
            raise Err("Permission denied")
        return "".join(self.run(x) for x in text.splitlines())

    @staticmethod
    def opts(args, allowed=""):
        flags = set()
        rest = []
        for a in args:
            if len(a) > 1 and a[0] == "-" and not a.startswith("--"):
                for c in a[1:]:
                    if c not in allowed:
                        raise Err(f"invalid option -- '{c}'")
                flags |= set(a[1:])
            else:
                rest.append(a)
        return flags, rest

    def texts(self, names, data):
        return "".join(self.read(n) for n in names) if names else data

    # ---- commands ----
    def c_pwd(self, a, d):
        return self.cwd + "\n"

    def c_whoami(self, a, d):
        return USER + "\n"

    def c_cd(self, a, d):
        q = self.path(a[0] if a else "~")
        if q in self.files:
            raise Err(f"{a[0]}: Not a directory")
        if q not in self.dirs:
            raise Err(f"{a[0]}: No such file or directory")
        self.cwd = q

    def c_ls(self, a, d):
        f, names = self.opts(a, "lah")
        out = ""
        for n in names or ["."]:
            q = self.path(n)
            if q not in self.dirs and q not in self.files:
                raise Err(f"cannot access '{n}': No such file or directory")
            items = [q] if q in self.files else [posixpath.join(q, c) for c in self.children(q)]
            shown = [x for x in items if "a" in f or not posixpath.basename(x).startswith(".")]
            if len(names) > 1 and q in self.dirs:
                out += f"{n}:\n"
            if "l" in f:
                for x in shown:
                    isd = x in self.dirs
                    out += f"{'d' if isd else '-'}{self.mode.get(x, 'rwxr-xr-x' if isd else 'rw-r--r--')} {USER} {len(self.files.get(x, '').encode()) if not isd else 4096:>6} {posixpath.basename(x)}{'/' if isd else ''}\n"
            elif shown:
                out += "  ".join(posixpath.basename(x) + ("/" if x in self.dirs else "") for x in shown) + "\n"
        return out

    def c_mkdir(self, a, d):
        f, names = self.opts(a, "p")
        if not names:
            raise Err("missing operand")
        for n in names:
            q = self.path(n)
            if q in self.dirs or q in self.files:
                if "p" in f and q in self.dirs:
                    continue
                raise Err(f"cannot create directory '{n}': File exists")
            if posixpath.dirname(q) not in self.dirs and "p" not in f:
                raise Err(f"cannot create directory '{n}': No such file or directory")
            while q not in self.dirs:
                self.dirs.add(q)
                q = posixpath.dirname(q)

    def c_touch(self, a, d):
        if not a:
            raise Err("missing file operand")
        for n in a:
            if self.path(n) not in self.files and self.path(n) not in self.dirs:
                self.write(n, "")

    def c_echo(self, a, d):
        text = " ".join(a)
        return re.sub(r"\$(\w+)", lambda m: {"HOME": HOME, "USER": USER, "PWD": self.cwd}.get(m[1], ""), text) + "\n"

    def c_cat(self, a, d):
        return self.texts(a, d)

    def c_rm(self, a, d):
        f, names = self.opts(a, "rf")
        if not names:
            raise Err("missing operand")
        for n in names:
            q = self.path(n)
            if q in self.dirs:
                if "r" not in f:
                    raise Err(f"cannot remove '{n}': Is a directory")
                if (HOME + "/").startswith(q.rstrip("/") + "/"):
                    raise Err(f"refusing to remove '{n}' (good thing this is only practice!)")
            elif q not in self.files:
                if "f" in f:
                    continue
                raise Err(f"cannot remove '{n}': No such file or directory")
            for x in self.under(q):
                self.files.pop(x, None)
                self.dirs.discard(x)
                self.repos.pop(x, None)

    def c_rmdir(self, a, d):
        for n in a:
            q = self.path(n)
            if q not in self.dirs:
                raise Err(f"failed to remove '{n}': No such file or directory")
            if self.children(q):
                raise Err(f"failed to remove '{n}': Directory not empty")
            self.dirs.discard(q)

    def two(self, a, move):
        f, names = self.opts(a, "rf")
        if len(names) < 2:
            raise Err("missing destination file operand")
        *src, dst = names
        q = self.path(dst)
        if len(src) > 1 and q not in self.dirs:
            raise Err(f"target '{dst}': No such file or directory")
        for s in src:
            p = self.path(s)
            to = posixpath.join(q, posixpath.basename(p)) if q in self.dirs else q
            if p in self.dirs:
                if not move and "r" not in f:
                    raise Err(f"-r not specified; omitting directory '{s}'")
                if (to + "/").startswith(p + "/"):
                    raise Err(f"cannot copy or move '{s}' into itself")
                for x in self.under(p):
                    y = to + x[len(p):]
                    if x in self.dirs:
                        self.dirs.add(y)
                        if move and x in self.repos:
                            self.repos[y] = self.repos.pop(x)
                    else:
                        self.files[y] = self.files[x]
                    if x in self.mode:
                        self.mode[y] = self.mode[x]
                    if move:
                        self.files.pop(x, None)
                        self.dirs.discard(x)
            elif p in self.files:
                text = self.files[p]
                if p != to:
                    self.write(to, text)
                    if p in self.mode:
                        self.mode[to] = self.mode[p]
                    if move:
                        del self.files[p]
            else:
                raise Err(f"cannot stat '{s}': No such file or directory")

    def c_cp(self, a, d):
        self.two(a, False)

    def c_mv(self, a, d):
        self.two(a, True)

    def cut(self, a, d, head):
        n = 10
        names = []
        i = 0
        while i < len(a):
            if a[i] == "-n" and i + 1 < len(a):
                n, i = int(a[i + 1]), i + 1
            elif re.fullmatch(r"-n?\d+", a[i]):
                n = int(re.sub(r"\D", "", a[i]))
            else:
                names.append(a[i])
            i += 1
        lines = self.texts(names, d).splitlines(True)
        return "".join(lines[:n] if head else lines[-n:] if n else [])

    def c_head(self, a, d):
        return self.cut(a, d, True)

    def c_tail(self, a, d):
        return self.cut(a, d, False)

    def c_wc(self, a, d):
        f, names = self.opts(a, "lwc")
        t = self.texts(names, d)
        v = [str(x) for k, x in (("l", t.count("\n")), ("w", len(t.split())), ("c", len(t.encode()))) if not f or k in f]
        return " ".join(v + names[:1]) + "\n"

    def c_grep(self, a, d):
        f, rest = self.opts(a, "invcrE")
        if not rest:
            raise Err("usage: grep [OPTION]... PATTERN [FILE]...")
        pat, *names = rest
        if "r" in f:
            top = self.path(names[0] if names else ".")
            names = sorted(posixpath.relpath(x, self.cwd) for x in self.under(top) if x in self.files)
        src = [(n, self.read(n)) for n in names] or [("", d)]
        out = ""
        for n, t in src:
            tag = f"{n}:" if len(src) > 1 or "r" in f else ""
            hits = [(i, x) for i, x in enumerate(t.splitlines(), 1) if bool(re.search(pat, x, re.I if "i" in f else 0)) != ("v" in f)]
            out += f"{tag}{len(hits)}\n" if "c" in f else "".join(f"{tag}{str(i) + ':' if 'n' in f else ''}{x}\n" for i, x in hits)
        return out

    def c_sort(self, a, d):
        f, names = self.opts(a, "nru")
        lines = self.texts(names, d).splitlines()
        if "u" in f:
            lines = list(set(lines))
        num = lambda s: float((re.match(r"\s*-?\d+\.?\d*", s) or ["0"])[0])
        lines.sort(key=(lambda s: (num(s), s)) if "n" in f else None, reverse="r" in f)
        return "".join(x + "\n" for x in lines)

    def c_uniq(self, a, d):
        f, names = self.opts(a, "c")
        out = []
        for x in self.texts(names, d).splitlines():
            if out and out[-1][1] == x:
                out[-1][0] += 1
            else:
                out.append([1, x])
        return "".join((f"{n:>4} " if "c" in f else "") + x + "\n" for n, x in out)

    def c_cut(self, a, d):
        sep, field, names, i = "\t", None, [], 0
        while i < len(a):
            m = re.match(r"-([df])(.*)", a[i])
            if m:
                v = m[2]
                if not v:
                    i += 1
                    v = a[i] if i < len(a) else ""
                if m[1] == "d":
                    sep = v
                else:
                    field = int(v)
            else:
                names.append(a[i])
            i += 1
        if not field:
            raise Err("you must specify a list of fields")
        return "".join((x.split(sep) + [""] * field)[field - 1] + "\n" if sep in x else x + "\n" for x in self.texts(names, d).splitlines())

    def c_find(self, a, d):
        top = a[0] if a and not a[0].startswith("-") else "."
        pat = a[a.index("-name") + 1] if "-name" in a and a.index("-name") + 1 < len(a) else "*"
        kind = a[a.index("-type") + 1] if "-type" in a and a.index("-type") + 1 < len(a) else ""
        q = self.path(top)
        if q not in self.dirs:
            raise Err(f"'{top}': No such file or directory")
        out = [x for x in sorted(self.under(q)) if (fnmatch.fnmatchcase(posixpath.basename(x), pat)) and (not kind or (kind == "d") == (x in self.dirs))]
        return "".join((top + x[len(q):]) + "\n" for x in out)

    def c_chmod(self, a, d):
        if len(a) < 2:
            raise Err("missing operand")
        how, *names = a
        for n in names:
            q = self.path(n)
            if q not in self.files and q not in self.dirs:
                raise Err(f"cannot access '{n}': No such file or directory")
            old = self.mode.get(q, "rwxr-xr-x" if q in self.dirs else "rw-r--r--")
            if re.fullmatch(r"[0-7]{3}", how):
                self.mode[q] = "".join(c if int(k) & b else "-" for k in how for c, b in (("r", 4), ("w", 2), ("x", 1)))
            elif m := re.fullmatch(r"([ugoa]*)([+-])([rwx]+)", how):
                who = m[1] or "a"
                new = list(old)
                for g, at in (("u", 0), ("g", 3), ("o", 6)):
                    if g in who or "a" in who:
                        for c in m[3]:
                            new[at + "rwx".index(c)] = c if m[2] == "+" else "-"
                self.mode[q] = "".join(new)
            else:
                raise Err(f"invalid mode: '{how}'")

    def c_bash(self, a, d):
        if not a:
            raise Err("give a script name")
        return "".join(self.run(x) for x in self.read(a[0]).splitlines())

    def c_history(self, a, d):
        return "".join(f"{i:>4}  {x}\n" for i, x in enumerate(self.history, 1))

    def c_clear(self, a, d):
        return "\f"

    def c_help(self, a, d):
        return "Commands here: " + " ".join(sorted(x[2:] for x in dir(self) if x.startswith("c_"))) + "\n"

    c_man = c_help

    # ---- git ----
    def repo(self, must=True):
        d = self.cwd
        while True:
            if d in self.repos:
                return d, self.repos[d]
            if d == "/":
                if must:
                    raise Err("fatal: not a git repository (or any of the parent directories): .git")
                return None
            d = posixpath.dirname(d)

    def work(self, root):
        skip = [x.strip().rstrip("/") for x in self.files.get(root + "/.gitignore", "").splitlines() if x.strip() and x[0] != "#"]
        out = {}
        for p, t in self.files.items():
            r = p[len(root) + 1:]
            if p.startswith(root + "/") and not r.startswith(".git/") and not any(fnmatch.fnmatchcase(part, s) for s in skip for part in r.split("/")):
                out[r] = t
        return out

    def put(self, root, old, new):
        for r in old:
            if r not in new:
                self.files.pop(root + "/" + r, None)
        for r, t in new.items():
            q = root + "/" + r
            d = posixpath.dirname(q)
            while d not in self.dirs:
                self.dirs.add(d)
                d = posixpath.dirname(d)
            self.files[q] = t

    def c_git(self, a, d):
        if not a:
            raise Err("usage: git <command>")
        name, *a = a
        if name == "config":
            return ""
        if name == "init":
            if self.cwd in self.repos:
                return f"Reinitialized existing Git repository in {self.cwd}/.git/\n"
            self.repos[self.cwd] = Git()
            self.dirs.add(self.cwd + "/.git")
            return f"Initialized empty Git repository in {self.cwd}/.git/\n"
        f = getattr(self, "g_" + name, None)
        if not f:
            raise Err(f"git: '{name}' is not a git command (or is not in this practice terminal).")
        root, g = self.repo()
        return f(root, g, a)

    def g_status(self, root, g, a):
        w, tree = self.work(root), g.tree()
        kind = lambda x, y, k: "new file" if k not in y else "deleted" if k not in x else "modified"
        staged = sorted(k for k in {*g.index, *tree} if g.index.get(k) != tree.get(k))
        changed = sorted(k for k in g.index if w.get(k) != g.index[k] and k in g.index and (k in w or root + "/" + k not in self.files))
        new = sorted(k for k in w if k not in g.index)
        if "-s" in a or "--short" in a:
            return "".join(f"{'A' if k not in tree else 'M'}  {k}\n" for k in staged) + "".join(f" M {k}\n" for k in changed) + "".join(f"?? {k}\n" for k in new)
        out = f"On branch {g.head}\n"
        if not g.tip:
            out += "\nNo commits yet\n"
        if g.merging:
            out += "You are in the middle of a merge. Fix the conflicts, then git add and git commit.\n"
        if staged:
            out += "Changes to be committed:\n" + "".join(f"\t{kind(g.index, tree, k)}:   {k}\n" for k in staged)
        if changed:
            out += "Changes not staged for commit:\n" + "".join(f"\t{kind(w, g.index, k)}:   {k}\n" for k in changed)
        if new:
            out += "Untracked files:\n" + "".join(f"\t{k}\n" for k in new)
        return out if staged or changed or new else out + "nothing to commit, working tree clean\n"

    def pick(self, root, names):
        """Working files and index entries that match the given names."""
        rel = [posixpath.relpath(self.path(n), root) for n in names]
        return lambda k: any(r == "." or k == r or k.startswith(r + "/") for r in rel)

    def g_add(self, root, g, a):
        if not a:
            raise Err("Nothing specified, nothing added.")
        ok = self.pick(root, ["."] if a[0] in ("-A", "--all") else a)
        w = self.work(root)
        hits = [k for k in {*w, *g.index} if ok(k)]
        if not hits and a[0] not in (".", "-A"):
            raise Err(f"fatal: pathspec '{a[0]}' did not match any files")
        for k in hits:
            if k in w:
                g.index[k] = w[k]
            elif root + "/" + k not in self.files:
                g.index.pop(k)

    def g_commit(self, root, g, a):
        if "-am" in a or "-a" in a:
            w = self.work(root)
            g.index = {k: w[k] for k in g.index if k in w}
        m = next((a[i + 1] for i, x in enumerate(a) if x in ("-m", "-am") and i + 1 < len(a)), None)
        if not m:
            raise Err('Give a message: git commit -m "what you changed"')
        if any("<<<<<<<" in t for t in g.index.values()):
            raise Err("error: there are still conflict markers in your files. Fix them first.")
        if g.index == g.tree() and not g.merging:
            return self.g_status(root, g, [])
        first = not g.tip
        before = g.tree()
        cid = g.commit(m)
        n = len([k for k in {*before, *g.index} if before.get(k) != g.index.get(k)])
        return f"[{g.head}{' (root-commit)' if first else ''} {cid}] {m}\n {n} file{'s' if n != 1 else ''} changed\n"

    def g_log(self, root, g, a):
        if not g.tip:
            raise Err(f"fatal: your current branch '{g.head}' does not have any commits yet")
        out = ""
        for c in g.history():
            refs = [("HEAD -> " if b == g.head else "") + b for b, x in g.branches.items() if x == c] + [f"origin/{b}" for b, x in g.remote_refs.items() if x == c]
            tag = f" ({', '.join(refs)})" if refs else ""
            out += f"{c}{tag} {g.commits[c]['msg']}\n" if "--oneline" in a else f"commit {c}{tag}\nAuthor: {USER}\n\n    {g.commits[c]['msg']}\n\n"
        return out

    def g_diff(self, root, g, a):
        staged = "--staged" in a or "--cached" in a
        old, new = (g.tree(), g.index) if staged else (g.index, self.work(root))
        out = ""
        import difflib
        for k in sorted(old if not staged else {*old, *new}):
            if old.get(k) != new.get(k):
                out += "".join(x if x.endswith("\n") else x + "\n" for x in difflib.unified_diff((old.get(k) or "").splitlines(True), (new.get(k) or "").splitlines(True), "a/" + k, "b/" + k))
        return out

    def g_branch(self, root, g, a):
        if not a:
            return "".join(("* " if b == g.head else "  ") + b + "\n" for b in sorted({*g.branches, g.head}))
        if a[0] in ("-d", "-D"):
            if a[1:] and a[1] in g.branches and a[1] != g.head:
                if a[0] == "-d" and g.branches[a[1]] not in g.history():
                    raise Err(f"error: the branch '{a[1]}' is not fully merged")
                del g.branches[a[1]]
                return f"Deleted branch {a[1]}.\n"
            raise Err("error: cannot delete that branch")
        if a[0] == "-M":
            if g.head in g.branches:
                g.branches[a[1]] = g.branches.pop(g.head)
            g.head = a[1]
            return ""
        self.newbranch(g, a[0])

    def newbranch(self, g, b):
        if not g.tip:
            raise Err("fatal: make a first commit before creating a branch")
        if b in g.branches:
            raise Err(f"fatal: a branch named '{b}' already exists")
        g.branches[b] = g.tip

    def g_switch(self, root, g, a):
        make = bool(a) and a[0] in ("-c", "-b")
        a = a[1:] if make else a
        if not a:
            raise Err("fatal: missing branch name")
        if make:
            self.newbranch(g, a[0])
            g.head = a[0]
            return f"Switched to a new branch '{a[0]}'\n"
        if a[0] not in g.branches:
            raise Err(f"fatal: invalid reference: {a[0]}")
        w = self.work(root)
        old = g.tree()
        if any(w.get(k) != old.get(k) for k in {*old, *g.index}) or g.index != old:
            raise Err("error: You have changes that are not committed. Commit them before you switch branches.")
        g.head = a[0]
        g.index = g.tree()
        self.put(root, old, g.index)
        return f"Switched to branch '{a[0]}'\n"

    g_checkout = g_switch

    def g_restore(self, root, g, a):
        staged = "--staged" in a
        names = [x for x in a if not x.startswith("--")]
        if not names:
            raise Err("fatal: you must specify path(s) to restore")
        ok, tree = self.pick(root, names), g.tree()
        for k in [k for k in {*g.index, *tree} if ok(k)]:
            if staged:
                g.index.pop(k, None)
                if k in tree:
                    g.index[k] = tree[k]
            elif k in g.index:
                self.put(root, {}, {k: g.index[k]})

    def g_merge(self, root, g, a):
        if not a or (a[0] not in g.branches and not a[0].startswith("origin/")):
            raise Err("merge: something we can merge is missing")
        other = g.branches.get(a[0]) or g.remote_refs.get(a[0].split("/", 1)[1])
        return self.join(root, g, other, a[0])

    def join(self, root, g, other, name):
        old = g.tree()
        w = self.work(root)
        if g.index != old or any(w.get(k) != old.get(k) for k in old):
            raise Err("error: commit your changes before you merge.")
        mine, theirs = g.history(), g.history(other)
        if other in mine:
            return "Already up to date.\n"
        if g.tip in theirs:
            g.branches[g.head] = other
            g.index = g.tree()
            self.put(root, old, g.index)
            return "Fast-forward\n"
        base = g.tree(next(c for c in mine if c in theirs))
        new, bad = {}, []
        his = g.tree(other)
        for k in {*old, *his}:
            x, y, b = old.get(k), his.get(k), base.get(k)
            r = x if x == y or y == b else y if x == b else None
            if x != y and x != b and y != b:
                r = f"<<<<<<< HEAD\n{x or ''}=======\n{y or ''}>>>>>>> {name}\n"
                bad.append(k)
            if r is not None:
                new[k] = r
        g.index, g.merging = new, other
        self.put(root, old, new)
        if bad:
            return "".join(f"CONFLICT (content): Merge conflict in {k}\n" for k in sorted(bad)) + "Automatic merge failed; fix conflicts and then commit the result.\n"
        g.commit(f"Merge branch '{name}'")
        return "Merge made by the 'ort' strategy.\n"

    def g_remote(self, root, g, a):
        if a[:1] == ["add"] and len(a) == 3:
            g.remote = a[2]
            return ""
        return f"origin\t{g.remote}\n" if g.remote and "-v" in a else "origin\n" if g.remote else ""

    def g_push(self, root, g, a):
        if not g.remote:
            raise Err("fatal: 'origin' does not appear to be a git repository. Use: git remote add origin <address>")
        if not g.tip:
            raise Err("error: there is no commit to push yet")
        far = g.remote_refs.get(g.head)
        if far and far not in g.history():
            raise Err("! [rejected] the remote has work that you do not have. Use git pull first.")
        if far == g.tip:
            return "Everything up-to-date\n"
        g.remote_refs[g.head] = g.tip
        return f"To {g.remote}\n   {g.head} -> {g.head}\n"

    def g_pull(self, root, g, a):
        far = g.remote_refs.get(g.head)
        if not far:
            raise Err("There is no remote branch to pull from.")
        return self.join(root, g, far, "origin/" + g.head)


def session(setup, lines, test=""):
    """Replay a session. Returns the outputs of lines, the prompt and whether the task is done."""
    sh = Shell()
    for x in setup:
        text = sh.run(x)
        if re.search(r"No such|not found|fatal|error|invalid", text) and "CONFLICT" not in text:
            raise RuntimeError(f"setup: {x}: {text}")
    start = len(sh.history)
    prompt0 = sh.prompt()
    log = []
    for x in lines:
        p = sh.prompt()
        try:
            log.append([p, x, sh.run(x)])
        except Exception as e:
            log.append([p, x, f"this practice terminal cannot do that ({type(e).__name__})\n"])
    used = [x for x in sh.history[start:]]
    done = False
    if test:
        F = lambda p: sh.files.get(sh.path(HOME + "/" + p))
        env = dict(sh=sh, F=F, used=used, out="".join(x[2] for x in log), last=log[-1][2] if log else "",
                   isdir=lambda p: HOME + "/" + p in sh.dirs, git=lambda p: sh.repos.get(HOME + "/" + p), re=re)
        try:
            done = bool(eval(test, env))
        except Exception:
            done = False
    return {"log": log, "prompt": sh.prompt() if lines else prompt0, "done": done}
