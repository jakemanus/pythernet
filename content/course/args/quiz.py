"""Arguments test-out quiz."""
from course.args.typed import TYPE, typed
from pfpp.schema import Choose, Code, Predict, SpotBug, TapFill
from pfpp.text import rules

QUIZ = [
    Predict(
        id="args-quiz-1",
        prompt="What does this print?",
        note=rules("<code>sys.argv</code> is a list of the words typed after <code>python</code>, all of them text. The script's own name is first.", "<code>+</code> joins two pieces of text."),
        setup=typed("python add.py 20 5")[0],
        given=typed("python add.py 20 5")[1],
        code="import sys\n\nprint(sys.argv[1] + sys.argv[2])\n",
        options=["205", "25", "add.py20"],
        answer=0,
    ),
    SpotBug(
        id="args-quiz-2",
        prompt="This should print the site you typed. Instead it always prints the usage line. Tap the broken line.",
        note=rules("<code>len(sys.argv)</code> counts the script's own name as well as the words after it.", "<code>!=</code> means different."),
        setup=typed("python report.py lon1")[0],
        given=typed("python report.py lon1")[1],
        code="import sys\n\nif len(sys.argv) != 1:\n    print(\"usage: report.py SITE\")\nelse:\n    print(sys.argv[1])",
        bug_line=2,
        fixed_line="if len(sys.argv) != 2:",
        explanation="One word after the script's name means two items in the list.",
    ),
    TapFill(
        id="args-quiz-3",
        prompt="Fill in the blanks so the line you typed prints 8, twice the number of tries.",
        note=rules("A name with two dashes is an option. Without them, it's a word that must be typed.", "<code>type=int</code> turns what was typed into a number. Text times 2 repeats the text."),
        setup=typed("python poll.py --tries 4")[0],
        given=typed("python poll.py --tries 4")[1],
        code="import argparse\n\nparser = argparse.ArgumentParser()\nparser.add_argument({0}, {1})\nargs = parser.parse_args()\nprint(args.tries * 2)\n",
        tokens=['"tries"', "default=8", '"--tries"', "type=int"],
        answer=['"--tries"', "type=int"],
    ),
    Predict(
        id="args-quiz-4",
        prompt="What does this print?",
        note=rules("<code>action=\"store_true\"</code> makes a switch: True when it's typed, False when it isn't.", "<code>default=</code> is the value when an option is left out."),
        setup=typed("python push.py leaf1 --site fra1")[0],
        given=typed("python push.py leaf1 --site fra1")[1],
        code="import argparse\n\nparser = argparse.ArgumentParser()\nparser.add_argument(\"device\")\nparser.add_argument(\"--site\", default=\"lon1\")\nparser.add_argument(\"--force\", action=\"store_true\")\nargs = parser.parse_args()\nprint(args.device, args.site, args.force)\n",
        options=["leaf1 lon1 False", "leaf1 fra1 True", "leaf1 fra1 False"],
        answer=2,
    ),
    Choose(
        id="args-quiz-5",
        prompt="What happens if someone types python fleet.py reboot leaf1?",
        note=rules("<code>choices=[...]</code> lists the words argparse accepts for that argument.", "When what was typed doesn't fit, <code>parse_args()</code> doesn't come back."),
        setup=typed("python fleet.py show leaf1")[0],
        given={"The line that works": "python fleet.py show leaf1"},
        code="import argparse\n\nparser = argparse.ArgumentParser()\nparser.add_argument(\"action\", choices=[\"show\", \"drain\"])\nparser.add_argument(\"device\")\nargs = parser.parse_args()\nprint(args.action, args.device)\n",
        options=["It prints reboot leaf1", "argparse prints a usage message and stops the script with exit code 2", "It uses the first choice, show"],
        answer=1,
        why="The check happens inside parse_args(), so none of the lines after it run. That's why your own functions never see a word they don't know.",
    ),
    Code(
        id="args-quiz-6",
        prompt=(
            "<p>Write <code>main()</code> with argparse. The script takes a <code>site</code>, which must be typed, and <code>--limit</code>, a whole number that is <code>10</code> when left out. It prints <code>lon1: showing 10 devices</code> with what was typed.</p>"
        ),
        note=rules("<code>parser.add_argument(\"name\")</code> for a word that must be typed, <code>\"--name\"</code> for an option.", "<code>type=int</code> makes it a number and <code>default=</code> says what it is when left out."),
        setup=typed("python devices.py lon1")[0],
        given=typed("python devices.py lon1")[1],
        starter="import argparse\n\n\ndef main():\n    # your code here\n    pass\n\n\nif __name__ == \"__main__\":\n    main()\n",
        solution='''import argparse


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("site")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    print(f"{args.site}: showing {args.limit} devices")


if __name__ == "__main__":
    main()
''',
        checks=TYPE + '''check("devices.py lon1", _type("lon1"), "lon1: showing 10 devices")
check("devices.py fra1 --limit 3", _type("fra1 --limit 3"), "fra1: showing 3 devices")
check("devices.py fra1 --limit few", _type("fra1 --limit few"), "stopped with exit code 2")
check("devices.py, with no site", _type(""), "stopped with exit code 2")
''',
        hints=["Make the parser, add two arguments, read them with parse_args().", "The arguments are \"site\" and \"--limit\" with type=int and default=10. Then print with an f-string using args.site and args.limit."],
    ),
]
