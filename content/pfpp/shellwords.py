"""What each command, option and symbol in a shell question means, and what its variables hold.

The shell's counterpart of pieces.py and holds.py. The course won't build if a question uses something that isn't
in here. Text is small HTML. Standard library only: the app runs this in Pyodide too.
"""
from __future__ import annotations

import html
import os
import re
import shutil
import tempfile

from pfpp.shell import Shell, ShellError, _Parser

# command -> (what it does, {option: what it does})
COMMANDS = {
    "cat": ("<code>cat file</code> prints a whole file.", {}),
    "echo": ("<code>echo words</code> prints the words.", {}),
    "ls": ("<code>ls</code> lists the files in the folder.", {}),
    "head": ("<code>head file</code> keeps the first 10 lines.", {"n": "<code>head -n 3</code> keeps the first 3 lines."}),
    "tail": ("<code>tail file</code> keeps the last 10 lines.", {"n": "<code>tail -n 3</code> keeps the last 3 lines. <code>tail -n +2</code> starts at line 2."}),
    "grep": ("<code>grep pattern file</code> prints the lines that contain the pattern.", {
        "v": "<code>grep -v</code> flips it: print the lines that <b>don't</b> match.",
        "E": "<code>grep -E</code> turns on the full pattern symbols, such as <code>|</code> for or.",
        "i": "<code>grep -i</code> treats capitals and small letters as the same.",
        "c": "<code>grep -c</code> prints how many lines match instead of the lines.",
        "q": "<code>grep -q</code> prints nothing. It only sets the exit code: 0 when a line matched, 1 when none did.",
        "n": "<code>grep -n</code> puts the line number in front of each line.",
        "l": "<code>grep -l</code> prints the names of the files that have a match, not the lines.",
        "L": "<code>grep -L</code> prints the names of the files that have <b>no</b> match.",
        "h": "<code>grep -h</code> leaves the file name off each line.",
        "o": "<code>grep -o</code> prints only the part that matched, not the whole line.",
        "w": "<code>grep -w</code> matches whole words only.",
    }),
    "awk": ("<code>awk 'program' file</code> runs a tiny program on every line. It has already split the line into columns.", {
        "F": "<code>awk -F,</code> splits columns at commas instead of spaces.",
    }),
    "sort": ("<code>sort</code> puts lines in order, comparing them as text.", {
        "n": "<code>sort -n</code> compares numbers as numbers, so 9 comes before 10.",
        "r": "<code>sort -r</code> reverses the order, so the biggest comes first.",
        "u": "<code>sort -u</code> sorts and drops repeats.",
        "k": "<code>sort -k2</code> sorts by column 2 instead of the start of the line.",
        "t": "<code>sort -t,</code> splits columns at commas.",
    }),
    "uniq": ("<code>uniq</code> drops a line that is the same as the line just above it.", {
        "c": "<code>uniq -c</code> puts how many times in a row each line came up in front of it.",
        "d": "<code>uniq -d</code> prints only the lines that repeat.",
    }),
    "wc": ("<code>wc</code> counts lines, words and characters.", {"l": "<code>wc -l</code> counts lines only."}),
    "cut": ("<code>cut</code> keeps some columns of each line.", {
        "d": "<code>cut -d,</code> splits at commas.", "f": "<code>cut -f1</code> keeps column 1.",
    }),
    "tr": ("<code>tr a b</code> swaps every a for b.", {"d": "<code>tr -d a</code> deletes every a."}),
    "cp": ("<code>cp old new</code> copies a file.", {}),
    "mv": ("<code>mv old new</code> renames a file. A file already called new is replaced.", {}),
    "rm": ("<code>rm file</code> deletes a file. There is no undo.", {"f": "<code>rm -f</code> doesn't complain when the file is already gone."}),
    "date": ("<code>date +%F</code> prints today's date, like 2027-01-15.", {}),
    "true": ("<code>true</code> does nothing and succeeds.", {}),
    "false": ("<code>false</code> does nothing and fails.", {}),
    "exit": ("<code>exit 1</code> stops the script with exit code 1.", {}),
    "read": ("<code>read name</code> takes the next line and puts it in the variable.", {"r": "<code>read -r</code> leaves backslashes alone."}),
    "find": ("<code>find folder</code> lists everything in a folder and the folders inside it.", {
        "name": "<code>-name '*.log'</code> keeps names that fit. <code>*</code> stands for anything.",
        "type": "<code>-type f</code> keeps files only. <code>-type d</code> keeps folders only.",
        "mtime": "<code>-mtime +30</code> keeps files last changed more than 30 days ago. <code>-mtime -1</code> keeps those changed in the last day.",
        "delete": "<code>-delete</code> deletes each file found.",
        "exec": "<code>-exec command {} \\;</code> runs the command once for each file found. <code>{}</code> is where the file's name goes, and <code>\\;</code> marks the end.",
    }),
    "nc": ("<code>nc -z host port</code> tries to connect to a port. The exit code is 0 when it's open.", {
        "z": "<code>-z</code> only tests the port, without sending anything.",
        "w": "<code>nc -w 2</code> gives up after 2 seconds.",
    }),
    "netstat": ("<code>netstat</code> lists this machine's network connections.", {
        "t": "<code>netstat -t</code> shows TCP.", "u": "<code>netstat -u</code> shows UDP.",
        "l": "<code>netstat -l</code> shows only ports that are waiting for connections.",
        "n": "<code>netstat -n</code> shows port numbers instead of names like https.",
    }),
    "[": ("<code>[ test ]</code> checks something and sets the exit code: 0 for true, 1 for false. The spaces are needed.", {
        "f": "<code>[ -f file ]</code> is true when the file exists.",
        "s": "<code>[ -s file ]</code> is true when the file exists and isn't empty.",
        "z": "<code>[ -z \"$x\" ]</code> is true when x is empty.",
        "gt": "<code>-gt</code> is greater than, for numbers.", "lt": "<code>-lt</code> is less than, for numbers.",
        "eq": "<code>-eq</code> is equal, for numbers.", "ne": "<code>-ne</code> is not equal, for numbers.", "ge": "<code>-ge</code> is greater than or equal, for numbers.",
        "=": "<code>=</code> inside <code>[ ]</code> compares two pieces of text.", "!=": "<code>!=</code> inside <code>[ ]</code> means not the same text.",
    }),
}
VALUED = {"grep": "e", "awk": "F", "sort": "kt", "head": "n", "tail": "n", "cut": "dfc", "nc": "w"}

SYMBOLS = {
    "|": "<code>|</code> (a pipe) sends what the left command prints into the right one.",
    "&&": "<code>&amp;&amp;</code> runs the next command only if the last one worked.",
    "||": "<code>||</code> runs the next command only if the last one failed.",
    ";": "<code>;</code> runs the next command whatever happened to the last one.",
    ">": "<code>&gt; file</code> saves what's printed into a file. Anything already in the file is lost first.",
    ">>": "<code>&gt;&gt; file</code> adds what's printed to the end of a file.",
    "<": "<code>&lt; file</code> feeds a file into the command.",
    "2>": "<code>2&gt; /dev/null</code> throws error messages away.",
    "2>&1": "<code>2&gt;&amp;1</code> sends error messages the same way as normal output.",
    "$name": "<code>$name</code> puts in what the variable holds. Quotes around it, <code>\"$name\"</code>, keep it in one piece.",
    "$?": "<code>$?</code> is the exit code of the last command: 0 means it worked.",
    "$(": "<code>$(command)</code> puts in what the command prints.",
    "$((": "<code>$((a + b))</code> does whole number sums.",
    "=": "<code>name=value</code> sets a variable. No spaces around the <code>=</code>.",
    "for": "<code>for x in a b; do ... done</code> runs the lines between once for each word, with that word in x.",
    "while": "<code>while command; do ... done</code> repeats the lines between for as long as the command works.",
    "if": "<code>if command; then ... fi</code> runs the lines between only if the command works. <code>else</code> runs when it doesn't.",
    "!": "<code>!</code> before a command swaps worked and failed.",
    "*": "<code>*.cfg</code> becomes the names of all the files that end in .cfg.",
    "'": "Quotes keep a pattern in one piece, so the shell passes it on as it is.",
    "#": "A line that starts with <code>#</code> is a note for people. The shell skips it.",
}

IN_GREP = [  # in the pattern, only with -E: |, + and ( )
    (r"^\^|\|\^", False, "^", "In a pattern, <code>^</code> is the start of the line."),
    (r"\$$|\$\|", False, "$", "In a pattern, <code>$</code> at the end is the end of the line."),
    (r"\.\*", False, ".*", "In a pattern, <code>.*</code> is any run of characters."),
    (r"\\\.", False, "\\.", "In a pattern, <code>\\.</code> is a real dot. A dot alone stands for any one character."),
    (r"\[", False, "[", "In a pattern, <code>[0-9]</code> is one character from the list, here any digit."),
    (r"\|", True, "|", "In a pattern with <code>-E</code>, <code>|</code> means or."),
    (r"\+", True, "+", "In a pattern with <code>-E</code>, <code>+</code> means one or more of what's before it."),
    (r"(?<!\\)\(", True, "(", "In a pattern with <code>-E</code>, parentheses keep a group together."),
]
IN_AWK = [
    (r"\bprint\b", "print", "<code>{print $1}</code> prints column 1 of the line."),
    (r"\$[1-9]", "$1", "<code>$1</code> is column 1, <code>$2</code> is column 2, and so on."),
    (r"\$0", "$0", "<code>$0</code> is the whole line."),
    (r"\$NF", "$NF", "<code>$NF</code> is the last column, however many there are."),
    (r"(?<!\$)\bNF\b", "NF", "<code>NF</code> is how many columns the line has."),
    (r"\bNR\b", "NR", "<code>NR</code> is the line number."),
    (r"\bprint [^,}]*,", ",", "A comma in <code>print $1, $2</code> puts a space between the two."),
    (r"==", "==", "<code>==</code> asks whether two things are equal. A test in front of the braces picks which lines they run on."),
    (r"!=", "!=", "<code>!=</code> asks whether two things are different."),
    (r"(?<![-=!<>])[<>]=?", ">", "<code>&gt;</code> and <code>&lt;</code> compare numbers here."),
    (r"/[^/ ]+/", "/", "<code>/word/</code> picks the lines that contain the word."),
    (r"[^!]~", "~", "<code>$1 ~ /word/</code> is true when column 1 contains the word."),
    (r"&&", "&&", "<code>&amp;&amp;</code> inside awk means both tests must be true."),
    (r"\+=", "+=", "<code>total += $2</code> adds column 2 to a running total, which starts at 0."),
    (r"\+\+", "++", "<code>n++</code> adds 1 to n, which starts at 0."),
    (r"\bEND\b", "END", "<code>END {...}</code> runs once, after the last line."),
    (r"\w\[", "[", "<code>count[$1]</code> keeps a separate count for each different value of column 1."),
    (r"\bfor \(", "for", "<code>for (x in count)</code> goes through every value that was counted."),
    (r'print[^}]*"', '"', "Text in double quotes is printed as it is."),
    (r"\bif\b", "if", "<code>if (test)</code> runs what follows only when the test is true."),
]
AWK_WORDS = {"print", "NF", "NR", "END", "for", "in", "if", "else"}


def _parts(tokens):
    for t in tokens:
        for p in t.parts:
            yield p, t


def _walk(tree):
    """Every symbol and command in a script, in the order you'd read them, as ("symbol", s) or ("command", words)."""
    for i, and_or in enumerate(tree):
        for op, (negate, cmds) in and_or:
            if op:
                yield "symbol", op
            if negate:
                yield "symbol", "!"
            for n, (kind, what, redirects, _) in enumerate(cmds):
                if n:
                    yield "symbol", "|"
                if kind == "simple":
                    yield from _simple(what)
                else:
                    yield "symbol", "while" if what[0] == "until" else what[0]
                    if what[0] == "for":
                        yield from _words(what[2])
                        yield from _walk(what[3])
                    else:
                        for part in what[1:]:
                            yield from _walk(part) if isinstance(part, list) else _walk([[("", (False, [("compound", part, [], 0)]))]])
                for r, word in redirects:
                    yield "symbol", {"2>>": "2>", "1>&2": "2>&1", ">&2": "2>&1"}.get(r, r)
                    if word:
                        yield from _words([word])


def _words(words):
    for p, t in _parts(words):
        if p[0] == "var":
            yield "symbol", "$?" if p[1] == "?" else "$name"
        elif p[0] == "sum":
            yield "symbol", "$(("
        elif p[0] == "run":
            yield "symbol", "$("
            yield from _walk(_Parser(p[1]).block())
        elif not p[2] and "*" in p[1]:
            yield "symbol", "*"


def _simple(words):
    words = list(words)
    while words and re.match(r"[A-Za-z_]\w*=", words[0].text):
        yield "symbol", "="
        yield from _words([words.pop(0)])
    if words:
        yield "command", words
        yield from _words(words[1:])
        if any(w.text.startswith("'") for w in words[1:]):
            yield "symbol", "'"


def _literal(word):
    return "".join(p[1] for p in word.parts if p[0] == "text")


def _options(name, words):
    """(options used, the other arguments)."""
    used, rest = [], []
    words = list(words)
    while words:
        text = _literal(words.pop(0))
        if name == "[":
            used += [text.lstrip("-") if text.startswith("-") else text] if text in ("=", "!=") or re.fullmatch(r"-[a-z]+", text) else []
        elif name == "find":
            used += [text[1:]] if re.fullmatch(r"-[a-z]{3,}", text) else []
            if text == "-exec":
                command = []
                while words and _literal(words[0]) not in (";", "+"):
                    command.append(words.pop(0))
                rest += command[:1]
        elif re.fullmatch(r"-\d+", text):
            used.append("n")
        elif re.match(r"-[A-Za-z]", text):
            for i, c in enumerate(text[1:], 2):
                used.append(c)
                if c in VALUED.get(name, ""):
                    if not text[i:] and words:
                        words.pop(0)
                    break
        else:
            rest.append(text)
    return used, rest


def shell_pieces(codes, note=""):
    """(explanations, unknown), like pieces.pieces."""
    out, unknown = {}, []
    note = html.unescape(note)

    def say(key, text, inside=""):
        """Unless the note's code already shows it."""
        shown = re.findall(r"<code>(.*?)</code>", note, re.S)
        if not any(key in c and inside in c for c in shown):
            out.setdefault(text)

    def command(words):
        name = _literal(words[0]).replace("[[", "[")
        if name not in COMMANDS:
            if set(name) != {"_"}:
                unknown.append(name)
            return
        text, options = COMMANDS[name]
        used, rest = _options(name, words[1:])
        if not any(re.match(rf"{re.escape(name)}(?!\w)", c) for c in re.findall(r"<code>(.*?)</code>", note, re.S)):
            out.setdefault(text)
        for o in used:
            if o not in options:
                unknown.append(f"{name} -{o}")
            else:
                say(f"-{o}" if o not in ("=", "!=") else f" {o} ", options[o], name if name not in ("[", "find", "nc") else "")
        if name == "grep" and rest:
            for spot, extended, key, text in IN_GREP:
                if re.search(spot, rest[0]) and (not extended or "E" in used):
                    say(key, text)
        if name == "awk" and rest:
            program = re.sub(r'"[^"]*"', '""', rest[0])
            for spot, key, text in IN_AWK:
                if re.search(spot, program):
                    say(key, text)
            for word in re.findall(r"\b([a-z]+)\(", program):
                unknown.append(f"awk {word}()")
        if name == "find" and rest:
            inner = next((r for r in rest if r in COMMANDS), None)
            if inner:
                say(inner, COMMANDS[inner][0])

    for code in codes:
        if re.search(r"^\s*#", code, re.M):
            say("#", SYMBOLS["#"])
        try:
            tree = _Parser(code).block()
        except ShellError:
            continue
        if re.search(r";(?!\s*(do|then)\b)(?!;)", re.sub(r"'[^']*'|\\;", "", code)) and "for" not in code:
            say(";", SYMBOLS[";"])
        for kind, what in _walk(tree):
            if kind == "command":
                command(what)
            else:
                say({"$name": "$", "$(": "$(", "'": "'"}.get(what, what), SYMBOLS[what])
    return list(out), sorted(set(unknown))


def _values(code, setup):
    """Every (name, value) the commands set, run on a copy of this folder so one run can't affect the next."""
    here = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        copy = shutil.copytree(here, os.path.join(tmp, "run"))
        os.chdir(copy)
        try:
            namespace: dict = {}
            exec(setup, namespace)
            shell = Shell(open_ports=namespace.get("PORTS", ()), listening=namespace.get("LISTENING", ()))
            shell.run(code)
        except ShellError:
            pass
        finally:
            os.chdir(here)
    return shell.log


def shell_names(codes, setup, told, answer=None):
    """(rows, untold) for the variables in the commands. The shell only has text, so a row says what text."""
    names, seen, loops = {}, {}, set()
    for code in codes:
        for m in re.finditer(r"^\s*(?:do |then )?([A-Za-z_]\w*)=|\bfor (\w+) in\b|\bread (?:-r )?([A-Za-z_][\w ]*)", code, re.M):
            for name in filter(None, (m.group(1), m.group(2), *(m.group(3) or "").split())):
                names.setdefault(name)
                if not m.group(1):
                    loops.add(name)
        for name, value in _values(code, setup):
            seen.setdefault(name, value)
    rows, untold = [], []
    for name in names:
        what, value, more = told.get(name, ""), "", ""
        if not what:
            if name not in seen:
                untold.append(name)
                what = "that's part of what you're working out"
            else:
                value = seen[name]
                what = "text" if not re.fullmatch(r"\d+", value) else "a number"
                if answer is not None and value and value in answer.splitlines():
                    value = ""
                if name in loops:
                    more = "That's the first one. Each time round the loop gives the next."
        rows.append({"name": name, "what": what, "value": value, "more": more})
    return rows, untold
