"""Shell lesson 4: sort and uniq, to count and rank."""
from course.shell.files import ERRORS_GIVEN, ERRORS_SETUP, LOG_GIVEN, LOG_SETUP, START
from pfpp.schema import Code, Explain, Lesson, Predict, Reorder, TapFill
from pfpp.text import rules

LESSON = Lesson(
    id="sh-l04",
    title="Count and rank",
    minutes=9,
    steps=[
        Explain(
            id="sh-l04-explain",
            lang="shell",
            body=(
                "<p>\"Which switch logs the most?\" The shell answers that kind of question with one chain:</p>"
                "<ul><li><code>awk '{print $2}'</code> keeps just the column you want to count.</li>"
                "<li><code>sort</code> brings the same values next to each other.</li>"
                "<li><code>uniq -c</code> turns each run of equal lines into one, with a count in front.</li>"
                "<li><code>sort -rn</code> puts the biggest number first.</li></ul>"
                "<p>The first <code>sort</code> matters, because <code>uniq</code> only compares a line with the one just above it.</p>"
                "<p>It's the shell's version of <code>Counter</code> in Python.</p>"
            ),
            setup=LOG_SETUP,
            example="cat switch.log\necho\nawk '{print $2}' switch.log | sort | uniq -c | sort -rn",
        ),
        Predict(
            id="sh-l04-predict",
            lang="shell",
            prompt="There are 3 different switches in the log, but the sort is missing. What does this print?",
            note=rules("<code>uniq</code> drops a line only when it's the same as the line just above it.", "<code>awk '{print $2}'</code> prints column 2, the switch name, and <code>wc -l</code> counts lines."),
            setup=LOG_SETUP,
            given=LOG_GIVEN,
            code="awk '{print $2}' switch.log | uniq | wc -l",
            options=["3", "8", "6"],
            answer=2,
        ),
        Reorder(
            id="sh-l04-reorder",
            lang="shell",
            prompt="Put the lines in order so they print the kind of event (column 3) that comes up most, with its count: 6 bgp.",
            note=rules("A line that ends in <code>|</code> carries on with the next line.", "<code>uniq -c</code> counts lines that are next to each other, so they must be sorted first.", "<code>sort -rn</code> sorts by the number at the start, biggest first. <code>head -n 1</code> keeps the first line."),
            setup=LOG_SETUP,
            given=LOG_GIVEN,
            lines=["awk '{print $3}' switch.log |", "sort |", "uniq -c |", "sort -rn |", "head -n 1"],
        ),
        TapFill(
            id="sh-l04-tapfill",
            lang="shell",
            prompt="Print the port with the most errors: Ethernet4 120.",
            note=rules("<code>sort -k2</code> sorts by column 2. On its own, sort compares text, so 9 comes after 120.", "<code>-n</code> compares numbers as numbers. <code>-r</code> puts the biggest first. You can write both as <code>-rn</code>.", "<code>head -n 1</code> keeps only the first line."),
            setup=ERRORS_SETUP,
            given=ERRORS_GIVEN,
            code="sort {0} -k2 errors.txt | head -n 1",
            tokens=["-r", "-rn", "-n"],
            answer=["-rn"],
        ),
        Code(
            id="sh-l04-code",
            lang="shell",
            prompt="<p>Print the <b>2</b> BGP neighbors that went Down most often, with their counts, worst first. Count only lines with both <code>bgp</code> and <code>Down</code>. The neighbor's address is column 4.</p><p>It should print <code>3 10.0.0.1</code> and then <code>1 10.0.0.3</code>. Extra spaces don't matter.</p>",
            note=rules("The chain for counting is: pick the column, <code>sort</code>, <code>uniq -c</code>, <code>sort -rn</code>.", "<code>grep one file | grep two</code> keeps lines with both words."),
            setup=LOG_SETUP,
            given=LOG_GIVEN,
            starter=START,
            solution="grep bgp switch.log | grep Down | awk '{print $4}' | sort | uniq -c | sort -rn | head -n 2\n",
            alternatives=["awk '$3 == \"bgp\" && $5 == \"Down\" {print $4}' switch.log | sort | uniq -c | sort -rn | head -2\n"],
            checks='''def lines(text):
    return [" ".join(l.split()) for l in text.splitlines()]
check("what it prints", lines(out), ["3 10.0.0.1", "1 10.0.0.3"])
with open("switch.log", "a") as f:
    f.write("08:10 leaf4 bgp 10.0.0.7 Down\\n" * 5 + "08:11 leaf4 link Ethernet0 Down\\n" * 9)
check("after 10.0.0.7 goes down 5 times", lines(again()), ["5 10.0.0.7", "3 10.0.0.1"])
''',
            hints=[
                "Filter first: two greps, or one awk test. Run that much and check that you see 4 lines.",
                "Then keep the address: awk '{print $4}'. Then sort and uniq -c to count.",
                "Finish with sort -rn for biggest first, and head -n 2 for the top two.",
            ],
        ),
    ],
)
