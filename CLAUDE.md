# Pythernet

A phone-first, gamified app that teaches Python through network engineering. Read `docs/SPEC.md` (also issue #1) and `GLOSSARY.md` before working, and the ADRs in `docs/adr/`.

## Stack

- App: TypeScript, React, Vite, installable PWA (`vite-plugin-pwa`). Learner code runs as real Python via Pyodide in a Web Worker.
- Content: authored in Python, validated and exported to JSON by the content pipeline (arrives with #4).
- Backend: Supabase (auth + Postgres with row-level security), arrives with #14.
- Hosting: GitHub Pages, deployed by `.github/workflows/deploy.yml` on merge to `main`.

## Commands

- `npm run dev`: local dev server
- `npm test`: unit tests (Vitest)
- `npm run test:e2e`: end-to-end tests (Playwright, Pixel 7 viewport). Set `PW_CHROMIUM_PATH` to use a preinstalled Chromium.
- `npm run test:e2e:supabase`: lesson, email sign-in and reload against a local Supabase (`npx supabase start`, then export `npx supabase status -o env`)
- `npm run lint`, `npm run typecheck`

## How we work

- One GitHub issue = one pull request. Branch `feat/<issue>-<slug>`. Claude squash-merges its own PRs once CI is green (Jake asked for this on 2026-12-20); never merge on red.
- Test-first for behaviour (Matt Pocock `tdd` skill): test through public interfaces, never internals.
- The progress engine stays pure (no UI, no I/O) and is the main test seam.
- Keep XP, goal and rank numbers in one config.
- Never lose learner progress: lesson IDs are permanent.

## Agent skills

### Issue tracker

GitHub Issues on jakemanus/pythernet. See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context: `GLOSSARY.md` at the root and `docs/adr/`. See `docs/agents/domain.md`.

## Content

- Lessons live in `content/course/` as Python. `npm run content` validates and regenerates `public/course.json` (commit it). CI fails if it's stale.
- `npm run test:content` runs the content tests: every reference answer must pass its own checks, every lesson ends with a code step, ids are unique.
- `content/pfpp/harness.py` is the check runner; it is shipped inside `course.json` and runs in Pyodide too, so it may only use the standard library.
- Daily incident tickets live in `content/course/incidents.py`, one a day in turn. They open after Access, so each must be solvable with Access skills plus what its own prompt explains. Add new ones at the end of the list.
- Every question stands alone, because review and quizzes show it without its lesson. Assume no knowledge: say the exact result wanted (and what goes wrong, for spot-the-bug), and put every Python rule needed to answer in `note`, without giving the answer away. `setup` is always shown to the learner; use `given` when the raw setup isn't readable (files, sample text).
- Every question also says what each of its variables holds and what each piece of its code does. Both are worked out at build time by running the code (`content/pfpp/holds.py`, `content/pfpp/pieces.py`) and the build fails if anything is left unexplained. If a run can't tell or would mislead, say it in the step's `holds={"name": "a list of ..."}`; explain a new function or symbol once in `pieces.py`. Values that would hand over a predict answer are held back.
- A lesson step that needs a real file writes it in `setup` and shows it with `given` (`on_disk` in `content/course/csvfiles/files.py`). Every run starts in a new empty folder, in the app and in the build, so learner code can append to the file, empty it or replace it.
- `Choose` is the step for a question about code that running it can't answer, such as what a script is for. Its code still runs, but nothing checks the answer, so read it twice. Runs start with `__name__ == "__main__"` and `sys.argv == ["script.py"]`; `typed("python x.py leaf1")` in `content/course/args/typed.py` sets what was typed.
- Shell steps and labs say `lang="shell"`: their code is Linux commands, run by the practice shell in `content/pfpp/shell.py` (standard library only, ships inside `course.json`). Setup and checks stay Python; checks get `out`, `status` and `again()`, which runs the learner's commands once more after a check has changed the files. Tests compare the practice shell with real bash for every command in the course. Explain a new command, option or symbol once in `content/pfpp/shellwords.py`. `PORTS` and `LISTENING` in `setup` say what `nc -z` and `netstat` find.
- `COURSE.plan` is the study plan on the home screen: unit ids in the order to do them. Following it (`plan_set` event) opens those units and makes the big button lead through them, labs included.
- Rewrite cards (`content/course/rewrites.py`) start from a lesson step's solution and ask for another style; review shows them in `REVIEW.rewriteBoxes`. Styles are checked by parsing the code (`STYLES` in the harness). If you change a lesson solution, its rewrite may need its text swaps updated: the build says which.
- Libraries that need a network (Netmiko, requests) are simulated: `content/sim/<name>.py` is importable in every lesson, ships inside `course.json`, and starts fresh on every run. Copy the real library's names, arguments and exceptions, use only the standard library, and tell the learner the devices are simulated.
- My lessons (`src/author/`) is the in-app editor. Its rules are `content/pfpp/authoring.py`, which runs in Pyodide with the rest of `content/pfpp`, so those files may only use the standard library. A lesson's Python file from the app goes in `content/course/<unit>/` as is; keep its ids.
