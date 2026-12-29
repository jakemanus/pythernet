"""What every variable in a question holds, found by running the code rather than by hand.

A learner shouldn't have to work out that `parts` is a list before they can start on the real question. So for
each name a question's code sets, this says what kind of thing it is and what it holds the first time it's set.
Standard library only: the app runs this in Pyodide too, for lessons written in the app.
"""
from __future__ import annotations

import ast
import contextlib
import io
import pprint
import re
import types
import warnings

from pfpp.harness import fresh_simulators
from pfpp.shellwords import shell_names

REC = "__holds__"
MAX_VALUE = 90
MAX_LINES = 6
MAX_ROWS = 14

FOUND = ". It found"  # ends what is said of a match, just before the text it matched

# type name -> what to call one of them, and several of them
KINDS = {
    "str": ("text", "pieces of text"), "int": ("a number", "numbers"), "float": ("a number with a decimal point", "decimal numbers"),
    "bool": ("True or False", "True or False values"), "list": ("a list", "lists"), "dict": ("a dict", "dicts"), "Counter": ("a Counter, a dict that counts", "Counters"),
    "tuple": ("a tuple, a fixed group of values", "tuples"), "set": ("a set, a group with no repeats", "sets"),
    "Match": ("a match object (you get None instead when nothing fits)" + FOUND, "match objects"), "Pattern": ("a saved search pattern", "saved patterns"),
    "generator": ("results handed out one at a time, not a list", "generators"), "Response": ("the API's reply, a Response object", "Response objects"),
    "Session": ("a Session, which remembers settings for every request", "Sessions"), "_Connection": ("an open connection to a device", "connections"),
    "IPv4Address": ("an address object, not text", "address objects"), "IPv4Network": ("a network object, not text", "network objects"),
    "IPv4Interface": ("an address with its network, not text", "interface objects"),
    "IPv6Address": ("an IPv6 address object, not text", "IPv6 address objects"), "IPv6Network": ("an IPv6 network object, not text", "IPv6 network objects"),
    "StringIO": ("an open file", "open files"), "TextIOWrapper": ("an open file", "open files"), "DictReader": ("a CSV reader that gives one dict per row", "CSV readers"),
    "DictWriter": ("a CSV writer that takes dicts: you give it rows and it writes them to its file", "CSV writers"),
    "ArgumentParser": ("a parser: it reads what was typed after the script's name", "parsers"),
    "Namespace": ("an object with what was typed, one value per argument", "argument objects"),
    "reader": ("a CSV reader that gives one list per row", "CSV readers"), "writer": ("a CSV writer: you give it rows and it writes them to its file", "CSV writers"),
}


UNKNOWN = "that's part of what you're working out"


class _Binding:
    def __init__(self, name, scope, role, line, value):
        self.name, self.scope, self.role, self.line, self.value = name, scope, role, line, value
        self.first = _snap(value)
        self.start = value if isinstance(value, str) else None  # other values may be changed in place later
        self.kind, self.shown, self.size = describe(value)
        self.changes = False
        self.looks = {str(value), repr(value), *([str(self.size)] if self.size is not None else [])}
        if self.kind.endswith(FOUND):
            self.looks.add(value.group())
        self.is_none = value is None

    def again(self, value):
        self.changes = self.changes or _snap(value) != self.first
        self.value = value


def _snap(value):
    if isinstance(value, io.IOBase):
        return "an open file"  # opening another one under the same name isn't a change worth explaining
    try:
        return f"{type(value).__name__}:{value!r}"
    except Exception:
        return type(value).__name__


def _long(value):
    """Lists and dicts too long for one line, laid out so their shape shows."""
    if len(repr(value)) <= 60:
        return repr(value)
    lines = pprint.pformat(value, width=44, sort_dicts=False).splitlines()
    return "\n".join(lines[:MAX_ROWS] + ["…"] * (len(lines) > MAX_ROWS))


def _short(text):
    return text if len(text) <= MAX_VALUE else text[: MAX_VALUE - 1].rstrip() + "…"


def describe(value):
    """(what kind of thing, how it looks in Python or "", how many items or None)."""
    name = type(value).__name__
    if value is None:
        return "None, Python's word for nothing", "", None
    if isinstance(value, (types.FunctionType, types.BuiltinFunctionType)):
        return "a function", "", None
    if isinstance(value, BaseException):
        return "the error that was caught", "", None
    if name not in KINDS:
        return f"a {name} object", "", None
    one = KINDS[name][0]
    if isinstance(value, bool):
        return one, repr(value), None
    if isinstance(value, str):
        if not value:
            return "empty text", "''", 0
        lines = value.splitlines()
        if len(lines) > 1:
            shown = [_short(line) for line in lines[:MAX_LINES]] + ["…"] * (len(lines) > MAX_LINES)
            return f"text, {len(lines)} lines in one string", "\n".join(shown), None
        return one, _short(repr(value)), None
    if isinstance(value, (list, tuple, set, dict)):
        n = len(value)
        if not n:
            return f"an empty {'dict' if isinstance(value, dict) else name}, with nothing in it", repr(value), 0
        if isinstance(value, dict):
            return f"{one} with {n} key{'s' * (n != 1)}", _long(value), n
        inside = {type(v).__name__ for v in value}
        if len(inside) == 1 and (only := inside.pop()) in KINDS:
            what = KINDS[only][1] if n > 1 else re.sub(r"^text$", "piece of text", re.sub(r"^an? ", "", KINDS[only][0].split(",")[0]))
        else:
            what = "items" if n > 1 else "item"
        lead = "a list" if name == "list" else one.split(",")[0]
        plain = all(type(v).__name__ in ("str", "int", "float", "bool", "list", "dict", "tuple", "NoneType") for v in value)
        return f"{lead} of {n} {what}", _long(value) if plain else _short("[" + ", ".join(map(str, value)) + "]"), n
    if name == "Match":
        return one, _short(repr(value.group())), None
    if name.startswith("IPv"):
        return one, str(value), None
    if name in ("int", "float"):
        return one, repr(value), None
    return one, "", None


# ------------------------------------------------------------------ watching the code run
def _names(target):
    return [n for n in ast.walk(target) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)]


class _Watch(ast.NodeTransformer):
    """Adds a note-taking call after everything that gives a name a value."""

    def __init__(self):
        self.scope = [""]
        self.loops = 0

    def _call(self, name, role, line):
        args = [ast.Constant(self.scope[-1]), ast.Constant(name), ast.Constant(role), ast.Constant(line), ast.Name(name, ast.Load())]
        return ast.Call(ast.Name(REC, ast.Load()), args, [])

    def _notes(self, names, role, line):
        return [ast.Expr(self._call(n, role, line)) for n in names]

    def _assign(self, node):
        self.generic_visit(node)
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        return [node, *self._notes([n.id for t in targets for n in _names(t)], "again" if self.loops else "set", node.lineno)]

    visit_Assign = visit_AugAssign = visit_AnnAssign = _assign

    def visit_While(self, node):
        self.loops += 1
        self.generic_visit(node)
        self.loops -= 1
        return node

    def visit_For(self, node):
        self.visit_While(node)
        node.body[:0] = self._notes([n.id for n in _names(node.target)], "loop", node.lineno)
        return node

    def visit_With(self, node):
        self.generic_visit(node)
        node.body[:0] = self._notes([n.id for i in node.items if i.optional_vars for n in _names(i.optional_vars)], "again" if self.loops else "set", node.lineno)
        return node

    def visit_ExceptHandler(self, node):
        self.generic_visit(node)
        if node.name:
            node.body[:0] = self._notes([node.name], "error", node.lineno)
        return node

    def visit_FunctionDef(self, node):
        outer = self.scope[-1]
        self.scope.append(node.name)
        loops, self.loops = self.loops, 0
        self.generic_visit(node)
        self.loops = loops
        a = node.args
        node.body[:0] = self._notes([p.arg for p in [*a.posonlyargs, *a.args, *a.kwonlyargs]], "param", node.lineno)
        self.scope.pop()
        self.scope[-1] = outer
        return node

    def visit_Lambda(self, node):
        self.generic_visit(node)
        calls = [self._call(p.arg, "param", node.lineno) for p in node.args.args]
        if calls:
            node.body = ast.BoolOp(ast.And(), [*calls, node.body])
        return node

    def _comprehension(self, node):
        self.generic_visit(node)
        for g in node.generators:
            g.ifs[:0] = [self._call(n.id, "loop", node.lineno) for n in _names(g.target)]
        return node

    visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = _comprehension


def names_set(code):
    """{name: the functions it's set in} for every name the code gives a value, in order. "" is outside any function."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return {}
    found = []

    def visit(node, scope):
        for n in ast.iter_child_nodes(node):
            line, col = getattr(n, "lineno", 0), getattr(n, "col_offset", 0)
            inner = n.name if isinstance(n, ast.FunctionDef) else scope
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
                found.append((line, col, n.id, scope))
            elif isinstance(n, ast.arg):
                found.append((line, col, n.arg, scope))
            elif isinstance(n, ast.ExceptHandler) and n.name:
                found.append((line, col, n.name, scope))
            visit(n, inner)

    visit(tree, "")
    out = {}
    for _, _, name, scope in sorted(found):
        if name != "_":
            out.setdefault(name, set()).add(scope)
    return out


def _spelled_out(code):
    """Names given plain data in the code itself, like leaf1 = {...}: the learner can read it there."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return set()
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and isinstance(n.value, (ast.Constant, ast.List, ast.Dict, ast.Tuple)):
            if all(isinstance(v, (ast.Constant, ast.List, ast.Dict, ast.Tuple, ast.Load, ast.UnaryOp, ast.USub)) for v in ast.walk(n.value)):
                out |= {t.id for t in n.targets if isinstance(t, ast.Name)}
    return out


def watch(code, setup="", after=""):
    """Run setup and code; {name: [_Binding]} for each name, one per place that means something different.

    `after` runs last, only to see what goes into functions the code itself doesn't call.
    """
    seen: dict[tuple, _Binding] = {}

    def rec(scope, name, role, line, value):
        key = (scope, name)
        if key in seen:
            seen[key].again(value)
        else:
            seen[key] = _Binding(name, scope, role, line, value)
        return True

    ns = {"__name__": "__main__", REC: rec, "check": lambda *a: None, "check_style": lambda **k: None}
    fresh_simulators()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for source in (setup, code, after):
            if source is after:
                for b in seen.values():
                    b.changes = b.changes or _snap(b.value) != b.first
                settled = {key: b.changes for key, b in seen.items()}
            try:
                tree = _Watch().visit(ast.parse(source))
                exec(compile(ast.fix_missing_locations(tree), "<question>", "exec"), ns)
            except BaseException as exc:  # broken on purpose, or an unfinished starter: keep what we saw
                if isinstance(exc, KeyboardInterrupt):
                    raise
    out: dict[str, list[_Binding]] = {}
    for key, b in seen.items():
        b.changes = settled.get(key, b.changes or _snap(b.value) != b.first)
        same = [o for o in out.get(b.name, []) if o.first == b.first or o.kind == b.kind == "a function"]
        if same:
            same[0].changes = same[0].changes or (b.changes and b.role != "param")
        else:
            out.setdefault(b.name, []).append(b)
    return out


# ------------------------------------------------------------------ putting it in words
def _row(b, hide_value=False, where=""):
    what, value = b.kind, b.shown
    if hide_value:
        what = re.sub(r" of \d+ (?=\w)", " of ", re.sub(r" with \d+ keys?$", "", what)).replace("of piece of text", "of text").replace("of pieces of text", "of text")
        what, value = what.removesuffix(FOUND), ""
    more = {
        "loop": "That's the first one. Each time round the loop gives the next.",
        "param": "That's what the function is given here.",
    }.get(b.role, "")
    if b.role == "again" and b.changes:
        more = "That's the first time round the loop. It's set again each time."
    elif b.role == "again" and not value:
        more = "It's set again each time round the loop."
    elif b.role == "set" and b.changes:
        more = "That's how it starts. The code changes it later."
    if not value and more:
        more = {"loop": "Each time round the loop gives the next one."}.get(b.role, more)
    return row(b.name, what + where, value, more)


def row(name, what, value="", more=""):
    return {"name": name, "what": what, "value": value, "more": more}


def _gives_it_away(b, answer, code):
    """Would showing this value hand over the answer to a "what does it print" question?"""
    if b.role in ("error", "param"):
        return False
    lines = code.splitlines()
    source = lines[b.line - 1] if 0 < b.line <= len(lines) else ""
    if (b.shown and b.shown in source) or (b.is_none and "None" in source):
        return False  # it's written right there
    return b.is_none or answer in b.looks or any(line in b.looks for line in answer.splitlines())


def explain_names(names, watched, told, answer=None, code=""):
    """(rows, names nothing could be said about). One row per name: the author's words, else what we saw."""
    rows, untold = [], []
    for name, scopes in names.items():
        if name in told:
            rows.append(row(name, told[name]))
            continue
        found = watched.get(name, [])
        found = [b for b in found if b.scope in scopes] or found
        if any(answer is not None and b.is_none and _gives_it_away(b, answer, code) for b in found):
            found = []
        if not found:
            untold.append(name)
            rows.append(row(name, UNKNOWN))
        for b in found:
            where = f" (inside {b.scope})" if len(found) > 1 and b.scope else ""
            rows.append(_row(b, answer is not None and _gives_it_away(b, answer, code), where))
    return rows, untold


# ------------------------------------------------------------------ one question at a time
def _merge(*runs):
    """Bindings from several versions of the code: the first version that sets a name speaks for it."""
    out = {}
    for run in runs:
        for name, found in run.items():
            out.setdefault(name, found)
    return out


def _filled(step):
    return re.sub(r"\{(\d+)\}", lambda m: step.answer[int(m.group(1))], step.code)


def question_code(step):
    """Every piece of code a question shows, with blanks filled and bugs fixed."""
    kind = getattr(step, "type", "lab")
    if kind in ("predict", "choose"):
        return [step.code]
    if kind == "tap_fill":
        return [_filled(step)]
    if kind == "reorder":
        return ["\n".join(step.lines)]
    if kind == "spot_bug":
        lines = step.code.splitlines()
        lines[step.bug_line] = step.fixed_line
        return ["\n".join(lines)]
    if kind == "another_way":
        return [step.reference, *(v.code for v in step.variants)]
    return [step.starter]  # code steps, labs and tickets


HEADINGS = {
    "tap_fill": "What each name holds once the blanks are right",
    "spot_bug": "What each name should hold once the bug is fixed",
}


def question_names(step):
    """(heading, rows, untold) for any question or lab. `step.holds` has the author's words where a run can't tell."""
    kind, setup, given = getattr(step, "type", "lab"), getattr(step, "setup", ""), getattr(step, "given", {})
    answer = step.options[step.answer].strip() if kind == "predict" else None
    codes = question_code(step)
    code = codes[0]
    if step.lang == "shell":
        return HEADINGS.get(kind, "What each name holds"), *shell_names(codes + ([step.solution] if kind in ("code", "lab") else []), setup, step.holds, answer)
    if kind in ("code", "lab"):
        # the checks call the learner's functions, which shows what goes into them
        first, done = watch(code, setup, step.checks), watch(step.solution, setup, step.checks)
        seen = _merge(first, done)
    else:
        first = seen = _merge(*(watch(c, setup) for c in codes))
    names = {}
    for source in ([] if given else [setup]) + codes:
        for name, scopes in names_set(source).items():
            if not name.startswith("_") and not _is_function(seen, name):
                names.setdefault(name, set()).update(scopes)
    rows, untold = explain_names(names, seen, step.holds, answer, code)

    # Long values that are already on screen aren't repeated.
    on_screen = [*given.values(), *getattr(step, "files", {}).values()]
    spelled = set().union(*(_spelled_out(c) for c in [setup, *codes]))
    for r in rows:
        if kind in ("code", "lab"):
            if r["what"].startswith("None"):
                r["what"], r["more"] = "None for now", "You give it a value."
            elif r["name"] not in first and r["name"] not in step.holds:
                r["more"] = " ".join(filter(None, [r["more"], "You'll see this once your code works."]))
        if "\n" not in r["value"]:
            continue
        text = next((b.start for b in seen.get(r["name"], []) if b.shown == r["value"]), None)
        if r["name"] in spelled:
            r["value"] = ""
            r["what"] += ", written out in the code"
        elif isinstance(text, str) and any(text.strip() in t for t in on_screen):
            r["value"] = ""
            r["what"] += ", the same text you can see on this page"
    return HEADINGS.get(kind, "What each name holds"), rows, untold


def _is_function(seen, name):
    return bool(seen.get(name)) and all(b.kind == "a function" for b in seen[name])
