"""A practice Linux shell: enough of bash and its everyday tools to teach pipes, on real files in the current folder.

The browser has no Linux, so the app runs learner commands with this. It copies GNU behaviour for what it knows and
says so plainly for what it doesn't, rather than guessing. content/tests/test_shell.py compares it with real bash.
Standard library only: it ships inside course.json and runs in Pyodide.
"""
import datetime
import fnmatch
import glob
import os
import re
import shutil
import time

STEPS_MAX = 20000  # commands per run, so a loop that never ends stops


class ShellError(Exception):
    """The commands can't be run as written. `line` is where."""

    def __init__(self, message, line=None):
        super().__init__(message)
        self.line = line


class _Exit(Exception):
    pass


class _Fail(Exception):
    """A command stops with a message on stderr and an exit code."""

    def __init__(self, message, status=2):
        super().__init__(message)
        self.status = status


# ------------------------------------------------------------------ reading the script
OPERATORS = ["2>&1", ">&2", "1>&2", "2>>", "2>", "&&", "||", ">>", ";;", "|", ";", ">", "<", "&", "(", ")", "\n"]
WORDS_THAT_END = {"do", "done", "then", "else", "elif", "fi"}


class _Tok:
    def __init__(self, kind, line, text="", parts=None):
        self.kind, self.line, self.text, self.parts = kind, line, text, parts or []


def _closing(src, i, line):
    """Where the $( that starts before i ends."""
    depth, quote = 1, ""
    while i < len(src):
        c = src[i]
        if quote:
            if c == "\\" and quote == '"':
                i += 1
            elif c == quote:
                quote = ""
        elif c in "'\"":
            quote = c
        elif c == "\\":
            i += 1
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if not depth:
                return i
        i += 1
    raise ShellError("a $( is never closed with )", line)


def _dollar(src, i, line, quoted):
    """The $... at i as (part, where it ends), or None for a plain dollar sign."""
    rest = src[i + 1:]
    if rest.startswith("(("):
        end = src.find("))", i)
        if end < 0:
            raise ShellError("a $(( is never closed with ))", line)
        return ("sum", src[i + 3:end], quoted), end + 2
    if rest.startswith("("):
        end = _closing(src, i + 2, line)
        return ("run", src[i + 2:end], quoted), end + 1
    m = re.match(r"\{(\w+)\}|([A-Za-z_]\w*|[?0-9#@])", rest)
    if m:
        return ("var", m.group(1) or m.group(2), quoted), i + 1 + m.end()
    if rest.startswith("{"):
        raise ShellError("this practice shell only knows ${name}, without anything else inside the braces", line)
    return None


def _tokens(src):
    out, i, line = [], 0, 1
    while i < len(src):
        c = src[i]
        if c in " \t":
            i += 1
            continue
        if src.startswith("\\\n", i):
            i, line = i + 2, line + 1
            continue
        if c == "#":
            while i < len(src) and src[i] != "\n":
                i += 1
            continue
        op = next((o for o in OPERATORS if src.startswith(o, i)), None)
        if op:
            out.append(_Tok("op", line, op))
            i += len(op)
            line += op == "\n"
            continue
        parts, start, plain = [], line, ""
        first = i
        while i < len(src) and src[i] not in " \t\n|;<>&()":
            c = src[i]
            if c == "'":
                end = src.find("'", i + 1)
                if end < 0:
                    raise ShellError("a ' is never closed", start)
                parts.append(("text", src[i + 1:end], True))
                line += src.count("\n", i, end)
                i = end + 1
            elif c == '"':
                i += 1
                text = ""
                parts.append(("text", "", True))
                while True:
                    if i >= len(src):
                        raise ShellError('a " is never closed', start)
                    c = src[i]
                    if c == '"':
                        i += 1
                        break
                    if c == "\\" and i + 1 < len(src) and src[i + 1] in '"\\$`':
                        text += src[i + 1]
                        i += 2
                        continue
                    found = _dollar(src, i, line, True) if c == "$" else None
                    if found:
                        parts += [("text", text, True), found[0]]
                        text = ""
                        i = found[1]
                        continue
                    line += c == "\n"
                    text += c
                    i += 1
                parts.append(("text", text, True))
            elif c == "\\":
                if i + 1 < len(src):
                    parts.append(("text", src[i + 1], True))
                i += 2
            elif c == "`":
                raise ShellError("use $(...) instead of backticks here", line)
            else:
                found = _dollar(src, i, line, False) if c == "$" else None
                if found:
                    parts.append(found[0])
                    i = found[1]
                else:
                    parts.append(("text", c, False))
                    plain += c
                    i += 1
        out.append(_Tok("word", start, src[first:i], parts))
    out.append(_Tok("end", line))
    return out


class _Parser:
    def __init__(self, src):
        self.toks, self.i = _tokens(src), 0

    @property
    def now(self):
        return self.toks[self.i]

    def op(self, *texts):
        if self.now.kind == "op" and self.now.text in texts:
            self.i += 1
            return self.toks[self.i - 1].text
        return None

    def word(self, text):
        if self.now.kind == "word" and self.now.text == text:
            self.i += 1
            return True
        return False

    def need(self, text, why):
        while self.op("\n"):
            pass
        if not self.word(text):
            raise ShellError(f"{why} needs a {text}", self.now.line)

    def block(self, *ends):
        out = []
        while True:
            while self.op("\n", ";"):
                pass
            t = self.now
            if t.kind == "end" or (t.kind == "word" and t.text in ends):
                return out
            if t.kind == "word" and t.text in WORDS_THAT_END:
                raise ShellError(f"didn't expect {t.text} here", t.line)
            out.append(self.and_or())
            if self.now.kind == "op" and self.now.text not in ("\n", ";"):
                raise ShellError(f"didn't expect {self.now.text} here", self.now.line)

    def and_or(self):
        items = [("", self.pipeline())]
        while op := self.op("&&", "||"):
            while self.op("\n"):
                pass
            items.append((op, self.pipeline()))
        return items

    def pipeline(self):
        negate = self.word("!")
        cmds = [self.command()]
        while self.op("|"):
            while self.op("\n"):
                pass
            cmds.append(self.command())
        return negate, cmds

    def command(self):
        t = self.now
        if t.kind != "word":
            what = "the end" if t.kind == "end" or t.text == "\n" else t.text
            raise ShellError(f"expected a command before {what}", t.line)
        if self.word("while") or self.word("until"):
            test = self.block("do")
            self.need("do", t.text)
            body = self.block("done")
            self.need("done", t.text)
            node = (t.text, test, body)
        elif self.word("for"):
            name = self.now.text
            self.i += 1
            self.need("in", "for")
            words = []
            while self.now.kind == "word":
                words.append(self.now)
                self.i += 1
            self.op(";")
            self.need("do", "for")
            body = self.block("done")
            self.need("done", "for")
            node = ("for", name, words, body)
        elif self.word("if"):
            node = self.if_rest()
        else:
            return self.simple()
        return ("compound", node, self.redirects(), t.line)

    def if_rest(self):
        test = self.block("then")
        self.need("then", "if")
        yes = self.block("elif", "else", "fi")
        no = []
        if self.word("elif"):
            return ("if", test, yes, self.if_rest())
        if self.word("else"):
            no = self.block("fi")
        self.need("fi", "if")
        return ("if", test, yes, no)

    def redirect(self):
        op = self.op("2>&1", ">&2", "1>&2", "2>>", "2>", ">>", ">", "<")
        if not op:
            return None
        if op in ("2>&1", ">&2", "1>&2"):
            return (op, None)
        if self.now.kind != "word":
            raise ShellError(f"{op} needs a file name after it", self.now.line)
        self.i += 1
        return (op, self.toks[self.i - 1])

    def redirects(self):
        out = []
        while r := self.redirect():
            out.append(r)
        return out

    def simple(self):
        line, words, redirects = self.now.line, [], []
        while True:
            if self.now.kind == "word":
                words.append(self.now)
                self.i += 1
            elif r := self.redirect():
                redirects.append(r)
            else:
                break
        if self.now.kind == "op" and self.now.text in ("&", "(", ")"):
            raise ShellError(f"this practice shell doesn't know {self.now.text} here", self.now.line)
        return ("simple", words, redirects, line)


# ------------------------------------------------------------------ patterns
CLASSES = {
    "digit": "0-9", "alpha": "A-Za-z", "alnum": "A-Za-z0-9", "upper": "A-Z", "lower": "a-z", "space": r"\s", "blank": r" \t",
    "xdigit": "0-9A-Fa-f", "punct": re.escape("!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"),
}


def to_python(pattern, extended):
    """A grep pattern as a Python one. Without -E, | + ? ( ) { } are ordinary characters unless a \\ comes first."""
    out, i, special = "", 0, "|+?(){}"
    while i < len(pattern):
        c = pattern[i]
        if c == "[":
            end = pattern.find("]", i + 2 + (pattern[i + 1:i + 2] == "^"))
            while end > 0 and (m := re.match(r"\[:\w*$", pattern[pattern.rfind("[", 0, end):end - 1])):
                end = pattern.find("]", end + 1)
            if end < 0:
                raise _Fail("Unmatched [, [^, [:, [., or [=")
            inner = pattern[i + 1:end].replace("\\", "\\\\")
            out += "[" + re.sub(r"\[:(\w+):\]", lambda m: CLASSES[m.group(1)], inner) + "]"
            i = end + 1
        elif c == "\\" and i + 1 < len(pattern):
            n = pattern[i + 1]
            if n in special:
                out += re.escape(n) if extended else n
            elif n in "wWsSbB":
                out += "\\" + n
            elif n in "<>":
                out += r"\b"
            else:
                out += re.escape(n)  # grep has no \d: it means a plain d
            i += 2
        elif c in special:
            out += c if extended else re.escape(c)
            i += 1
        else:
            out += c if c in ".*^$" else re.escape(c)
            i += 1
    return out


# ------------------------------------------------------------------ awk
AWK_TOKEN = re.compile(r'\s*(?:(?P<num>\d+\.?\d*)|(?P<str>"(?:\\.|[^"\\])*")|(?P<name>[A-Za-z_]\w*)|(?P<op>\+\+|--|\+=|-=|==|!=|<=|>=|&&|\|\||!~|[-+*/%<>=~!,;(){}\[\]$\n])|(?P<bad>\S))')
AWK_KNOWN = "print, if, for (x in list), length, tolower, toupper, substr, END, NR, NF, sums and counts"


class _Awk:
    """The awk people use in one-liners: patterns, print, sums, counts, if and for-in."""

    def __init__(self, program, sep):
        self.toks, i = [], 0
        while program[i:].strip(" \t"):
            regex_ok = not self.toks or self.toks[-1] in [("op", o) for o in ("~", "!~", "!", "(", "&&", "||", "{", "}", ";", "\n", ",")]
            m = re.match(r"\s*/((?:\\.|[^/\\])*)/", program[i:]) if regex_ok else None
            if m:
                self.toks.append(("re", re.compile(to_python(m.group(1), True))))
            else:
                m = AWK_TOKEN.match(program, i)
                if m.lastgroup == "bad":
                    raise _Fail(f"awk: this practice shell can't read {m.group().strip()!r} in the program")
                self.toks.append((m.lastgroup, m.group(m.lastgroup)))
                i = m.end()
                continue
            i += m.end()
        self.i, self.sep, self.vars, self.rules = 0, sep, {}, []
        while self.skip() is None and self.i < len(self.toks):
            when = None if self.peek("{") else self.expr()
            self.rules.append((when, self.body() if self.peek("{") else [("print", [])]))

    # reading
    def tok(self):
        return self.toks[self.i] if self.i < len(self.toks) else ("end", "")

    def peek(self, *ops):
        return self.tok()[0] == "op" and self.tok()[1] in ops

    def take(self, *ops):
        if self.peek(*ops):
            self.i += 1
            return self.toks[self.i - 1][1]
        return None

    def must(self, op):
        if not self.take(op):
            raise _Fail(f"awk: expected {op} but found {self.tok()[1] or 'the end of the program'}")

    def skip(self):
        while self.take(";", "\n"):
            pass

    def body(self):
        self.must("{")
        out = []
        while self.skip() is None and not self.take("}"):
            if self.tok()[0] == "end":
                raise _Fail("awk: a { is never closed with }")
            out.append(self.statement())
        return out

    def block(self):
        self.skip()
        return self.body() if self.peek("{") else [self.statement()]

    def statement(self):
        if self.tok() == ("name", "print"):
            self.i += 1
            items = []
            while not self.peek(";", "}", "\n") and self.tok()[0] != "end":
                items.append(self.expr())
                if not self.take(","):
                    break
            return ("print", items)
        if self.tok() == ("name", "if"):
            self.i += 1
            self.must("(")
            test = self.expr()
            self.must(")")
            yes = self.block()
            at = self.i
            self.skip()
            if self.tok() == ("name", "else"):
                self.i += 1
                return ("if", test, yes, self.block())
            self.i = at
            return ("if", test, yes, [])
        if self.tok() == ("name", "for"):
            self.i += 1
            self.must("(")
            name = self.tok()[1]
            self.i += 1
            if self.tok() != ("name", "in"):
                raise _Fail(f"awk: this practice shell knows {AWK_KNOWN}")
            self.i += 1
            table = self.tok()[1]
            self.i += 1
            self.must(")")
            return ("for", name, table, self.block())
        if self.tok() == ("name", "printf"):
            raise _Fail("awk: this practice shell has print but not printf")
        return ("do", self.expr())

    def expr(self):
        left = self.either()
        if op := self.take("=", "+=", "-="):
            if left[0] not in ("var", "item"):
                raise _Fail("awk: only a name can be given a value")
            return ("set", left, op, self.expr())
        return left

    def either(self):
        left = self.both()
        while self.take("||"):
            left = ("or", left, self.both())
        return left

    def both(self):
        left = self.compare()
        while self.take("&&"):
            left = ("and", left, self.compare())
        return left

    def compare(self):
        left = self.joined()
        if op := self.take("==", "!=", "<=", ">=", "<", ">", "~", "!~"):
            return ("cmp", op, left, self.joined())
        return left

    def joined(self):
        left = self.sum()
        while self.tok()[0] in ("num", "str", "name") and self.tok() != ("name", "in") or self.peek("$", "("):
            left = ("join", left, self.sum())
        return left

    def sum(self):
        left = self.product()
        while op := self.take("+", "-"):
            left = ("sum", op, left, self.product())
        return left

    def product(self):
        left = self.unary()
        while op := self.take("*", "/", "%"):
            left = ("sum", op, left, self.unary())
        return left

    def unary(self):
        if self.take("!"):
            return ("not", self.unary())
        if self.take("-"):
            return ("sum", "-", ("value", 0), self.unary())
        node = self.atom()
        if op := self.take("++", "--"):
            return ("bump", node, 1 if op == "++" else -1)
        return node

    def atom(self):
        kind, text = self.tok()
        self.i += 1
        if kind == "num":
            return ("value", float(text))
        if kind == "str":
            return ("value", re.sub(r"\\(.)", lambda m: {"t": "\t", "n": "\n"}.get(m.group(1), m.group(1)), text[1:-1]))
        if kind == "re":
            return ("match", text)
        if kind == "op" and text == "$":
            return ("field", self.atom())
        if kind == "op" and text == "(":
            node = self.expr()
            self.must(")")
            return node
        if kind == "name":
            if self.take("["):
                key = self.expr()
                self.must("]")
                return ("item", text, key)
            if self.peek("(") and text in ("length", "tolower", "toupper", "substr"):
                self.i += 1
                args = [] if self.peek(")") else [self.expr()]
                while self.take(","):
                    args.append(self.expr())
                self.must(")")
                return ("call", text, args)
            if self.peek("(") or text in ("while", "getline", "system", "split", "gsub", "sub"):
                raise _Fail(f"awk: this practice shell doesn't have {text}. It knows {AWK_KNOWN}")
            return ("var", text)
        raise _Fail(f"awk: didn't expect {text or 'the end of the program'}")

    # running
    def run(self, text, write):
        self.write, self.nr = write, 0
        self.line("")
        for when, body in self.rules:
            if when == ("var", "BEGIN"):
                self.do(body)
        for line in _lines(text):
            self.nr += 1
            self.line(line)
            for when, body in self.rules:
                if when not in (("var", "BEGIN"), ("var", "END")) and (when is None or self.true(self.value(when))):
                    self.do(body)
        for when, body in self.rules:
            if when == ("var", "END"):
                self.do(body)

    def line(self, text):
        self.text = text
        self.fields = text.split() if self.sep is None else (text.split(self.sep) if text else [])

    def do(self, body):
        for s in body:
            if s[0] == "print":
                self.write((" ".join(self.show(self.value(e)) for e in s[1]) if s[1] else self.text) + "\n")
            elif s[0] == "if":
                self.do(s[2] if self.true(self.value(s[1])) else s[3])
            elif s[0] == "for":
                for key in list(self.vars.get(s[2], {})):
                    self.vars[s[1]] = key
                    self.do(s[3])
            else:
                self.value(s[1])

    def show(self, v):
        if isinstance(v, float):
            return str(int(v)) if v == int(v) else f"{v:.6g}"
        return v

    @staticmethod
    def num(v):
        if isinstance(v, float):
            return v
        m = re.match(r"\s*[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?", v)
        return float(m.group()) if m else 0.0

    @staticmethod
    def looks_like_number(v):
        return isinstance(v, float) or bool(re.fullmatch(r"\s*[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?\s*", v))

    def true(self, v):
        return v != 0.0 if self.looks_like_number(v) and isinstance(v, float) else bool(v) and v != "0"

    def store(self, node, v):
        if node[0] == "var":
            self.vars[node[1]] = v
        elif node[0] == "item":
            self.vars.setdefault(node[1], {})[self.show(self.value(node[2]))] = v
        else:
            raise _Fail("awk: only a name can be counted up")

    def value(self, e):
        kind = e[0]
        if kind == "value":
            return float(e[1]) if isinstance(e[1], (int, float)) else e[1]
        if kind == "field":
            n = int(self.num(self.value(e[1])))
            return self.text if n == 0 else self.fields[n - 1] if n <= len(self.fields) else ""
        if kind == "var":
            if e[1] in ("NR", "NF"):
                return float(self.nr if e[1] == "NR" else len(self.fields))
            v = self.vars.get(e[1], "")
            if isinstance(v, dict):
                raise _Fail(f"awk: {e[1]} is a table, so say which entry: {e[1]}[...]")
            return v
        if kind == "item":
            return self.vars.setdefault(e[1], {}).setdefault(self.show(self.value(e[2])), "")
        if kind == "match":
            return float(bool(e[1].search(self.text)))
        if kind == "not":
            return float(not self.true(self.value(e[1])))
        if kind in ("and", "or"):
            left = self.true(self.value(e[1]))
            return float((left and self.true(self.value(e[2]))) if kind == "and" else (left or self.true(self.value(e[2]))))
        if kind == "join":
            return self.show(self.value(e[1])) + self.show(self.value(e[2]))
        if kind == "sum":
            a, b = self.num(self.value(e[2])), self.num(self.value(e[3]))
            if e[1] in "/%" and b == 0:
                raise _Fail("awk: division by zero")
            return {"+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b, "/": lambda: a / b, "%": lambda: float(a % b)}[e[1]]()
        if kind == "set":
            v = self.value(e[3])
            if e[2] != "=":
                old = self.num(self.value(e[1]))
                v = old + self.num(v) if e[2] == "+=" else old - self.num(v)
            self.store(e[1], v)
            return v
        if kind == "bump":
            old = self.num(self.value(e[1]))
            self.store(e[1], old + e[2])
            return old
        if kind == "call":
            args = [self.value(a) for a in e[2]] or [self.text]
            text = self.show(args[0])
            if e[1] == "length":
                return float(len(text))
            if e[1] == "substr":
                start = int(self.num(args[1])) - 1
                return text[max(0, start):] if len(args) < 3 else text[max(0, start):start + int(self.num(args[2]))]
            return text.lower() if e[1] == "tolower" else text.upper()
        op, a = e[1], self.value(e[2])
        if op in ("~", "!~"):
            pattern = e[3][1] if e[3][0] == "match" else re.compile(to_python(self.show(self.value(e[3])), True))
            return float(bool(pattern.search(self.show(a))) == (op == "~"))
        b = self.value(e[3])
        literal = [x[0] == "value" and isinstance(x[1], str) for x in (e[2], e[3])]
        if not any(literal) and self.looks_like_number(a) and self.looks_like_number(b):
            a, b = self.num(a), self.num(b)
        else:
            a, b = self.show(a), self.show(b)
        return float({"==": a == b, "!=": a != b, "<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b}[op])


# ------------------------------------------------------------------ the tools
def _lines(text):
    out = text.split("\n")
    return out[:-1] if out[-1] == "" else out


class _In:
    """Standard input. `read` takes one line at a time; everything else takes what's left."""

    def __init__(self, text=""):
        self.left = text

    def rest(self):
        text, self.left = self.left, ""
        return text

    def line(self):
        if not self.left:
            return None
        line, _, self.left = self.left.partition("\n")
        return line


def _options(name, args, flags="", valued="", long=None):
    """Split `-la -n 5 file` into ({"l": True, "n": "5"}, ["file"])."""
    got, rest, args = {}, [], list(args)
    while args:
        a = args.pop(0)
        if a == "--":
            return got, rest + args
        if a.startswith("--"):
            if a[2:] not in (long or {}):
                raise _Fail(f"{name}: this practice shell doesn't have the option {a}")
            got[long[a[2:]]] = True
        elif len(a) > 1 and a[0] == "-":
            for i, c in enumerate(a[1:], 2):
                if c in valued:
                    if not a[i:] and not args:
                        raise _Fail(f"{name}: option -{c} needs a value after it")
                    v = a[i:] or args.pop(0)
                    got[c] = got[c] + [v] if c in got else [v]
                    break
                if c not in flags:
                    raise _Fail(f"{name}: this practice shell doesn't have the option -{c}")
                got[c] = True
        else:
            rest.append(a)
    return got, rest


class Shell:
    def __init__(self, open_ports=(), listening=()):
        self.vars, self.status, self.screen, self.steps = {}, 0, [], 0
        self.log = []  # every (name, value) set, in order: how the app says what a name holds
        self.open_ports, self.listening = set(open_ports), list(listening)

    def set(self, name, value, log=True):
        self.vars[name] = value
        if log:
            self.log.append((name, value))

    # -- running a script
    def run(self, src):
        """Run the script. What it prints, errors included, is in self.screen; the exit code in self.status."""
        tree = _Parser(src).block()
        try:
            self.block(tree, _In(), self.screen.append)
        except _Exit:
            pass
        return "".join(self.screen)

    def block(self, tree, stdin, write):
        for and_or in tree:
            for op, (negate, cmds) in and_or:
                if (op == "&&" and self.status) or (op == "||" and not self.status):
                    continue
                self.pipeline(cmds, stdin, write)
                if negate:
                    self.status = int(not self.status)

    def pipeline(self, cmds, stdin, write):
        for i, cmd in enumerate(cmds):
            out = []
            alone = len(cmds) == 1
            saved = dict(self.vars)
            try:
                self.command(cmd, stdin, write if i == len(cmds) - 1 else out.append)
            except _Exit:
                if alone:
                    raise
            if not alone:
                self.vars = saved  # each part of a pipe runs in a shell of its own
            stdin = _In("".join(out))

    def command(self, cmd, stdin, write):
        kind, what, redirects, line = cmd
        self.steps += 1
        if self.steps > STEPS_MAX:
            raise ShellError("this ran too many commands, so it was stopped. Check for a loop that never ends", line)
        err = self.screen.append
        files = []
        self.writing = ""
        try:
            for op, word in redirects:
                if op == "2>&1":
                    err = write
                elif op in (">&2", "1>&2"):
                    write = err
                else:
                    name = " ".join(self.expand(word))
                    if op == "<":
                        stdin = _In(self.read("bash", name))
                    elif name == "/dev/null":
                        sink = lambda text: None
                        write, err = (write, sink) if op.startswith("2") else (sink, err)
                    else:
                        try:
                            fh = open(name, "a" if op.endswith(">>") else "w", encoding="utf-8", newline="")
                        except OSError as e:
                            raise _Fail(f"bash: {name}: {e.strerror}", 1)
                        files.append(fh)
                        self.writing = name if op == ">" else self.writing
                        write, err = (write, fh.write) if op.startswith("2") else (fh.write, err)
            if kind == "compound":
                self.status = 0
                self.compound(what, stdin, write)
            else:
                self.simple(what, line, stdin, write, err)
        except _Fail as e:
            err(f"{e}\n")
            self.status = e.status
        finally:
            for fh in files:
                fh.close()

    def compound(self, node, stdin, write):
        kind = node[0]
        if kind == "if":
            _, test, yes, no = node
            self.block(test, stdin, write)
            chosen = yes if self.status == 0 else no
            self.status = 0
            if isinstance(chosen, tuple):
                self.compound(chosen, stdin, write)
            else:
                self.block(chosen, stdin, write)
            return
        status = 0
        if kind == "for":
            for value in [w for word in node[2] for w in self.expand(word)]:
                self.set(node[1], value)
                self.block(node[3], stdin, write)
                status = self.status
        else:
            while True:
                self.block(node[1], stdin, write)
                if (self.status == 0) != (kind == "while"):
                    break
                self.block(node[2], stdin, write)
                status = self.status
        self.status = status

    def simple(self, words, line, stdin, write, err):
        words = list(words)
        while words and (m := re.match(r"([A-Za-z_]\w*)=", words[0].text)):
            word = words.pop(0)
            value = _Tok("word", word.line, "", word.parts[len(m.group()):])
            self.status = 0
            self.set(m.group(1), self.text(value))
        args = [w for word in words for w in self.expand(word)]
        if not args:
            return
        self.call(args, stdin, write, err)

    def call(self, args, stdin, write, err):
        name = args[0]
        tool = getattr(self, "do_" + {"[": "test", "[[": "test", "true": "ok", "false": "no"}.get(name, name), None)
        if name not in COMMANDS or tool is None:
            known = "" if re.fullmatch(r"[\w.-]+", name) is None else f" (the practice shell has: {', '.join(COMMANDS)})"
            raise _Fail(f"bash: {name}: command not found{known}", 127)
        self.name, self.err = name, err
        self.status = tool(args[1:], stdin, write) or 0

    # -- words
    def part(self, part):
        kind, text, _ = part
        if kind == "text":
            return text
        if kind == "var":
            return str(self.status) if text == "?" else self.vars.get(text, "")
        if kind == "sum":
            sums = re.sub(r"\$?([A-Za-z_]\w*)", lambda m: self.vars.get(m.group(1)) or "0", text)
            if not re.fullmatch(r"[\d\s+*/%()-]+", sums):
                raise _Fail(f"bash: can't work out $(({text}))", 1)
            return str(int(eval(sums.replace("/", "//"))))  # digits and operators only, checked above
        out = []
        before = dict(self.vars)
        try:
            self.block(_Parser(text).block(), _In(), out.append)
        except _Exit:
            pass
        self.vars = before
        return "".join(out).rstrip("\n")

    def text(self, word):
        return "".join(self.part(p) for p in word.parts)

    def expand(self, word):
        """One word as typed can become several (a variable with spaces, *.cfg) or none."""
        out, now, started = [], "", False
        magic = ""  # the same text as a glob pattern, with quoted characters made ordinary
        for p in word.parts:
            value, quoted = self.part(p), p[2]
            if quoted or p[0] == "text":
                now += value
                magic += glob.escape(value) if quoted else value
                started = started or quoted or bool(value)
                continue
            bits = re.split(r"\s+", value)
            for i, bit in enumerate(bits):
                if i and (now or started):
                    out.append((now, magic))
                    now, magic, started = "", "", False
                now += bit
                magic += bit
                started = started or bool(bit)
        if started or now:
            out.append((now, magic))
        final = []
        for text, pattern in out:
            found = sorted(glob.glob(pattern)) if re.search(r"[*?\[]", re.sub(r"\[[*?\[]\]", "", pattern)) else []
            final += found or [text]
        return final

    # -- files
    def read(self, name, path):
        try:
            with open(path, encoding="utf-8", newline="") as fh:
                return fh.read()
        except OSError as e:
            raise _Fail(f"{name}: {path}: {e.strerror}", 2 if name in ("grep", "sort", "awk") else 1)

    def inputs(self, files, stdin):
        """(file name, text) for each file, or what came down the pipe. A missing file is reported and skipped."""
        if not files:
            return [("", stdin.rest())]
        out = []
        for f in files:
            try:
                out.append((f, stdin.rest() if f == "-" else self.read(self.name, f)))
            except _Fail as e:
                self.err(f"{e}\n")
                self.missing = e.status
        return out

    def all(self, files, stdin):
        return "".join(t if t.endswith("\n") or not t else t + "\n" for _, t in self.inputs(files, stdin))

    missing = 0

    def result(self, status=0):
        status, self.missing = self.missing or status, 0
        return status

    # -- commands
    def do_ok(self, args, stdin, write):
        return 0

    def do_no(self, args, stdin, write):
        return 1

    def do_echo(self, args, stdin, write):
        end = "\n"
        if args and args[0] == "-n":
            args, end = args[1:], ""
        write(" ".join(args) + end)

    def do_printf(self, args, stdin, write):
        if not args:
            raise _Fail("printf: usage: printf format [values]")
        form = args[0].replace("\\n", "\n").replace("\\t", "\t")
        spots = len(re.findall(r"%[-\d]*[sd]", form))
        values = args[1:]
        while True:
            now, values = values[:spots], values[spots:]
            it = iter(now + [""] * (spots - len(now)))
            write(re.sub(r"%([-\d]*)[sd]", lambda m: f"%{m.group(1)}s" % next(it), form).replace("%%", "%"))
            if not values or not spots:
                return

    def do_cat(self, args, stdin, write):
        got, files = _options("cat", args, "n")
        text = "".join(t for _, t in self.inputs(files, stdin))
        write("".join(f"{i:>6}\t{l}\n" for i, l in enumerate(_lines(text), 1)) if "n" in got else text)
        return self.result()

    def do_ls(self, args, stdin, write):
        got, files = _options("ls", args, "1a")
        out = []
        for f in files or ["."]:
            if os.path.isdir(f):
                out += sorted(n for n in os.listdir(f) if "a" in got or not n.startswith("."))
            elif os.path.exists(f):
                out.append(f)
            else:
                self.err(f"ls: cannot access '{f}': No such file or directory\n")
                self.missing = 2
        write("".join(n + "\n" for n in out))
        return self.result()

    def do_grep(self, args, stdin, write):
        got, rest = _options("grep", args, "vEiqnowcLlhFrsH", "e", {"invert-match": "v", "extended-regexp": "E", "ignore-case": "i", "quiet": "q", "count": "c", "line-number": "n"})
        patterns = got.get("e") or rest[:1]
        files = rest if "e" in got else rest[1:]
        if not patterns:
            raise _Fail("grep: needs a pattern: grep PATTERN FILE")
        if "r" in got:
            files = [f for top in files or ["."] for f in _walk(top) if os.path.isfile(f)]
        parts = [re.escape(p) if "F" in got else to_python(p, "E" in got) for p in patterns]
        source = "|".join(f"(?:{p})" for p in parts)
        if "w" in got:
            source = rf"(?<!\w)(?:{source})(?!\w)"
        try:
            pattern = re.compile(source, re.I if "i" in got else 0)
        except re.error as e:
            raise _Fail(f"grep: this pattern can't be read: {e.msg}")
        many = (len(files) > 1 or "r" in got or "H" in got) and "h" not in got
        hit = False
        if self.writing in files:
            raise _Fail(f"grep: {self.writing}: input file is also the output")
        for name, text in self.inputs(files, stdin):
            lead = f"{name}:" if many else ""
            lines = [(n, l) for n, l in enumerate(_lines(text), 1) if bool(pattern.search(l)) != ("v" in got)]
            hit = hit or bool(lines) != ("L" in got)
            if "q" in got:
                continue
            if "l" in got or "L" in got:
                if bool(lines) == ("l" in got):
                    write(name + "\n")
            elif "c" in got:
                write(f"{lead}{len(lines)}\n")
            else:
                for n, l in lines:
                    lead_n = lead + (f"{n}:" if "n" in got else "")
                    found = [m.group() for m in pattern.finditer(l) if m.group()] if "o" in got and "v" not in got else [] if "o" in got else [l]
                    write("".join(f"{lead_n}{f}\n" for f in found))
        status, self.missing = self.missing, 0
        return 0 if hit and "q" in got else status or int(not hit)

    def do_awk(self, args, stdin, write):
        got, rest = _options("awk", args, "", "F")
        if not rest:
            raise _Fail("awk: needs a program in single quotes: awk '{print $1}' FILE")
        sep = got.get("F", [None])[-1]
        sep = None if sep == " " else "\t" if sep in ("\\t", "t") else sep
        program = _Awk(rest[0], sep)
        program.run(self.all(rest[1:], stdin), write)
        return self.result()

    def do_sort(self, args, stdin, write):
        got, files = _options("sort", args, "rnuV", "kt")
        lines = _lines(self.all(files, stdin))
        num = lambda s: float(m.group()) if (m := re.match(r"\s*-?\d*\.?\d+", s)) else 0.0
        numeric, reverse = "n" in got, "r" in got
        keys = []
        for k in got.get("k", []):
            m = re.fullmatch(r"(\d+)([nr]*)(?:,(\d+)([nr]*))?", k)
            if not m:
                raise _Fail(f"sort: this practice shell can't read the key {k}")
            flags = m.group(2) + (m.group(4) or "")
            keys.append((int(m.group(1)), int(m.group(3)) if m.group(3) else None, "n" in flags or (numeric and not flags), "r" in flags or (reverse and not flags)))
        sep = got.get("t", [None])[-1]

        def field(line, first, last):
            if sep is None:
                parts = re.findall(r"\s*\S+", line)
                return "".join(parts[first - 1:last])
            return sep.join(line.split(sep)[first - 1:last])

        if "V" in got:
            lines.sort(key=lambda l: [(1, int(b), "") if b.isdigit() else (0, 0, b) for b in re.split(r"(\d+)", l) if b], reverse=reverse)
        elif keys:
            lines.sort(reverse=reverse)
            for first, last, n, r in reversed(keys):
                lines.sort(key=lambda l: num(field(l, first, last)) if n else field(l, first, last), reverse=r)
        else:
            lines.sort(reverse=reverse)
            if numeric:
                lines.sort(key=num, reverse=reverse)
        if "u" in got:
            seen, kept = set(), []
            for l in lines:
                k = tuple(num(field(l, f, t)) if n else field(l, f, t) for f, t, n, _ in keys) or (num(l) if numeric else l)
                if k not in seen:
                    seen.add(k)
                    kept.append(l)
            lines = kept
        write("".join(l + "\n" for l in lines))
        return self.result()

    def do_uniq(self, args, stdin, write):
        got, files = _options("uniq", args, "cdu")
        runs = []
        for l in _lines(self.all(files, stdin)):
            if runs and runs[-1][1] == l:
                runs[-1][0] += 1
            else:
                runs.append([1, l])
        for n, l in runs:
            if ("d" in got and n < 2) or ("u" in got and n > 1):
                continue
            write(f"{n:>7} {l}\n" if "c" in got else l + "\n")
        return self.result()

    def do_wc(self, args, stdin, write):
        got, files = _options("wc", args, "lwc")
        want = [k for k in "lwc" if k in got] or list("lwc")
        rows = [({"l": t.count("\n"), "w": len(t.split()), "c": len(t.encode())}, n) for n, t in self.inputs(files, stdin)]
        if len(rows) > 1:
            rows.append(({k: sum(r[0][k] for r in rows) for k in "lwc"}, "total"))
        width = 1 if len(want) == 1 and len(rows) == 1 else 7 if not files else len(str(sum(r[0]["c"] for r in rows[:len(files)])))
        for counts, name in rows:
            write(" ".join(f"{counts[k]:>{width}}" for k in want) + (f" {name}" if name else "") + "\n")
        return self.result()

    def ends(self, name, args, stdin, write):
        if args and re.fullmatch(r"-\d+", args[0]):
            args = ["-n", args[0][1:], *args[1:]]
        got, files = _options(name, args, "", "n")
        n = got.get("n", ["10"])[-1]
        if not re.fullmatch(r"[+-]?\d+", n):
            raise _Fail(f"{name}: invalid number of lines: '{n}'", 1)
        inputs = self.inputs(files, stdin)
        for i, (f, text) in enumerate(inputs):
            if len(files) > 1:
                write(("\n" if i else "") + f"==> {f} <==\n")
            lines = text.splitlines(keepends=True)
            k = int(n)
            if name == "head":
                write("".join(lines[:k]))
            else:
                write("".join(lines[k - 1 if k else 0:] if n[0] == "+" else lines[-abs(k):] if k else []))
        return self.result()

    def do_head(self, args, stdin, write):
        return self.ends("head", args, stdin, write)

    def do_tail(self, args, stdin, write):
        return self.ends("tail", args, stdin, write)

    def do_cut(self, args, stdin, write):
        got, files = _options("cut", args, "s", "dfc")
        if "f" not in got and "c" not in got:
            raise _Fail("cut: say which fields you want, like -f1", 1)
        want = set()
        for bit in (got.get("f") or got.get("c"))[-1].split(","):
            m = re.fullmatch(r"(\d*)(-?)(\d*)", bit)
            if not m or not bit.strip("-"):
                raise _Fail(f"cut: invalid field: '{bit}'", 1)
            first = int(m.group(1) or 1)
            want |= set(range(first, (int(m.group(3)) if m.group(3) else 500 if m.group(2) else first) + 1))
        sep = got.get("d", ["\t"])[-1]
        for l in _lines(self.all(files, stdin)):
            if "c" in got:
                write("".join(c for i, c in enumerate(l, 1) if i in want) + "\n")
            elif sep in l:
                write(sep.join(p for i, p in enumerate(l.split(sep), 1) if i in want) + "\n")
            elif "s" not in got:
                write(l + "\n")
        return self.result()

    def do_tr(self, args, stdin, write):
        got, sets = _options("tr", args, "ds")
        sets = [re.sub(r"(.)-(.)", lambda m: "".join(map(chr, range(ord(m.group(1)), ord(m.group(2)) + 1))), s.replace("\\n", "\n").replace("\\t", "\t")) for s in sets]
        text = stdin.rest()
        if "d" in got:
            write("".join(c for c in text if c not in sets[0]))
            return
        if "s" in got and len(sets) == 1:
            write(re.sub("([" + re.escape(sets[0]) + "])\\1+", r"\1", text))
            return
        if len(sets) != 2:
            raise _Fail("tr: needs two sets of characters: tr 'a-z' 'A-Z'", 1)
        a, b = sets
        write(text.translate(str.maketrans(a, (b + b[-1] * len(a))[: len(a)])))

    def do_seq(self, args, stdin, write):
        try:
            nums = [int(a) for a in args]
            first, step, last = (1, 1, nums[0]) if len(nums) == 1 else (nums[0], 1, nums[1]) if len(nums) == 2 else nums
        except (ValueError, IndexError):
            raise _Fail("seq: give it whole numbers, like seq 1 10", 1)
        write("".join(f"{n}\n" for n in range(first, last + (1 if step > 0 else -1), step)))

    def do_sleep(self, args, stdin, write):
        return 0  # nothing here is worth waiting for

    def do_date(self, args, stdin, write):
        if len(args) > 1 or (args and not args[0].startswith("+")):
            raise _Fail("date: this practice shell has date and date +FORMAT, like date +%F", 1)
        now = datetime.datetime.now()
        form = args[0][1:] if args else "%a %b %e %H:%M:%S UTC %Y"
        write(now.strftime(form.replace("%F", "%Y-%m-%d").replace("%T", "%H:%M:%S")) + "\n")

    def do_read(self, args, stdin, write):
        _, names = _options("read", args, "r")
        line = stdin.line()
        names = names or ["REPLY"]
        parts = (line or "").strip().split(None, len(names) - 1)
        for i, n in enumerate(names):
            self.set(n, parts[i] if i < len(parts) else "", log=line is not None)
        return int(line is None)

    def do_test(self, args, stdin, write):
        closer = {"[": "]", "[[": "]]"}.get(self.name)
        if closer:
            if not args or args[-1] != closer:
                raise _Fail(f"bash: [: missing `{closer}'")
            args = args[:-1]
        negate = bool(args) and args[0] == "!"
        args = args[1:] if negate else args
        if not args:
            ok = False
        elif len(args) == 1:
            ok = bool(args[0])
        elif len(args) == 2:
            tests = {"-f": os.path.isfile, "-d": os.path.isdir, "-e": os.path.exists, "-z": lambda s: not s, "-n": bool,
                     "-s": lambda p: os.path.exists(p) and os.path.getsize(p) > 0}
            if args[0] not in tests:
                raise _Fail(f"bash: {self.name}: {args[0]}: unary operator expected")
            ok = tests[args[0]](args[1])
        elif len(args) == 3 and args[1] in ("=", "==", "!="):
            ok = (args[0] == args[2]) != (args[1] == "!=")
        elif len(args) == 3 and args[1] in ("-eq", "-ne", "-gt", "-ge", "-lt", "-le"):
            try:
                a, b = int(args[0]), int(args[2])
            except ValueError:
                bad = args[0] if not re.fullmatch(r"-?\d+", args[0]) else args[2]
                raise _Fail(f"bash: {self.name}: {bad}: integer expression expected")
            ok = {"-eq": a == b, "-ne": a != b, "-gt": a > b, "-ge": a >= b, "-lt": a < b, "-le": a <= b}[args[1]]
        else:
            raise _Fail(f"bash: {self.name}: too many arguments")
        return int(ok == negate)

    def do_exit(self, args, stdin, write):
        self.status = int(args[0]) if args else self.status
        raise _Exit

    def do_cp(self, args, stdin, write):
        return self.move("cp", args, shutil.copyfile)

    def do_mv(self, args, stdin, write):
        return self.move("mv", args, os.replace)

    def move(self, name, args, how):
        _, files = _options(name, args, "f")
        if len(files) < 2:
            raise _Fail(f"{name}: needs a file and where to put it", 1)
        *sources, target = files
        for s in sources:
            if not os.path.isfile(s):
                raise _Fail(f"{name}: cannot stat '{s}': No such file or directory", 1)
            to = os.path.join(target, os.path.basename(s)) if os.path.isdir(target) else target
            how(s, to)

    def do_rm(self, args, stdin, write):
        got, files = _options("rm", args, "f")
        status = 0
        for f in files:
            if os.path.isfile(f):
                os.remove(f)
            elif os.path.isdir(f):
                self.err(f"rm: cannot remove '{f}': Is a directory\n")
                status = 1
            elif "f" not in got:
                self.err(f"rm: cannot remove '{f}': No such file or directory\n")
                status = 1
        return status

    def do_mkdir(self, args, stdin, write):
        got, dirs = _options("mkdir", args, "p")
        for d in dirs:
            try:
                os.makedirs(d, exist_ok="p" in got)
            except OSError as e:
                raise _Fail(f"mkdir: cannot create directory '{d}': {e.strerror}", 1)

    def do_touch(self, args, stdin, write):
        for f in args:
            with open(f, "a", encoding="utf-8"):
                os.utime(f)

    def do_find(self, args, stdin, write):
        tops = []
        while args and not args[0].startswith("-"):
            tops.append(args[0])
            args = args[1:]
        tests, action = [], None
        while args:
            flag, args = args[0], args[1:]
            if flag == "-print":
                continue
            if flag == "-delete":
                action = (["rm"], "+")
                continue
            if not args:
                raise _Fail(f"find: missing argument to '{flag}'", 1)
            v = args[0]
            if flag == "-exec":
                end = next((i for i, a in enumerate(args) if a in (";", "+")), None)
                if end is None:
                    raise _Fail("find: missing argument to '-exec'", 1)
                action, args = (args[:end], args[end]), args[end + 1:]
                continue
            if flag == "-type" and v in "fd":
                tests.append(lambda p, v=v: os.path.isfile(p) if v == "f" else os.path.isdir(p))
            elif flag == "-name":
                tests.append(lambda p, v=v: fnmatch.fnmatchcase(os.path.basename(p), v))
            elif flag in ("-mtime", "-mmin") and re.fullmatch(r"[+-]?\d+", v):
                unit = 86400 if flag == "-mtime" else 60
                tests.append(lambda p, v=v, unit=unit: _age(p, unit, v))
            else:
                raise _Fail(f"find: this practice shell doesn't have {flag} {v}", 1)
            args = args[1:]
        found, status = [], 0
        for top in tops or ["."]:
            if not os.path.exists(top):
                self.err(f"find: '{top}': No such file or directory\n")
                status = 1
            found += [p for p in _walk(top) if all(t(p) for t in tests)]
        if not action:
            write("".join(p + "\n" for p in found))
            return status
        cmd, how = action
        if how == "+":
            if found:
                self.call([a for part in cmd for a in (found if part == "{}" else [part])] + (found if cmd == ["rm"] else []), stdin, write, self.err)
        else:
            for p in found:
                self.call([a.replace("{}", p) for a in cmd], stdin, write, self.err)
        return status

    # -- the network, which is pretend: the question says which ports are open
    def do_nc(self, args, stdin, write):
        got, rest = _options("nc", args, "zv", "w")
        if "z" not in got or len(rest) != 2:
            raise _Fail("nc: this practice shell has nc -z HOST PORT, which only tests a port", 1)
        ok = (rest[0], int(rest[1])) in self.open_ports
        if "v" in got:
            self.err(f"Connection to {rest[0]} {rest[1]} port [tcp/*] succeeded!\n" if ok else f"nc: connect to {rest[0]} port {rest[1]} (tcp) failed: Connection refused\n")
        return int(not ok)

    def do_netstat(self, args, stdin, write):
        got, _ = _options("netstat", args, "tuln")
        write("Active Internet connections (only servers)\n" if "l" in got else "Active Internet connections (w/o servers)\n")
        write("Proto Recv-Q Send-Q Local Address           Foreign Address         State\n")
        for proto, local, foreign, state in self.listening:
            if (state == "LISTEN") != ("l" in got) or not ({"t", "u"} & set(got) <= {proto[0]} or proto[0] in got):
                continue
            if "n" not in got:
                local, foreign = (re.sub(r":(\d+)$", lambda m: ":" + SERVICES.get(m.group(1), m.group(1)), a) for a in (local, foreign))
            write(f"{proto:<5} {0:>6} {0:>6} {local:<23} {foreign:<23} {state}\n")


SERVICES = {"22": "ssh", "80": "http", "443": "https", "179": "bgp", "53": "domain", "123": "ntp", "161": "snmp"}


def _age(path, unit, wanted):
    age = int((time.time() - os.path.getmtime(path)) // unit)
    n = int(wanted.lstrip("+-"))
    return age > n if wanted[0] == "+" else age < n if wanted[0] == "-" else age == n


def _walk(top):
    yield top
    if os.path.isdir(top):
        for name in sorted(os.listdir(top)):
            yield from _walk(os.path.join(top, name))


COMMANDS = [
    "awk", "cat", "cp", "cut", "date", "echo", "exit", "false", "find", "grep", "head", "ls", "mkdir", "mv", "nc", "netstat", "printf", "read",
    "rm", "seq", "sleep", "sort", "tail", "test", "[", "[[", "touch", "tr", "true", "uniq", "wc",
]
