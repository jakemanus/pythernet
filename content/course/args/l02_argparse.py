"""Arguments lesson 2: argparse."""
from course.args.typed import TYPE, typed
from pfpp.schema import Code, Explain, Lesson, Predict, SpotBug, TapFill
from pfpp.text import rules

LESSON = Lesson(
    id="args-l02",
    title="Let argparse do the checking",
    minutes=9,
    steps=[
        Explain(
            id="args-l02-explain",
            body=(
                "<p>Counting words by hand gets tiresome once a script has options. <code>argparse</code> comes with Python and does it for you. You say what may be typed, and it checks, converts and writes the help.</p>"
                "<p>There are always three moves:</p>"
                "<ul><li><b>Make a parser:</b> <code>parser = argparse.ArgumentParser()</code></li>"
                "<li><b>Say what to expect:</b> <code>parser.add_argument(...)</code>, once for each thing</li>"
                "<li><b>Read what was typed:</b> <code>args = parser.parse_args()</code></li></ul>"
                "<p>And there are two kinds of argument:</p>"
                "<ul><li><code>\"device\"</code>, with no dashes, <b>must</b> be typed. Its place in the line decides what it is.</li>"
                "<li><code>\"--minutes\"</code>, with two dashes, is an <b>option</b>. It can be left out, and <code>default=</code> says what it is then.</li></ul>"
                "<p>Afterwards each one is a value on <code>args</code>: <code>args.device</code>, <code>args.minutes</code>.</p>"
                "<p>This example was started with <code>python drain.py leaf1 --minutes 45</code>.</p>"
            ),
            setup=typed("python drain.py leaf1 --minutes 45")[0],
            example=(
                "import argparse\n\nparser = argparse.ArgumentParser()\nparser.add_argument(\"device\")\nparser.add_argument(\"--minutes\", type=int, default=30)\nargs = parser.parse_args()\n\n"
                "print(args.device)\nprint(args.minutes + 1)\n"
            ),
        ),
        Predict(
            id="args-l02-predict",
            prompt="What does this print?",
            note=rules("A name without dashes, like <code>\"device\"</code>, has to be typed.", "A name with dashes, like <code>\"--minutes\"</code>, can be left out. <code>default=</code> is its value then.", "<code>type=int</code> turns what was typed into a number."),
            setup=typed("python drain.py spine1")[0],
            given=typed("python drain.py spine1")[1],
            code="import argparse\n\nparser = argparse.ArgumentParser()\nparser.add_argument(\"device\")\nparser.add_argument(\"--minutes\", type=int, default=30)\nargs = parser.parse_args()\nprint(args.device, args.minutes)\n",
            options=["spine1 None", "spine1 30", "It stops, because --minutes is missing"],
            answer=1,
        ),
        TapFill(
            id="args-l02-tapfill",
            prompt="Fill in the blanks so the line you typed works. It should print: lon1 True.",
            note=rules("Without dashes, a word is taken by its place in the line. With dashes, it's an option.", "<code>action=\"store_true\"</code> makes a switch: True when it's typed, False when it isn't. It takes no value after it.", "A dash inside a name becomes an underscore: <code>--dry-run</code> is read as <code>args.dry_run</code>."),
            setup=typed("python drain.py lon1 --dry-run")[0],
            given=typed("python drain.py lon1 --dry-run")[1],
            code="import argparse\n\nparser = argparse.ArgumentParser()\nparser.add_argument({0})\nparser.add_argument(\"--dry-run\", {1})\nargs = parser.parse_args()\nprint(args.site, args.dry_run)\n",
            tokens=['"--site"', "type=int", '"site"', 'action="store_true"'],
            answer=['"site"', 'action="store_true"'],
        ),
        SpotBug(
            id="args-l02-bug",
            prompt="This should print 3 tries left. It stops with: unsupported operand type(s) for -: 'str' and 'int'. Tap the broken line.",
            note=rules("Everything typed on the command line starts out as text. <code>type=int</code> on the argument tells argparse to turn it into a number."),
            setup=typed("python poll.py leaf1 --tries 4")[0],
            given=typed("python poll.py leaf1 --tries 4")[1],
            code="import argparse\n\nparser = argparse.ArgumentParser()\nparser.add_argument(\"device\")\nparser.add_argument(\"--tries\", default=5)\nargs = parser.parse_args()\nprint(args.tries - 1, \"tries left\")",
            bug_line=4,
            fixed_line="parser.add_argument(\"--tries\", type=int, default=5)",
            explanation="It works when --tries is left out, because the default really is a number. Type a value and it's text. With type=int you also get a clear message for --tries abc.",
        ),
        Code(
            id="args-l02-code",
            prompt=(
                "<p>Write <code>main()</code> with argparse. The script takes:</p>"
                "<ul><li><code>device</code>, which must be typed</li>"
                "<li><code>--minutes</code>, a whole number, <code>60</code> when it's left out</li>"
                "<li><code>--dry-run</code>, a switch</li></ul>"
                "<p>It prints <code>draining leaf1 for 60 minutes</code>. With <code>--dry-run</code> it prints <code>would drain leaf1 for 60 minutes</code>.</p>"
            ),
            note=rules("The three moves: <code>argparse.ArgumentParser()</code>, <code>parser.add_argument(...)</code> for each argument, <code>parser.parse_args()</code>.", "Options: <code>type=int</code> for a number, <code>default=60</code> for when it's left out, <code>action=\"store_true\"</code> for a switch.", "<code>--dry-run</code> is read as <code>args.dry_run</code>."),
            setup=typed("python drain.py leaf1 --dry-run")[0],
            given=typed("python drain.py leaf1 --dry-run")[1],
            starter="import argparse\n\n\ndef main():\n    parser = argparse.ArgumentParser()\n    # say what may be typed\n    args = parser.parse_args([])  # take out the [] once you have\n    # print the line\n\n\nif __name__ == \"__main__\":\n    main()\n",
            solution='''import argparse


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("device")
    parser.add_argument("--minutes", type=int, default=60)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    verb = "would drain" if args.dry_run else "draining"
    print(f"{verb} {args.device} for {args.minutes} minutes")


if __name__ == "__main__":
    main()
''',
            checks=TYPE + '''check("drain.py leaf1", _type("leaf1"), "draining leaf1 for 60 minutes")
check("drain.py leaf1 --dry-run", _type("leaf1 --dry-run"), "would drain leaf1 for 60 minutes")
check("drain.py --minutes 15 spine2", _type("--minutes 15 spine2"), "draining spine2 for 15 minutes")
check("drain.py, with no device", _type(""), "stopped with exit code 2")
check("drain.py leaf1 --minutes soon", _type("leaf1 --minutes soon"), "stopped with exit code 2")
''',
            hints=["Take the [] out of parse_args([]): with an empty list it ignores what was typed.", "Three add_argument lines: \"device\", then \"--minutes\" with type=int and default=60, then \"--dry-run\" with action=\"store_true\".", "Use if args.dry_run: to choose between the two lines to print."],
        ),
    ],
)
