"""The check harness runs learner code and its checks. The same file runs in Pyodide in the app."""
from pfpp.harness import run
from pfpp.schema import _in_dir_with


def test_passing_code_passes_every_check():
    result = run('msg = f"{1 + 1} links"', 'check("msg", msg, "2 links")')
    assert result["ok"] is True
    assert result["checks"] == [{"name": "msg", "passed": True, "got": "'2 links'", "expected": "'2 links'"}]
    assert result["error"] is None


def test_failing_check_reports_got_and_expected():
    result = run("vlan = 10", 'check("vlan is a string", vlan, "10")')
    assert result["ok"] is False
    assert result["checks"][0] == {"name": "vlan is a string", "passed": False, "got": "10", "expected": "'10'"}


def test_print_output_is_captured():
    result = run('print("leaf1")', "")
    assert result["stdout"] == "leaf1\n"


def test_exception_in_learner_code_is_reported_with_line():
    result = run("x = 1\ny = parts[3]", 'check("y", y, 1)')
    assert result["ok"] is False
    assert result["error"]["type"] == "NameError"
    assert result["error"]["line"] == 2
    assert "parts" in result["error"]["message"]
    assert result["checks"] == []


def test_no_checks_and_no_error_is_ok():
    assert run("x = 1", "")["ok"] is True


def test_setup_runs_before_learner_code():
    result = run("n = len(text.splitlines())", 'check("lines", n, 2)', setup='text = "a\\nb"')
    assert result["ok"] is True


def test_traceback_shows_learner_frames_with_their_lines_and_hides_the_harness():
    code = "def up(d):\n    return d.upper()\n\nup(42)\n"
    tb = run(code, "")["error"]["traceback"]
    assert tb.startswith("Traceback (most recent call last):")
    assert 'File "<your code>", line 4, in <module>\n    up(42)' in tb
    assert 'File "<your code>", line 2, in up\n    return d.upper()' in tb
    assert tb.endswith("AttributeError: 'int' object has no attribute 'upper'")
    assert "harness" not in tb


def test_syntax_error_traceback_points_at_the_line():
    tb = run("x = (1,\n", "")["error"]["traceback"]
    assert '<your code>' in tb and "SyntaxError" in tb


def style(code, **kw):
    """The style results for code, as {name: passed}."""
    args = ", ".join(f"{k}={v!r}" for k, v in kw.items())
    result = run(code, f"check_style({args})")
    assert result["error"] is None, result["error"]
    return {c["name"]: c["passed"] for c in result["checks"]}


STYLE_SAMPLES = {
    "an f-string": 'x = f"{1}"',
    "a list comprehension": "x = [n for n in [1]]",
    "a dict comprehension": "x = {n: 1 for n in [1]}",
    "a for loop": "for n in [1]:\n    x = n",
    "an if statement": "if True:\n    x = 1",
    "a conditional expression": "x = 1 if True else 2",
    "try / except": "try:\n    x = 1\nexcept ValueError:\n    pass",
    "a with block": "import io\nwith io.StringIO() as f:\n    x = 1",
    "chained methods": 'x = " A ".strip().lower()',
    "unpacking": "a, b = [1, 2]",
    ".format()": 'x = "{}".format(1)',
    ".get()": 'x = {}.get("a")',
    "Counter()": "from collections import Counter\nx = Counter([1])",
}


def test_each_style_is_recognised_in_its_own_sample_only_when_used():
    for name, code in STYLE_SAMPLES.items():
        assert style(code, uses=[name]) == {f"Uses {name}": True}, name
        assert style("x = 1", uses=[name]) == {f"Uses {name}": False}, name
        assert style(code, avoids=[name]) == {f"Doesn't use {name}": False}, name


def test_a_style_named_only_in_a_comment_or_string_does_not_count():
    assert style('# use .format()\nx = "a.get()"', uses=[".format()", ".get()"]) == {"Uses .format()": False, "Uses .get()": False}


def test_a_failed_style_check_says_what_is_missing_or_where_it_is():
    result = run("x = 1\nfor n in [1]:\n    x = n", 'check_style(uses=["a list comprehension"], avoids=["a for loop"])')
    assert result["ok"] is False
    assert [(c["got"], c["expected"]) for c in result["checks"]] == [
        ("none in your code", "a list comprehension"),
        ("a for loop on line 2", "none"),
    ]


def test_a_shell_step_checks_what_was_printed_the_exit_code_and_a_second_run():
    setup = 'import pathlib\npathlib.Path("a.txt").write_text("x\\n")\n'
    checks = 'check("lines", out, "1")\ncheck("exit code", status, 0)\npathlib.Path("a.txt").write_text("x\\nx\\n")\ncheck("again", again(), "2")\n'
    with _in_dir_with({}):
        assert run("grep -c x a.txt", checks, setup, "shell")["ok"]
    with _in_dir_with({}):
        cheat = run("echo 1", checks, setup, "shell")
    assert [c["passed"] for c in cheat["checks"]] == [True, True, False]


def test_a_shell_mistake_is_reported_with_its_line():
    r = run('echo ok\necho "open', "", "", "shell")
    assert not r["ok"] and r["error"]["line"] == 2 and "never closed" in r["error"]["message"]


def test_code_runs_like_a_script_that_was_started_with_nothing_after_its_name():
    r = run('import sys\nif __name__ == "__main__":\n    print(sys.argv)', "")
    assert r["stdout"] == "['script.py']\n"


def test_what_was_typed_is_forgotten_after_the_run_and_errors_for_people_are_shown():
    import sys
    before = list(sys.argv)
    r = run('import sys\nprint(sys.argv[1])\nprint("careful", file=sys.stderr)', "", 'import sys\nsys.argv = ["a.py", "leaf1"]')
    assert r["stdout"] == "leaf1\ncareful\n" and sys.argv == before
