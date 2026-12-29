"""Shell lesson 5: exit codes, && and ||, loops over devices, and testing a port."""
from course.shell.files import CONFIGS, CONFIGS_SETUP, PORTS_GIVEN, PORTS_SETUP
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, SpotBug, Variant
from pfpp.text import rules

OPEN_SETUP = 'PORTS = [("leaf1", 22), ("leaf3", 22)]\n'
OPEN_GIVEN = {"What answers on port 22": "leaf1 yes\nleaf2 no\nleaf3 yes"}

LESSON = Lesson(
    id="sh-l05",
    title="Did it work?",
    minutes=11,
    steps=[
        Explain(
            id="sh-l05-explain",
            lang="shell",
            body=(
                "<p>Every command leaves behind a number, its <b>exit code</b>. <b>0 means it worked.</b> Anything else means it didn't. The shell keeps the last one in <code>$?</code>.</p>"
                "<p>grep says 0 when it found a match and 1 when it didn't. Add <code>-q</code> (quiet) and it prints nothing, so it's a pure yes or no question.</p>"
                "<p>Two symbols act on that answer:</p>"
                "<ul><li><code>a &amp;&amp; b</code> runs b only if a worked.</li>"
                "<li><code>a || b</code> runs b only if a failed.</li></ul>"
            ),
            setup=CONFIGS_SETUP,
            example="cat leaf2.cfg\ngrep -q ntp leaf2.cfg\necho $?\ngrep -q ntp leaf1.cfg && echo 'leaf1 has ntp'\ngrep -q ntp leaf2.cfg || echo 'leaf2 has none'",
        ),
        Predict(
            id="sh-l05-predict",
            lang="shell",
            prompt="What does this print?",
            note=rules("<code>grep -q</code> prints nothing. Its exit code is 0 when it found a match and 1 when it didn't.", "<code>&amp;&amp;</code> goes on only after exit code 0, and <code>||</code> only after any other."),
            setup=CONFIGS_SETUP,
            given={"leaf2.cfg": CONFIGS["leaf2.cfg"]},
            code="grep -q hostname leaf2.cfg && echo named\ngrep -q ntp leaf2.cfg || echo 'no ntp'",
            options=["named\nno ntp", "named", "hostname leaf2\nnamed\nno ntp"],
            answer=0,
        ),
        Explain(
            id="sh-l05-explain2",
            lang="shell",
            body=(
                "<p>To ask the same question of many devices, use a loop. <code>for h in leaf1 leaf2; do ... done</code> runs the lines between once for each name, with that name in the variable <code>h</code>. You read a variable with a dollar sign: <code>$h</code>.</p>"
                "<p><code>if command; then ... else ... fi</code> looks at the exit code too. The word <code>fi</code> ends it.</p>"
                "<p>To see if a device answers on a port, use <code>nc -z host port</code>. It connects, sends nothing, and leaves exit code 0 if the port is open. ping can't tell you that: a switch can answer ping while SSH is broken.</p>"
                "<p>The devices here are pretend, and only leaf1 and leaf3 answer on port 22.</p>"
            ),
            setup=OPEN_SETUP,
            example='for h in leaf1 leaf2 leaf3; do\n  nc -z $h 22 && echo "$h ssh is open"\ndone',
        ),
        Reorder(
            id="sh-l05-reorder",
            lang="shell",
            prompt="Put the lines in order so every device gets a line. It should print: leaf1 answers, leaf2 is down, leaf3 answers.",
            note=rules("<code>for h in ...; do</code> starts the loop and <code>done</code> ends it.", "<code>if command; then</code> runs the next line when the command worked. The line after <code>else</code> runs when it didn't. <code>fi</code> ends the if.", "<code>nc -z $h 22</code> works when port 22 (SSH) is open."),
            setup=OPEN_SETUP,
            given=OPEN_GIVEN,
            lines=["for h in leaf1 leaf2 leaf3; do", "  if nc -z $h 22; then", '    echo "$h answers"', "  else", '    echo "$h is down"', "  fi", "done"],
        ),
        SpotBug(
            id="sh-l05-bug",
            lang="shell",
            prompt="This should print a warning, because 3 lines contain down and that is more than 2. Instead it stops with: missing `]'. Tap the broken line.",
            note=rules("<code>$(command)</code> puts in what the command prints, so <code>n</code> holds the count.", "<code>[ $n -gt 2 ]</code> tests whether n is greater than 2. Each bracket is a word of its own, so it needs a space on both sides."),
            setup=PORTS_SETUP,
            given=PORTS_GIVEN,
            code='n=$(grep -c down ports.txt)\nif [ $n -gt 2]; then\n  echo "$n ports are down"\nfi',
            bug_line=1,
            fixed_line="if [ $n -gt 2 ]; then",
            explanation="Without the space the shell sees the word 2] and never finds the closing bracket.",
        ),
        AnotherWay(
            id="sh-l05-another",
            lang="shell",
            prompt="The first command prints the name of every config file with no ntp server line. Which others print the same?",
            note=rules("<code>grep -L pattern files</code> prints the names of files with <b>no</b> match. <code>grep -l</code> prints the names of files <b>with</b> one.", "<code>*.cfg</code> stands for every file whose name ends in .cfg.", "<code>grep -v</code> matches lines that <b>don't</b> contain the pattern."),
            setup=CONFIGS_SETUP,
            given=CONFIGS,
            target="output",
            reference="grep -L 'ntp server' *.cfg",
            variants=[
                Variant("for f in *.cfg; do\n  grep -q 'ntp server' $f || echo $f\ndone", True, "The loop asks each file and prints its name when grep finds nothing."),
                Variant("grep -lv 'ntp server' *.cfg", False, "This lists files with at least one line that isn't ntp server. Every file has a hostname line, so all three are printed."),
            ],
            when_to_use="grep -L is the short answer when you only want the names. Use the loop when you want to do more for each file, such as printing your own message.",
        ),
        Code(
            id="sh-l05-code",
            lang="shell",
            prompt="<p>Go through every <code>.cfg</code> file. For each one <b>without</b> an <code>ntp server</code> line, print its name and then <code>needs ntp</code>. Here that's one line: <code>leaf2.cfg needs ntp</code>. A new file dropped in the folder must be checked too, so use <code>*.cfg</code> rather than typing the names.</p>",
            note=rules("<code>for f in *.cfg; do ... done</code> runs the lines between for every .cfg file, with its name in <code>$f</code>.", "<code>grep -q pattern file || command</code> runs the command when the pattern isn't in the file."),
            setup=CONFIGS_SETUP,
            given=CONFIGS,
            starter='for f in *.cfg; do\n  echo "$f"\ndone\n',
            solution="for f in *.cfg; do\n  grep -q 'ntp server' $f || echo \"$f needs ntp\"\ndone\n",
            alternatives=["for f in $(grep -L 'ntp server' *.cfg); do\n  echo \"$f needs ntp\"\ndone\n"],
            checks='''check("what it prints", out, "leaf2.cfg needs ntp")
pathlib.Path("spine9.cfg").write_text("hostname spine9\\nntp enabled\\n")
check("after spine9.cfg is added, with no ntp server line", again(), "leaf2.cfg needs ntp\\nspine9.cfg needs ntp")
''',
            hints=["The loop is already there. Replace the echo line with a question about $f, followed by what to do if the answer is no.", "grep -q 'ntp server' $f asks the question. Which symbol runs the next command only when it fails?"],
        ),
    ],
)
