"""Validate the course and export it as the JSON the app loads.

    python -m pfpp.build            write ../public/course.json
    python -m pfpp.build --check    fail if ../public/course.json is out of date
"""
from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

from pfpp import harness
from pfpp.harness import run
from pfpp.holds import question_code, question_names
from pfpp.pieces import pieces
from pfpp.shellwords import shell_pieces
from pfpp.schema import SHELL, SIMULATED, AnotherWay, Course, Explain, _in_dir_with, validate, value_of

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "public" / "course.json"
GIVEN_LABEL = "Already set for you"


def _shown_code(step):
    """All the code on screen. A spot-the-bug question shows the broken line too."""
    return question_code(step) + ([step.code] if getattr(step, "type", "") == "spot_bug" else [])


def _pieces(step, note=""):
    if step.lang == "shell":
        return shell_pieces(_shown_code(step), note)
    return pieces(_shown_code(step), note, getattr(step, "setup", ""))


def _explained(step):
    """What every name in the question holds and what every piece of its code means. Works for labs too."""
    with _in_dir_with(getattr(step, "files", {})):
        heading, rows, _ = question_names(step)
    note = getattr(step, "note", "") or getattr(step, "prompt", "")
    return {"names_heading": heading, "names": rows, "pieces": _pieces(step, note)[0]}


def _step_dict(step):
    d = dataclasses.asdict(step)
    if step.lang == "python":
        del d["lang"]  # the app takes Python as read
    if isinstance(step, Explain) and step.example:
        with _in_dir_with({}):
            d["example_output"] = run(step.example, "", step.setup, step.lang)["stdout"]
    if isinstance(step, Explain):
        del d["setup"]  # only the example needed it
    if not isinstance(step, Explain):
        del d["holds"]  # the author's words come out in names
        # Whatever the hidden setup provides is always shown, so no question relies on something unseen.
        d["given"] = step.given or ({GIVEN_LABEL: step.setup} if step.setup else {})
        d.update(_explained(step))
    if isinstance(step, AnotherWay):
        value = value_of(step.setup, step.reference, step.target, step.lang)[1]
        d["result"] = value.rstrip("\n") if step.lang == "shell" else f"{step.target} = {value!r}"
    return d


def _lab_dict(lab):
    d = {**dataclasses.asdict(lab), **_explained(lab)}
    del d["holds"]
    if lab.lang == "python":
        del d["lang"]
    return d


def _questions(course):
    for u in course.units:
        yield from (s for s in [*(s for l in u.lessons for s in l.steps), *u.quiz] if not isinstance(s, Explain))
        yield from u.labs
    yield from (level for d in course.drills for level in d.levels)
    yield from (r.step() for r in course.rewrites)
    yield from course.incidents


def unexplained(course: Course) -> list[str]:
    """Every name or piece of Python a question leaves the learner to guess, with how to fix it."""
    out = []
    for q in _questions(course):
        with _in_dir_with(getattr(q, "files", {})):
            _, _, untold = question_names(q)
        out += [f"{q.id}: can't tell what {name!r} holds, so say it in holds={{...}}" for name in untold]
        out += [f"{q.id}: uses {p!r}, which has no explanation in pfpp/{'shellwords' if q.lang == 'shell' else 'pieces'}.py" for p in _pieces(q)[1]]
    return out


def export(course: Course) -> str:
    data = {
        "version": course.version,
        # the check runner, the simulated libraries it makes importable, and the practice shell
        "harness": Path(harness.__file__).read_text(encoding="utf-8") + f"\n\nsimulate({SIMULATED!r})\nuse_shell({SHELL!r})\n",
        **({"plan": dataclasses.asdict(course.plan)} if course.plan else {}),
        "units": [
            {
                "id": u.id,
                "title": u.title,
                "host": u.host,
                "lessons": [
                    {"id": l.id, "title": l.title, "minutes": l.minutes, "steps": [_step_dict(s) for s in l.steps]}
                    for l in u.lessons
                ],
                "labs": [_lab_dict(lab) for lab in u.labs],
                "quiz": [_step_dict(s) for s in u.quiz],
            }
            for u in course.units
        ],
        "drills": [{"id": d.id, "title": d.title, "levels": [_step_dict(s) for s in d.levels]} for d in course.drills],
        "drills_unlock_after": course.drills_unlock_after,
        "rewrites": [{**_step_dict(r.step()), "of": r.of, "when_to_use": r.when_to_use} for r in course.rewrites],
        "incidents": [_lab_dict(ticket) for ticket in course.incidents],
        "incidents_unlock_after": course.incidents_unlock_after,
    }
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    from course import COURSE

    validate(COURSE)
    gaps = unexplained(COURSE)
    if gaps:
        print("\n".join(gaps), file=sys.stderr)
        return 1
    text = export(COURSE)
    if "--check" in argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print(f"{OUT} is out of date: run `npm run content`", file=sys.stderr)
            return 1
        print("course.json is up to date")
        return 0
    OUT.write_text(text, encoding="utf-8", newline="\n")
    lessons = sum(len(u.lessons) for u in COURSE.units)
    print(f"wrote {OUT.name}: {len(COURSE.units)} units, {lessons} lessons")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
