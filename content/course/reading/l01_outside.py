"""Reading lesson 1: what a script does as a whole, before any detail."""
from course.reading.files import OPTICS_GIVEN, OPTICS_SETUP, REPORT
from pfpp.schema import Choose, Code, Explain, Lesson, Predict
from pfpp.text import rules

LESSON = Lesson(
    id="read-l01",
    title="The big picture first",
    minutes=8,
    steps=[
        Explain(
            id="read-l01-explain",
            body=(
                "<p>Someone hands you a script you've never seen. The tempting thing is to start at line 1 and work out every word. You get lost by line 10. Read it from the outside in instead:</p>"
                "<ul><li><b>Where does it start?</b> Look at the <b>bottom</b>. A <code>def</code> only stores a function for later. The first real work is usually a call to <code>main()</code> on the last line.</li>"
                "<li><b>What goes in?</b> Look for <code>open(...)</code>, <code>sys.argv</code>, a login or a web address.</li>"
                "<li><b>What comes out?</b> Look for <code>print</code>, a file opened with <code>\"w\"</code>, or a change sent to a device.</li>"
                "<li><b>What are the parts?</b> Read only the function names. Good names tell you the plan.</li></ul>"
                "<p>Then put it in one sentence: \"It reads X, does Y, and prints Z.\" Now the details have somewhere to go.</p>"
                "<p>Here's how the order works. The two functions come first in the file, but nothing happens until the last line.</p>"
            ),
            example='def read():\n    print("2. reading")\n\n\ndef main():\n    print("1. main starts")\n    read()\n    print("3. main ends")\n\n\nmain()\n',
        ),
        Choose(
            id="read-l01-start",
            prompt="You start this script with python optics.py. Which line does the first real work?",
            note=rules(
                "<code>def</code> stores a function. The lines inside don't run until something calls it.",
                "<code>if __name__ == \"__main__\":</code> is true when you start the file yourself. It's false when another script imports it, so that script can use the functions without setting everything off.",
            ),
            setup=OPTICS_SETUP,
            given=OPTICS_GIVEN,
            code=REPORT,
            options=["def read_optics(path):, because it comes first", "main() on the last line", "print(...), because that's what you see"],
            answer=1,
            why="Everything above the last two lines only gets stored: one setting and three functions. The call to main() sets things going, and main() then calls the others.",
        ),
        Choose(
            id="read-l01-sum",
            prompt="Which sentence describes the whole script?",
            note=rules(
                "Look for what goes in (<code>open</code>), what comes out (<code>print</code>), and what the function names promise.",
                "<code>csv.DictReader(f)</code> turns each row of the file into a dict, using the words in the header line as keys.",
            ),
            setup=OPTICS_SETUP,
            given=OPTICS_GIVEN,
            code=REPORT,
            options=[
                "It reads a list of optics from a CSV file and prints the ones hotter than 70 degrees.",
                "It opens a CSV file, loops over it, turns text into a decimal number and compares it.",
                "It removes the optics hotter than 70 degrees from the CSV file.",
            ],
            answer=0,
            why="Say what goes in, what comes out and what decides it. The second answer is true, but it lists steps without saying what they're for. The third can't be right: the file is never opened for writing.",
        ),
        Predict(
            id="read-l01-predict",
            prompt="What does this script print?",
            note=rules("<code>float(\"73.0\")</code> turns text into a number.", "Follow <code>main()</code>: it takes one row at a time, asks <code>too_hot</code>, and prints two fields if the answer is True."),
            setup=OPTICS_SETUP,
            given=OPTICS_GIVEN,
            code=REPORT,
            options=["Et1 41.5\nEt3 38.4", "Et2 73.0\nEt4 71.5", "Et2 73.0"],
            answer=1,
        ),
        Code(
            id="read-l01-code",
            prompt=(
                "<p>You've been asked for a small change: the report should show the <b>vendor</b> between the port and the temperature, like <code>Et2 Innolight 73.0</code>.</p>"
                "<p>Find the one line that decides what's printed, and change only that.</p>"
            ),
            note=rules("Each <code>optic</code> is a dict with the keys <code>port</code>, <code>vendor</code>, <code>temp</code> and <code>rx</code>.", "<code>print(a, b, c)</code> prints the values with a space between them."),
            setup=OPTICS_SETUP,
            given=OPTICS_GIVEN,
            starter=REPORT,
            solution=REPORT.replace('optic["port"], optic["temp"]', 'optic["port"], optic["vendor"], optic["temp"]'),
            alternatives=[REPORT.replace('print(optic["port"], optic["temp"])', "print(f\"{optic['port']} {optic['vendor']} {optic['temp']}\")")],
            checks='''import contextlib, io
_out = io.StringIO()
with contextlib.redirect_stdout(_out):
    main()
check("the report", _out.getvalue().splitlines(), ["Et2 Innolight 73.0", "Et4 Innolight 71.5"])
check("too_hot still works", [too_hot({"temp": "70.0"}), too_hot({"temp": "70.1"})], [False, True])
''',
            hints=["Search for print. There's only one.", "Add optic[\"vendor\"] between the two values that are already there, with commas."],
        ),
    ],
)
