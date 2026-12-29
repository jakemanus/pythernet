"""Shell lesson 1: what a shell command is, and grep to pick lines out of a file."""
from course.shell.files import PORTS_GIVEN, PORTS_SETUP, START
from pfpp.schema import Code, Explain, Lesson, Predict, SpotBug, TapFill
from pfpp.text import rules

LESSON = Lesson(
    id="sh-l01",
    title="Find lines with grep",
    minutes=8,
    steps=[
        Explain(
            id="sh-l01-explain",
            lang="shell",
            body=(
                "<p>SONiC and Cumulus switches are Linux machines. Log in and you get a <b>shell</b>: you type a command, it prints an answer. "
                "For a quick question about a file, one shell command often does the job of a whole script.</p>"
                "<p>A command is a name followed by what it should work on, with spaces between. Extra words that start with a dash are <b>options</b> that change what it does.</p>"
                "<ul><li><code>cat ports.txt</code> prints the whole file.</li>"
                "<li><code>grep down ports.txt</code> prints only the lines that contain <code>down</code>.</li></ul>"
                "<p>Look at the last three lines below. grep finds the word <b>anywhere</b> in the line, so <code>admin-down</code> counts too.</p>"
                "<p>This unit runs in a practice shell on your phone. It behaves like Linux for every command taught here, and nothing you type can break anything.</p>"
            ),
            setup=PORTS_SETUP,
            example="cat ports.txt\necho\ngrep down ports.txt",
        ),
        Predict(
            id="sh-l01-predict",
            lang="shell",
            prompt="What does this print?",
            note=rules("<code>grep -c word file</code> prints how many lines contain the word, instead of the lines.", "The word can be anywhere in the line, even inside a longer word."),
            setup=PORTS_SETUP,
            given=PORTS_GIVEN,
            code="grep -c down ports.txt",
            options=["2", "3", "1"],
            answer=1,
        ),
        Explain(
            id="sh-l01-explain2",
            lang="shell",
            body=(
                "<p>The grep options worth knowing by heart:</p>"
                "<ul><li><code>-v</code> flips it: the lines that <b>don't</b> match.</li>"
                "<li><code>-c</code> counts the lines.</li>"
                "<li><code>-i</code> ignores capitals.</li>"
                "<li><code>-w</code> matches whole words only.</li>"
                "<li><code>-E</code> lets <code>|</code> mean <b>or</b>, and lets <code>+</code> and <code>( )</code> work as pattern symbols too.</li></ul>"
                "<p>You can join them: <code>-vE</code> is <code>-v</code> and <code>-E</code> together.</p>"
                "<p>Put the pattern in single quotes when it has spaces or symbols. Without quotes, the shell would treat <code>|</code> as its own symbol before grep saw it.</p>"
            ),
            setup=PORTS_SETUP,
            example="echo 'Not 100G:'\ngrep -v 100G ports.txt\necho 'spine2 or none:'\ngrep -E 'spine2|none' ports.txt",
        ),
        TapFill(
            id="sh-l01-tapfill",
            lang="shell",
            prompt="Print the lines for leaf1 and leaf3, and no others.",
            note=rules("With <code>grep -E</code>, <code>|</code> in the pattern means or. Without it, grep looks for a real <code>|</code> character.", "<code>grep -v</code> prints the lines that don't match."),
            setup=PORTS_SETUP,
            given=PORTS_GIVEN,
            code="grep {0} '{1}' ports.txt",
            tokens=["-v", "-E", "leaf1|leaf3", "leaf1 leaf3"],
            answer=["-E", "leaf1|leaf3"],
        ),
        SpotBug(
            id="sh-l01-bug",
            lang="shell",
            prompt="This should print only the line that is neither 100G nor linked to spine2, but it prints every line of the file. Tap the broken line.",
            note=rules("<code>grep -v pattern file</code> prints the lines that don't match.", "<code>|</code> means or only when grep has the option <code>-E</code>. Otherwise it's an ordinary character."),
            setup=PORTS_SETUP,
            given=PORTS_GIVEN,
            code="echo 'What is left:'\ngrep -v '100G|spine2' ports.txt\necho done",
            bug_line=1,
            fixed_line="grep -vE '100G|spine2' ports.txt",
            explanation="Without -E, grep looks for the exact text 100G|spine2, bar included. No line has that, so -v keeps them all.",
        ),
        Code(
            id="sh-l01-code",
            lang="shell",
            prompt="<p>Print how many ports are <b>not</b> connected to a spine, using one grep command. The answer is one number, and it must still be right if the file changes.</p>",
            note=rules("<code>grep -v</code> picks lines that don't match and <code>grep -c</code> counts lines. Join two options like this: <code>-xy</code>."),
            setup=PORTS_SETUP,
            given=PORTS_GIVEN,
            starter=START,
            solution="grep -vc spine ports.txt\n",
            alternatives=["grep -v spine ports.txt | wc -l\n"],
            checks='''check("what it prints", out, "4")
with open("ports.txt", "a") as f:
    f.write("Ethernet24 up 100G leaf4\\nEthernet28 up 400G spine3\\n")
check("after a leaf and a spine are added", again(), "5")
''',
            hints=["Spine ports have the word spine in the line. Which option gives you the lines without it?", "Start with grep -v spine ports.txt and look at what it prints. Then add the option that counts."],
        ),
    ],
)
