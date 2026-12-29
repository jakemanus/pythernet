"""Shell lesson 2: joining commands with pipes."""
from course.shell.files import LOG_GIVEN, LOG_SETUP, PORTS_GIVEN, PORTS_SETUP, START
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, Variant
from pfpp.text import rules

LESSON = Lesson(
    id="sh-l02",
    title="Join commands with pipes",
    minutes=8,
    steps=[
        Explain(
            id="sh-l02-explain",
            lang="shell",
            body=(
                "<p>Each shell command does one small job. The <b>pipe</b>, <code>|</code>, joins them: what the left command prints becomes what the right one reads.</p>"
                "<ul><li><code>wc -l</code> counts lines.</li>"
                "<li><code>head -n 2</code> keeps the first 2 lines.</li>"
                "<li><code>tail -n 2</code> keeps the last 2 lines.</li></ul>"
                "<p>Build a long command one pipe at a time. Run the first part, look at what comes out, then add the next.</p>"
                "<p>Only the first command needs the file name. The ones after a pipe read what they're sent.</p>"
            ),
            setup=PORTS_SETUP,
            example="grep 100G ports.txt\necho\ngrep 100G ports.txt | wc -l",
        ),
        Predict(
            id="sh-l02-predict",
            lang="shell",
            prompt="What does this print?",
            note=rules("<code>head -n 3</code> keeps the first 3 lines and <code>tail -n 1</code> keeps the last 1.", "<code>|</code> sends what the left command prints into the right one."),
            setup=PORTS_SETUP,
            given=PORTS_GIVEN,
            code="head -n 3 ports.txt | tail -n 1",
            options=["Ethernet20 down 100G leaf3", "Ethernet0 up 400G spine1", "Ethernet8 down 100G leaf1"],
            answer=2,
        ),
        Reorder(
            id="sh-l02-reorder",
            lang="shell",
            prompt="Put the lines in order so they print how many 100G ports are up. It should print 1.",
            note=rules("A line that ends in <code>|</code> carries on with the next line, so this is one long command.", "<code>cat</code> prints the file, and <code>wc -l</code> counts the lines it's sent.", "<code>grep -v down</code> drops every line that contains down."),
            setup=PORTS_SETUP,
            given=PORTS_GIVEN,
            lines=["cat ports.txt |", "grep 100G |", "grep -v down |", "wc -l"],
        ),
        AnotherWay(
            id="sh-l02-another",
            lang="shell",
            prompt="Which of these print the same as the first command?",
            note=rules("<code>grep -c word</code> counts the lines that contain the word.", "<code>wc -l</code> counts all the lines it's given. With a file name it prints the name after the number."),
            setup=PORTS_SETUP,
            given=PORTS_GIVEN,
            target="output",
            reference="grep -c leaf ports.txt",
            variants=[
                Variant("grep leaf ports.txt | wc -l", True, "grep passes on the 3 matching lines and wc counts them."),
                Variant("cat ports.txt | grep -c leaf", True, "grep reads the lines from the pipe instead of opening the file itself."),
                Variant("wc -l ports.txt | grep leaf", False, "This counts first, giving one line, 6 ports.txt. That line has no leaf in it, so nothing is printed."),
            ],
            when_to_use="Use grep -c for a plain count. Use wc -l when the lines went through other commands first.",
        ),
        Code(
            id="sh-l02-code",
            lang="shell",
            prompt="<p>How many times did a <b>bgp</b> session on <b>leaf1</b> go <b>Down</b>? Print the number. It must still be right when new lines are added to the log.</p>",
            note=rules("You can use as many pipes as you like. <code>grep word file | grep other</code> keeps lines that contain both words."),
            setup=LOG_SETUP,
            given=LOG_GIVEN,
            starter=START,
            solution="grep leaf1 switch.log | grep bgp | grep -c Down\n",
            alternatives=["grep 'leaf1 bgp .* Down' switch.log | wc -l\n"],
            checks='''check("what it prints", out.strip(), "3")
with open("switch.log", "a") as f:
    f.write("08:11 leaf1 bgp 10.0.0.1 Up\\n08:12 leaf1 bgp 10.0.0.5 Down\\n08:13 leaf4 bgp 10.0.0.7 Down\\n")
check("after three new lines, one of them a match", again().strip(), "4")
''',
            hints=["Begin with grep leaf1 switch.log and look at what's left. Which words do you still need to filter on?", "Add a pipe and a grep for each extra word. The last step counts: grep -c, or wc -l."],
        ),
    ],
)
