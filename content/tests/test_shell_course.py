"""Every shell command in the course gives the same answer in real bash as in the practice shell learners use."""
import os
import subprocess
import sys

import pytest

from course import COURSE
from pfpp.holds import question_code
from pfpp.schema import Explain, _in_dir_with
from pfpp.shell import Shell


def snippets():
    for unit in COURSE.units:
        for step in [*(s for l in unit.lessons for s in l.steps), *unit.quiz, *unit.labs]:
            if step.lang != "shell":
                continue
            if isinstance(step, Explain):
                codes = [step.example]
            else:
                codes = [*question_code(step), getattr(step, "solution", ""), *getattr(step, "alternatives", [])]
                if getattr(step, "type", "") == "spot_bug":
                    codes.append(step.code)
            for i, code in enumerate(c for c in codes if c):
                if "nc -z" not in code and "netstat" not in code:  # the network is pretend
                    yield pytest.param(step, code, id=f"{step.id}-{i}")


def both(step, code):
    setup, files = getattr(step, "setup", ""), getattr(step, "files", {})

    def left():
        return {os.path.join(d, n): open(os.path.join(d, n)).read() for d, _, names in os.walk(".") for n in sorted(names)}

    with _in_dir_with(files):
        exec(setup, {})
        shell = Shell()
        ours = shell.run(code), shell.status, left()
    with _in_dir_with(files):
        exec(setup, {})
        env = {"LC_ALL": "C", "PATH": "/usr/bin:/bin"}
        real = subprocess.run(["bash", "-c", code], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        return ours, (real.stdout, real.returncode, left())


@pytest.mark.skipif(sys.platform != "linux", reason="needs GNU tools")
@pytest.mark.parametrize("step, code", list(snippets()))
def test_the_practice_shell_agrees_with_bash(step, code):
    ours, real = both(step, code)
    if "missing `]'" in ours[0]:  # bash adds where in the script it was
        assert "missing `]'" in real[0]
        return
    if "find" in code:  # find lists files in whatever order the disk has them
        ours, real = ((sorted(t.splitlines()), *rest) for t, *rest in (ours, real))
    assert list(ours) == list(real)
