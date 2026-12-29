"""Run learner code, then its checks, and report what happened.

This file has no imports outside the standard library so the app can load
the very same source into Pyodide. Keep it that way.
"""
import ast
import contextlib
import io
import sys
import traceback
import types

LEARNER_FILE = "<your code>"


def _calls(node):
    return isinstance(node, ast.Call)


def _calls_method(name):
    return lambda n: _calls(n) and isinstance(n.func, ast.Attribute) and n.func.attr == name


# Ways to write something, by the name learners see, and how to spot each one in parsed code.
STYLES = {
    "an f-string": lambda n: isinstance(n, ast.JoinedStr),
    "a list comprehension": lambda n: isinstance(n, ast.ListComp),
    "a dict comprehension": lambda n: isinstance(n, ast.DictComp),
    "a for loop": lambda n: isinstance(n, ast.For),
    "an if statement": lambda n: isinstance(n, ast.If),
    "a conditional expression": lambda n: isinstance(n, ast.IfExp),
    "try / except": lambda n: isinstance(n, ast.Try),
    "a with block": lambda n: isinstance(n, ast.With),
    "chained methods": lambda n: (
        _calls(n) and isinstance(n.func, ast.Attribute) and _calls(n.func.value) and isinstance(n.func.value.func, ast.Attribute)
    ),
    "unpacking": lambda n: isinstance(n, ast.Assign) and any(isinstance(t, (ast.Tuple, ast.List)) for t in n.targets),
    ".format()": _calls_method("format"),
    ".get()": _calls_method("get"),
    ".isdigit()": _calls_method("isdigit"),
    "Counter()": lambda n: _calls(n) and getattr(n.func, "id", getattr(n.func, "attr", None)) == "Counter",
}


def _style_results(code, uses, avoids):
    """Check how code is written, not what it does. Comments and strings don't count."""
    nodes = list(ast.walk(ast.parse(code)))
    results = []
    for style in uses:
        found = any(STYLES[style](n) for n in nodes)
        results.append({"name": f"Uses {style}", "passed": found, "got": style if found else "none in your code", "expected": style})
    for style in avoids:
        line = min((n.lineno for n in nodes if STYLES[style](n)), default=None)
        got = "none" if line is None else f"{style} on line {line}"
        results.append({"name": f"Doesn't use {style}", "passed": line is None, "got": got, "expected": "none"})
    return results


def _traceback(exc, sources):
    """A normal Python traceback, minus this harness's own frames."""
    frames = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename in sources]
    out = []
    if frames:
        out.append("Traceback (most recent call last):")
        for f in frames:
            out.append(f'  File "{f.filename}", line {f.lineno}, in {f.name}')
            lines = sources[f.filename].splitlines()
            if f.lineno and 0 < f.lineno <= len(lines):
                out.append("    " + lines[f.lineno - 1].strip())
    out.append("".join(traceback.format_exception_only(type(exc), exc)).rstrip())
    return "\n".join(out)


def _describe_error(exc, sources):
    line = None
    for frame in traceback.extract_tb(exc.__traceback__):
        if frame.filename == LEARNER_FILE:
            line = frame.lineno
    if isinstance(exc, SyntaxError) and exc.filename == LEARNER_FILE:
        line = exc.lineno
    return {
        "type": type(exc).__name__,
        "message": str(exc),
        "line": line,
        "traceback": _traceback(exc, sources),
    }


_SIMULATED = {}  # module name -> compiled source


def simulate(modules):
    """Stand-ins for libraries that need a network (name -> Python source), importable by learner code."""
    for name, source in modules.items():
        _SIMULATED[name] = compile(source, f"<{name}>", "exec")


def fresh_simulators():
    """Put every simulated module back to its starting state, so no run sees what the last one changed."""
    for name, compiled in _SIMULATED.items():
        module = types.ModuleType(name)
        sys.modules[name] = module
        exec(compiled, module.__dict__)


_SHELL = types.ModuleType("shell")  # content/pfpp/shell.py, the practice Linux shell


def use_shell(source):
    """Load the practice shell, which runs steps written in shell commands instead of Python."""
    exec(compile(source, "<shell>", "exec"), _SHELL.__dict__)


def run_shell(code, namespace):
    """(what's on screen, exit code) of shell commands in the current folder. Setup can name ports in PORTS and LISTENING."""
    shell = _SHELL.Shell(open_ports=namespace.get("PORTS", ()), listening=namespace.get("LISTENING", ()))
    return shell.run(code), shell.status


def _run_shell_step(code, checks, setup):
    """Like run, for commands. Checks see out (what they printed), status (the exit code) and again(), which runs
    them once more after a check has changed the files, so an answer has to work rather than print the expected text."""
    results, error, text = [], None, ""

    def plain(value):
        return repr(value) if not isinstance(value, str) else "\n" + value + "\n" if "\n" in value else value or "(nothing)"

    def check(name, got, expected):
        results.append({"name": name, "passed": got == expected, "got": plain(got), "expected": plain(expected)})

    namespace = {"__name__": "__learner__", "check": check, "again": lambda: run_shell(code, namespace)[0].rstrip("\n")}
    try:
        exec(compile(setup, "<setup>", "exec"), namespace)
        text, status = run_shell(code, namespace)
        namespace.update(out=text.rstrip("\n"), status=status)
        exec(compile(checks, "<checks>", "exec"), namespace)
    except _SHELL.ShellError as exc:
        error = {"type": "Shell error", "message": str(exc), "line": exc.line, "traceback": str(exc)}
        results = []
    except Exception as exc:
        error = _describe_error(exc, {"<setup>": setup, "<checks>": checks})
    return {"ok": error is None and all(r["passed"] for r in results), "stdout": text, "error": error, "checks": results}


def run(code, checks, setup="", lang="python"):
    """Execute setup, then code, then checks. Never raises. With lang="shell" the code is Linux commands.

    Returns {"ok", "stdout", "error", "checks": [{"name", "passed", "got", "expected"}]}.
    """
    if lang == "shell":
        return _run_shell_step(code, checks, setup)
    results = []
    fresh_simulators()

    def check(name, got, expected):
        results.append({"name": name, "passed": got == expected, "got": repr(got), "expected": repr(expected)})

    def check_style(uses=(), avoids=()):
        results.extend(_style_results(code, uses, avoids))

    namespace = {"__name__": "__main__", "check": check}  # as if it was started with python script.py
    out = io.StringIO()
    error = None
    typed = sys.argv
    sys.argv = ["script.py"]  # setup can say what was typed after it
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            if setup:
                exec(compile(setup, "<setup>", "exec"), namespace)
            exec(compile(code, LEARNER_FILE, "exec"), namespace)
            if checks:
                namespace["check_style"] = check_style
                exec(compile(checks, "<checks>", "exec"), namespace)
        except BaseException as exc:  # learner code can raise anything, including SystemExit
            if isinstance(exc, KeyboardInterrupt):
                raise
            error = _describe_error(exc, {"<setup>": setup, LEARNER_FILE: code, "<checks>": checks})
            if _came_from_learner(exc):
                results = []  # checks never ran against working code
        finally:
            sys.argv = typed
    ok = error is None and all(r["passed"] for r in results)
    return {"ok": ok, "stdout": out.getvalue(), "error": error, "checks": results}


def _came_from_learner(exc):
    if isinstance(exc, SyntaxError):
        return exc.filename == LEARNER_FILE
    return any(f.filename == LEARNER_FILE for f in traceback.extract_tb(exc.__traceback__))


if __name__ == "__main__":  # tiny manual smoke test
    print(run(sys.argv[1] if len(sys.argv) > 1 else "x = 1", ""))
