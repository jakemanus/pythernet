"""Arguments lesson 1: sys.argv."""
from course.args.typed import TYPE, typed
from pfpp.schema import Code, Explain, Lesson, Predict, SpotBug
from pfpp.text import rules

SETUP, GIVEN = typed("python drain.py leaf1 30")

LESSON = Lesson(
    id="args-l01",
    title="Words after the script's name",
    minutes=8,
    steps=[
        Explain(
            id="args-l01-explain",
            body=(
                "<p>Until now, changing what a script works on meant editing it. A tool people share takes that from the command line instead:</p>"
                "<p><code>python drain.py leaf1 30</code></p>"
                "<p>Python splits the line at the spaces and puts the words in a list called <code>sys.argv</code>. You need <code>import sys</code> to use it.</p>"
                "<ul><li><code>sys.argv[0]</code> is always the script's own name.</li>"
                "<li><code>sys.argv[1]</code> is the first word after it.</li>"
                "<li>Every item is <b>text</b>, even <code>30</code>.</li></ul>"
                "<p>Here's what a script sees when you type the line above:</p>"
            ),
            setup=SETUP,
            example="import sys\n\nprint(sys.argv)\nprint(sys.argv[1])\n",
        ),
        Predict(
            id="args-l01-predict",
            prompt="What does this print?",
            note=rules("<code>sys.argv</code> is a list of the words typed after <code>python</code>. The script's own name is the first.", "<code>len(x)</code> counts the items in a list."),
            setup=SETUP,
            given=GIVEN,
            code="import sys\n\nprint(len(sys.argv))\nprint(sys.argv[2])\n",
            options=["2\n30", "3\n30", "3\nleaf1"],
            answer=1,
        ),
        SpotBug(
            id="args-l01-bug",
            prompt="This should print 40, the minutes plus 10. It stops with: can only concatenate str (not \"int\") to str. Tap the broken line.",
            note=rules("Everything in <code>sys.argv</code> is text.", "<code>int(\"30\")</code> turns text into a whole number."),
            setup=SETUP,
            given=GIVEN,
            code="import sys\n\nminutes = sys.argv[2]\nprint(minutes + 10)",
            bug_line=2,
            fixed_line="minutes = int(sys.argv[2])",
            explanation="Turn it into a number once, where it comes in. Every line after that can then use it as one.",
        ),
        Explain(
            id="args-l01-explain2",
            body=(
                "<p>People forget a word. Then <code>sys.argv[2]</code> doesn't exist and they get an <code>IndexError</code>, which tells them nothing useful. So check the length first, show how the script should be used, and stop:</p>"
                "<p><code>sys.exit(2)</code> ends the script with <b>exit code</b> 2. The shell and other scripts read that number: 0 means it worked, anything else means it didn't. 2 is the usual one for \"you typed it wrong\".</p>"
                "<p>Remember that the script's own name counts, so two words after it means a length of <b>3</b>.</p>"
                "<p>In the example only <code>leaf1</code> was typed. (<code>try</code> is there just to show you the exit code.)</p>"
            ),
            setup=typed("python drain.py leaf1")[0],
            example=(
                "import sys\n\n\ndef main():\n    if len(sys.argv) != 3:\n        print(\"usage: drain.py DEVICE MINUTES\")\n        sys.exit(2)\n    print(\"draining\", sys.argv[1])\n\n\n"
                "try:\n    main()\nexcept SystemExit as stop:\n    print(\"exit code\", stop.code)\n"
            ),
        ),
        Code(
            id="args-l01-code",
            prompt=(
                "<p>Finish <code>main()</code> for a script that's started like this: <code>python drain.py leaf1 30</code>.</p>"
                "<ul><li>If there aren't exactly two words after the script's name, print a line that starts with <code>usage:</code> and stop with exit code 2.</li>"
                "<li>Otherwise print <code>leaf1 is out for 30 minutes, 0.5 hours</code>, with whatever device and minutes were typed. The hours are the minutes divided by 60.</li></ul>"
            ),
            note=rules("<code>sys.argv[0]</code> is the script's name, so two words after it means <code>len(sys.argv)</code> is 3.", "The words are text. <code>int(x)</code> makes a number, and <code>/</code> divides.", "<code>sys.exit(2)</code> stops the script with exit code 2."),
            setup=SETUP,
            given=GIVEN,
            starter="import sys\n\n\ndef main():\n    # your code here\n    print(sys.argv)\n\n\nif __name__ == \"__main__\":\n    main()\n",
            solution='''import sys


def main():
    if len(sys.argv) != 3:
        print("usage: drain.py DEVICE MINUTES")
        sys.exit(2)
    device = sys.argv[1]
    minutes = int(sys.argv[2])
    print(f"{device} is out for {minutes} minutes, {minutes / 60} hours")


if __name__ == "__main__":
    main()
''',
            checks=TYPE + '''check("drain.py leaf1 30", _type("leaf1 30"), "leaf1 is out for 30 minutes, 0.5 hours")
check("drain.py spine2 90", _type("spine2 90"), "spine2 is out for 90 minutes, 1.5 hours")
check("drain.py leaf1", _type("leaf1"), "stopped with exit code 2")
check("drain.py, with nothing after it", _type(""), "stopped with exit code 2")
check("drain.py leaf1 30 now", _type("leaf1 30 now"), "stopped with exit code 2")
''',
            hints=["Start with the check: if len(sys.argv) != 3. Under it, print the usage line and call sys.exit(2).", "After the check, give the words names: device = sys.argv[1] and minutes = int(sys.argv[2]).", "The last line is an f-string: f\"{device} is out for {minutes} minutes, {minutes / 60} hours\"."],
        ),
    ],
)
