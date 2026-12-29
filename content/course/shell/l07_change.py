"""Shell lesson 7: saving output, and taking a line out of a file."""
from course.shell.files import HOSTS_GIVEN, HOSTS_SETUP, START
from pfpp.schema import Code, Explain, Lesson, Predict, Reorder, SpotBug
from pfpp.text import rules

LESSON = Lesson(
    id="sh-l07",
    title="Save output and change a file",
    minutes=9,
    steps=[
        Explain(
            id="sh-l07-explain",
            lang="shell",
            body=(
                "<p>Commands print to the screen. Send the output to a file instead with an arrow:</p>"
                "<ul><li><code>&gt; file</code> starts the file afresh. Whatever was in it is gone.</li>"
                "<li><code>&gt;&gt; file</code> adds to the end.</li></ul>"
                "<p>They match <code>open(name, \"w\")</code> and <code>open(name, \"a\")</code> in Python.</p>"
                "<p>Error messages take a separate route, so they still show on screen. <code>2&gt; /dev/null</code> throws them away: <code>/dev/null</code> is a file that swallows anything.</p>"
            ),
            example="echo 'leaf1 ok' > report.txt\necho 'leaf2 ok' >> report.txt\ncat report.txt\necho\necho 'starting again' > report.txt\ncat report.txt",
        ),
        Predict(
            id="sh-l07-predict",
            lang="shell",
            prompt="What does this print?",
            note=rules("<code>&gt;</code> empties the file first, then writes. <code>&gt;&gt;</code> adds to the end.", "<code>cat</code> prints the file."),
            code="echo one > a.txt\necho two > a.txt\necho three >> a.txt\ncat a.txt",
            options=["one\ntwo\nthree", "three", "two\nthree"],
            answer=2,
        ),
        Explain(
            id="sh-l07-explain2",
            lang="shell",
            body=(
                "<p>To take a line out of a file, keep all the others, just like in Python. <code>grep -v</code> does the keeping:</p>"
                "<ul><li><code>cp hosts.txt hosts.bak</code> makes a backup.</li>"
                "<li><code>grep -v '^leaf2 ' hosts.txt &gt; hosts.tmp</code> writes every other line to a new file.</li>"
                "<li><code>mv hosts.tmp hosts.txt</code> puts it in place of the old one.</li></ul>"
                "<p><code>^</code> means the start of the line. With the space after the name, the pattern fits <code>leaf2</code> but not <code>leaf20</code>.</p>"
                "<p>Never write to the file you're reading. In <code>grep -v x hosts.txt &gt; hosts.txt</code> the shell empties the file <b>before</b> grep opens it, and you lose everything.</p>"
                "<p>A date in the backup's name keeps older ones: <code>cp hosts.txt \"hosts.$(date +%F)\"</code> makes a copy named like <code>hosts.2027-01-15</code>.</p>"
            ),
            setup=HOSTS_SETUP,
            example="cat hosts.txt\necho\ngrep -v '^leaf2 ' hosts.txt > hosts.tmp\nmv hosts.tmp hosts.txt\ncat hosts.txt",
        ),
        SpotBug(
            id="sh-l07-bug",
            lang="shell",
            prompt="This should take spine1 out of hosts.txt and show the 3 lines left. Instead hosts.txt ends up empty. Tap the line that empties it.",
            note=rules("<code>grep -v spine1 file</code> prints every line without spine1.", "<code>&gt; file</code> empties that file before the command starts.", "<code>mv a b</code> puts the file a in place of b."),
            setup=HOSTS_SETUP,
            given=HOSTS_GIVEN,
            code="cp hosts.txt hosts.bak\ngrep -v spine1 hosts.txt > hosts.txt\ncat hosts.txt",
            bug_line=1,
            fixed_line="grep -v spine1 hosts.txt > hosts.tmp && mv hosts.tmp hosts.txt",
            explanation="The shell empties hosts.txt before grep even starts, so there is nothing left to keep. Write to a second file, then move it into place.",
        ),
        Reorder(
            id="sh-l07-reorder",
            lang="shell",
            prompt="Put the lines in order: back the file up, take leaf1 out, then count the lines in both. hosts.bak should have 4 and hosts.txt 3.",
            note=rules("<code>cp a b</code> copies a to b. <code>mv a b</code> renames a to b, replacing b.", "<code>grep -v '^leaf1 '</code> prints every line that doesn't start with leaf1 and a space.", "<code>hosts.*</code> stands for every file whose name starts with <code>hosts.</code>, and <code>wc -l</code> counts the lines of each."),
            setup=HOSTS_SETUP,
            given=HOSTS_GIVEN,
            lines=["cp hosts.txt hosts.bak", "grep -v '^leaf1 ' hosts.txt > hosts.tmp", "mv hosts.tmp hosts.txt", "wc -l hosts.*"],
        ),
        Code(
            id="sh-l07-code",
            lang="shell",
            prompt="<p>Take <code>leaf2</code> out of <code>hosts.txt</code>. <code>leaf20</code> must stay. Before you change anything, copy the file to <code>hosts.bak</code>.</p><p>When you're done the folder should hold only <code>hosts.txt</code> and <code>hosts.bak</code>.</p>",
            note=rules("<code>cp old new</code> copies a file, and <code>mv old new</code> moves one into another's place.", "<code>grep -v '^word '</code> keeps lines that don't start with that word and a space.", "Write to a new file. <code>&gt;</code> would empty the one you're reading."),
            setup=HOSTS_SETUP,
            given=HOSTS_GIVEN,
            starter="# your commands here, one on each line\n",
            solution="cp hosts.txt hosts.bak\ngrep -v '^leaf2 ' hosts.txt > hosts.tmp\nmv hosts.tmp hosts.txt\n",
            alternatives=["cp hosts.txt hosts.bak\ngrep -v '^leaf2 ' hosts.bak > hosts.txt\n", "cp hosts.txt hosts.bak\nawk '$1 != \"leaf2\"' hosts.bak > hosts.txt\n"],
            checks='''def first(name):
    p = pathlib.Path(name)
    return [l.split()[0] for l in p.read_text().splitlines()] if p.exists() else "no such file"
check("devices in hosts.txt", first("hosts.txt"), ["leaf1", "leaf20", "spine1"])
check("devices in hosts.bak", first("hosts.bak"), ["leaf1", "leaf2", "leaf20", "spine1"])
check("files in the folder", sorted(p.name for p in pathlib.Path().iterdir()), ["hosts.bak", "hosts.txt"])
''',
            hints=["Three commands, in this order: copy, filter into a new file, move the new file into place.", "The middle one is grep -v '^leaf2 ' hosts.txt > hosts.tmp. The space before the last quote is what saves leaf20."],
        ),
    ],
)
