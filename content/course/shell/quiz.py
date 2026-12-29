"""Shell test-out quiz."""
from course.shell.files import CONFIGS, CONFIGS_SETUP, LOG_GIVEN, LOG_SETUP, LOGS_GIVEN, LOGS_SETUP, PORTS_GIVEN, PORTS_SETUP, START
from pfpp.schema import AnotherWay, Code, Predict, SpotBug, TapFill, Variant
from pfpp.text import rules

QUIZ = [
    TapFill(
        id="sh-quiz-1",
        lang="shell",
        prompt="Print how many lines mention neither spine1 nor spine2. It should print 4.",
        note=rules("grep's options: <code>-v</code> picks lines that don't match, <code>-c</code> counts, <code>-i</code> ignores capitals, and <code>-E</code> makes <code>|</code> mean or."),
        setup=PORTS_SETUP,
        given=PORTS_GIVEN,
        code="grep {0} 'spine1|spine2' ports.txt",
        tokens=["-vc", "-cE", "-vcE", "-vi"],
        answer=["-vcE"],
    ),
    Predict(
        id="sh-quiz-2",
        lang="shell",
        prompt="What does this print?",
        note=rules("In awk, <code>$1</code> is column 1, and a test before the braces picks the lines. <code>==</code> means exactly equal."),
        setup=PORTS_SETUP,
        given=PORTS_GIVEN,
        code="awk '$2 == \"down\" {print $1}' ports.txt | wc -l",
        options=["3", "2", "6"],
        answer=1,
    ),
    SpotBug(
        id="sh-quiz-3",
        lang="shell",
        prompt="This should print one line for each switch with its count. Instead leaf1 shows up 3 times. Tap the broken line.",
        note=rules("A line that ends in <code>|</code> carries on with the next line.", "<code>uniq -c</code> only counts equal lines that are next to each other.", "<code>sort -rn</code> puts the biggest number first."),
        setup=LOG_SETUP,
        given=LOG_GIVEN,
        code="awk '{print $2}' switch.log |\nuniq -c |\nsort -rn",
        bug_line=1,
        fixed_line="sort | uniq -c |",
        explanation="The lines for leaf1 aren't all next to each other, so uniq counts each run on its own. Sort first.",
    ),
    AnotherWay(
        id="sh-quiz-4",
        lang="shell",
        prompt="Which of these print the same as the first command?",
        note=rules("<code>grep -q</code> prints nothing. Its exit code is 0 when it finds a match.", "<code>&amp;&amp;</code> runs the next command if the last one worked, <code>||</code> if it failed.", "<code>!</code> before a command swaps worked and failed."),
        setup=CONFIGS_SETUP,
        given={"leaf2.cfg": CONFIGS["leaf2.cfg"]},
        target="output",
        reference="grep -q ntp leaf2.cfg || echo 'no ntp'",
        variants=[
            Variant("if ! grep -q ntp leaf2.cfg; then\n  echo 'no ntp'\nfi", True, "The ! turns a failed grep into a yes, so the echo runs."),
            Variant("grep -q ntp leaf2.cfg && echo 'no ntp'", False, "&& needs grep to work. It finds nothing here, so nothing is printed."),
        ],
        when_to_use="|| is handy for one quick command. Use if when there's more than one thing to do.",
    ),
    Predict(
        id="sh-quiz-5",
        lang="shell",
        prompt="What does this print?",
        note=rules("<code>find logs -name '*.log'</code> lists files in logs whose names end in .log.", "<code>-mtime -7</code> means changed less than 7 days ago."),
        setup=LOGS_SETUP,
        given=LOGS_GIVEN,
        code="find logs -name '*.log' -mtime -7",
        options=["logs/link.log", "logs/bgp.log\nlogs/ntp.log", "logs/readme.txt"],
        answer=0,
    ),
    Code(
        id="sh-quiz-6",
        lang="shell",
        prompt="<p>Print the names of the 2 switches with the most lines in the log, with their counts, biggest first. The name is column 2. Here that's <code>5 leaf1</code> then <code>2 leaf2</code>. Extra spaces don't matter.</p>",
        note=rules("<code>uniq -c</code> counts equal lines that are next to each other, <code>sort -rn</code> puts the biggest number first and <code>head -n 2</code> keeps two lines."),
        setup=LOG_SETUP,
        given=LOG_GIVEN,
        starter=START,
        solution="awk '{print $2}' switch.log | sort | uniq -c | sort -rn | head -n 2\n",
        checks='''def lines(text):
    return [" ".join(l.split()) for l in text.splitlines()]
check("what it prints", lines(out), ["5 leaf1", "2 leaf2"])
with open("switch.log", "a") as f:
    f.write("08:10 leaf4 bgp 10.0.0.7 Down\\n" * 9)
check("after leaf4 logs 9 lines", lines(again()), ["9 leaf4", "5 leaf1"])
''',
        hints=["Keep column 2 with awk, then sort so equal names sit together.", "The rest of the chain is uniq -c, sort -rn and head -n 2, joined with pipes."],
    ),
]
