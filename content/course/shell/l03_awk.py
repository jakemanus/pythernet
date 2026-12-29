"""Shell lesson 3: awk for columns."""
from course.shell.files import DEVICES_GIVEN, DEVICES_SETUP, ERRORS_GIVEN, ERRORS_SETUP, PORTS_GIVEN, PORTS_SETUP, START
from pfpp.schema import Code, Explain, Lesson, Predict, SpotBug, TapFill
from pfpp.text import rules

LESSON = Lesson(
    id="sh-l03",
    title="Pull out columns with awk",
    minutes=10,
    steps=[
        Explain(
            id="sh-l03-explain",
            lang="shell",
            body=(
                "<p>grep picks <b>lines</b>. <code>awk</code> picks <b>columns</b>. It reads the file a line at a time and splits each line at the spaces, like <code>line.split()</code> in Python. You say what to do with the pieces:</p>"
                "<ul><li><code>$1</code> is the first column, <code>$2</code> the second. It counts from 1, not from 0.</li>"
                "<li><code>$NF</code> is the last column.</li>"
                "<li><code>$0</code> is the whole line.</li>"
                "<li><code>{print $1, $3}</code> prints two columns with a space between.</li></ul>"
                "<p>The little program goes in <b>single</b> quotes.</p>"
            ),
            setup=PORTS_SETUP,
            example="head -n 3 ports.txt\necho\nhead -n 3 ports.txt | awk '{print $1, $3}'",
        ),
        TapFill(
            id="sh-l03-tapfill",
            lang="shell",
            prompt="Print the rack of each device: rack4, rack4, rack9.",
            note=rules("<code>awk '{print $1}' file</code> prints column 1 of every line. Columns are split at spaces unless you say otherwise.", "<code>-F,</code> tells awk to split at commas."),
            setup=DEVICES_SETUP,
            given=DEVICES_GIVEN,
            code="awk {0} '{print {1}}' devices.csv",
            tokens=["$2", "-F,", "$3", "-c"],
            answer=["-F,", "$3"],
        ),
        Explain(
            id="sh-l03-explain2",
            lang="shell",
            body=(
                "<p>Put a test in front of the braces and awk only runs them on lines that pass:</p>"
                "<ul><li><code>$2 == \"down\"</code>: column 2 is exactly <code>down</code>. Text goes in double quotes.</li>"
                "<li><code>$2 &gt; 100</code>: column 2 is a number over 100.</li></ul>"
                "<p>This is safer than grep when the word could turn up somewhere else in the line. <code>grep down</code> also finds <code>admin-down</code>. The awk test below doesn't.</p>"
                "<p>awk can add up as well. <code>n += $2</code> adds column 2 to n, which starts at 0. <code>END</code> marks a part that runs once, after the last line.</p>"
            ),
            setup=PORTS_SETUP + ERRORS_SETUP,
            example="awk '$2 == \"down\" {print $1}' ports.txt\necho\ncat errors.txt\necho\nawk '{n += $2} END {print n}' errors.txt",
        ),
        Predict(
            id="sh-l03-predict",
            lang="shell",
            prompt="What does this print?",
            note=rules("In awk, <code>$2</code> is column 2 and <code>$NF</code> is the last column.", "The test in front of the braces picks the lines. <code>==</code> means exactly equal."),
            setup=PORTS_SETUP,
            given=PORTS_GIVEN,
            code="awk '$3 == \"400G\" {print $NF}' ports.txt",
            options=["400G\n400G", "spine1\nspine2", "Ethernet0\nEthernet4"],
            answer=1,
        ),
        SpotBug(
            id="sh-l03-bug",
            lang="shell",
            prompt="This should print just the port names, but it prints whole lines. Tap the broken line.",
            note=rules("In <b>single</b> quotes the shell passes text on untouched. In <b>double</b> quotes it first swaps <code>$1</code> for a variable of its own, which is empty here.", "<code>awk '{print}'</code> with nothing after print prints the whole line."),
            setup=PORTS_SETUP,
            given=PORTS_GIVEN,
            code='echo "Port names:"\nawk "{print $1}" ports.txt',
            bug_line=1,
            fixed_line="awk '{print $1}' ports.txt",
            explanation="The double quotes let the shell replace $1 with nothing before awk starts, so awk only sees {print }.",
        ),
        Code(
            id="sh-l03-code",
            lang="shell",
            prompt="<p>Print the neighbor (the last column) of every port whose state (column 2) is exactly <code>down</code>. That's <code>leaf1</code> and <code>leaf3</code> here. <code>admin-down</code> ports must not show up.</p>",
            note=rules("In awk, a test before the braces picks lines: <code>awk '$1 == \"x\" {print $2}' file</code>.", "Columns count from 1."),
            setup=PORTS_SETUP,
            given=PORTS_GIVEN,
            starter=START,
            solution="awk '$2 == \"down\" {print $4}' ports.txt\n",
            alternatives=["grep ' down ' ports.txt | awk '{print $NF}'\n"],
            checks='''check("what it prints", out.split(), ["leaf1", "leaf3"])
with open("ports.txt", "a") as f:
    f.write("Ethernet24 down 100G leaf4\\nEthernet28 up 400G down1\\n")
check("after two more ports, one of them down", again().split(), ["leaf1", "leaf3", "leaf4"])
''',
            hints=["The state is column 2. Write the test first, then the braces.", "The shape is awk 'TEST {print COLUMN}' ports.txt. The word down needs double quotes inside the single ones."],
        ),
        Code(
            id="sh-l03-code2",
            lang="shell",
            prompt="<p>Print the total number of errors in <code>errors.txt</code>, as one number.</p>",
            note=rules("<code>n += $1</code> adds column 1 to a running total. <code>END {print n}</code> prints it once, after the last line."),
            setup=ERRORS_SETUP,
            given=ERRORS_GIVEN,
            starter=START,
            solution="awk '{n += $2} END {print n}' errors.txt\n",
            checks='''check("what it prints", out, "160")
with open("errors.txt", "a") as f:
    f.write("Ethernet16 40\\n")
check("after a port with 40 errors is added", again(), "200")
''',
            hints=["The errors are in column 2. There are two sets of braces: one for every line, and one after END.", "Fill this in: awk '{n += COLUMN} END {print n}' errors.txt"],
        ),
    ],
)
