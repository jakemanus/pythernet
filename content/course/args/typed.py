"""What this unit's scripts are started with. Setup fills sys.argv the way the command line would."""


def typed(line):
    """(setup, given) for a script started by typing this line."""
    return f"import sys\nsys.argv = {line.split()[1:]!r}\n", {"You typed": line}


# For checks: start the learner's main() as if a line had been typed. Gives what it printed, or how it stopped.
TYPE = '''import contextlib, io, sys
def _type(words):
    sys.argv = ["drain.py", *words.split()]
    shown = io.StringIO()
    with contextlib.redirect_stdout(shown), contextlib.redirect_stderr(shown):
        try:
            main()
        except SystemExit as stop:
            return f"stopped with exit code {stop.code or 0}"
    return shown.getvalue().strip()
'''
