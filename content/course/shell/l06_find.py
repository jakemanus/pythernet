"""Shell lesson 6: find files by name and age, and clean up safely."""
from course.shell.files import LOGS_GIVEN, LOGS_SETUP, START
from pfpp.schema import Code, Explain, Lesson, Predict, SpotBug, TapFill
from pfpp.text import rules

LESSON = Lesson(
    id="sh-l06",
    title="Find old files",
    minutes=8,
    steps=[
        Explain(
            id="sh-l06-explain",
            lang="shell",
            body=(
                "<p>A switch that runs out of disk stops logging, or worse. <code>find</code> walks through a folder and everything under it, and keeps what passes your tests:</p>"
                "<ul><li><code>-type f</code>: files, not folders.</li>"
                "<li><code>-name '*.log'</code>: the name ends in .log. Keep the quotes, or the shell may fill in the <code>*</code> itself.</li>"
                "<li><code>-mtime +30</code>: last changed <b>more than</b> 30 days ago.</li>"
                "<li><code>-mtime -1</code>: changed in the last day.</li></ul>"
                "<p>Every test has to pass, so they narrow things down together.</p>"
                "<p>In the example, <code>logs</code> holds bgp.log (45 days old), link.log (2 days), ntp.log (31 days) and readme.txt (90 days).</p>"
            ),
            setup=LOGS_SETUP,
            example="find logs -type f\necho\nfind logs -name '*.log' -mtime +30",
        ),
        Predict(
            id="sh-l06-predict",
            lang="shell",
            prompt="What does this print?",
            note=rules("<code>find logs -type f</code> lists the files in the folder logs, one on each line.", "<code>-mtime +30</code> keeps files last changed more than 30 days ago.", "<code>wc -l</code> counts lines."),
            setup=LOGS_SETUP,
            given=LOGS_GIVEN,
            code="find logs -type f -mtime +30 | wc -l",
            options=["2", "3", "4"],
            answer=1,
        ),
        SpotBug(
            id="sh-l06-bug",
            lang="shell",
            prompt="This should list the .log files not changed for more than 7 days. It prints no files at all. Tap the broken line.",
            note=rules("<code>-mtime</code> counts whole days since the file last changed. A <code>+</code> means more than, a <code>-</code> means less than, and a bare number means exactly that many."),
            setup=LOGS_SETUP,
            given=LOGS_GIVEN,
            code="echo 'Old logs:'\nfind logs -name '*.log' -mtime 7",
            bug_line=1,
            fixed_line="find logs -name '*.log' -mtime +7",
            explanation="Without the +, find looks for files changed exactly 7 days ago, and there are none.",
        ),
        Explain(
            id="sh-l06-explain2",
            lang="shell",
            body=(
                "<p>Add <code>-exec</code> to run a command on each file it finds. <code>{}</code> is where the file's name goes, and <code>\\;</code> marks the end of the command:</p>"
                "<p><code>find logs -name '*.log' -mtime +30 -exec rm {} \\;</code></p>"
                "<p><code>rm</code> deletes for good, with no undo and no bin. So work in two steps:</p>"
                "<ul><li>Run the <code>find</code> <b>without</b> <code>-exec</code> and read the list.</li>"
                "<li>Only when the list is right, run it again with <code>-exec rm {} \\;</code> on the end.</li></ul>"
            ),
            setup=LOGS_SETUP,
            example="find logs -name '*.log' -mtime +40\necho\nfind logs -name '*.log' -mtime +40 -exec rm {} \\;\nls logs",
        ),
        TapFill(
            id="sh-l06-tapfill",
            lang="shell",
            prompt="Copy every file changed in the last 3 days into the folder keep, then list that folder. It should print link.log.",
            note=rules("<code>-mtime -3</code> means changed less than 3 days ago. <code>-mtime +3</code> means more than 3 days ago.", "In <code>-exec command {} \\;</code>, <code>{}</code> is where the file's name goes.", "<code>cp file folder</code> copies a file into a folder, and <code>ls keep</code> lists what's in keep."),
            setup=LOGS_SETUP + 'pathlib.Path("keep").mkdir()\n',
            given=LOGS_GIVEN,
            code="find logs -type f -mtime {0} -exec cp {1} keep \\;\nls keep",
            tokens=["+3", "-3", "{}", "logs"],
            answer=["-3", "{}"],
        ),
        Code(
            id="sh-l06-code",
            lang="shell",
            prompt="<p>Delete the <code>.log</code> files in <code>logs</code> that haven't changed for more than 30 days. Leave everything else alone, <code>readme.txt</code> included. Look at the list before you delete: each Check starts again with all four files, so you can try as often as you like.</p>",
            note=rules("<code>find folder -name '*.txt' -mtime +5</code> lists .txt files older than 5 days.", "<code>-exec rm {} \\;</code> on the end deletes each file found."),
            setup=LOGS_SETUP,
            given=LOGS_GIVEN,
            starter=START,
            solution="find logs -name '*.log' -mtime +30 -exec rm {} \\;\n",
            alternatives=["find logs -type f -name '*.log' -mtime +30 -delete\n"],
            checks='''check("files left in logs", sorted(os.listdir("logs")), ["link.log", "readme.txt"])
for name, days in (("old2.log", 60), ("new2.log", 5)):
    p = pathlib.Path("logs", name)
    p.write_text("x")
    os.utime(p, (time.time() - days * 86400 - 60,) * 2)
again()
check("after a 60 day and a 5 day old log are added", sorted(os.listdir("logs")), ["link.log", "new2.log", "readme.txt"])
''',
            hints=["First get the list right: two tests, one for the name and one for the age. It should print logs/bgp.log and logs/ntp.log.", "Then put -exec rm {} \\; on the end of the same command."],
        ),
    ],
)
