"""Reading lesson 2: what each name holds, by following one value through."""
from course.reading.files import ASKED, OPTICS_GIVEN, OPTICS_SETUP, READ
from pfpp.schema import Choose, Code, Explain, Lesson, Predict, SpotBug
from pfpp.text import rules

WEAK = READ + '''

for optic in read_optics("optics.csv"):
    if float(optic["rx"]) < -10:
        print(optic["port"], "weak light")
'''

LESSON = Lesson(
    id="read-l02",
    title="What does each name hold?",
    minutes=8,
    steps=[
        Explain(
            id="read-l02-explain",
            body=(
                "<p>Once you know what a script is for, take <b>one</b> row of real data and follow it through. At each name, ask two things: <b>what kind of thing is it</b>, and <b>what's in it right now?</b></p>"
                "<ul><li>Square brackets with a number, <code>x[0]</code>: x is a list or text.</li>"
                "<li>Square brackets with a word, <code>x[\"port\"]</code>: x is a dict.</li>"
                "<li><code>for a in x</code>: x holds many things, and a is one of them.</li>"
                "<li><code>float(x)</code> or <code>int(x)</code>: x was text until now.</li></ul>"
                "<p>Names help too. <code>optics</code> is probably a list, and <code>optic</code> one item of it.</p>"
                "<p>If you can't tell, don't guess. Add two prints, run it, and take them out again:</p>"
            ),
            example='optics = [{"port": "Et1", "temp": "41.5"}]\nprint(type(optics).__name__, len(optics))\nprint(optics[0])\n',
        ),
        Choose(
            id="read-l02-optics",
            prompt="What does optics hold?",
            note=rules(
                "<code>csv.DictReader(f)</code> gives one dict for each row under the header line. The header's words are the keys.",
                "<code>list(...)</code> collects them in a list.",
            ),
            setup=OPTICS_SETUP,
            given=OPTICS_GIVEN,
            holds={"optics": ASKED},
            code=READ + '\n\noptics = read_optics("optics.csv")\nprint(optics[0]["vendor"])\n',
            options=["One dict with the whole file in it", "A list of 5 pieces of text, one for each line", "A list of 4 dicts, one for each row under the header"],
            answer=2,
            why="The last line shows it too: optics[0] picks an item by position, so optics is a list. Then [\"vendor\"] looks something up by name, so that item is a dict. The header line became the keys, which leaves 4 rows.",
        ),
        Predict(
            id="read-l02-predict",
            prompt="What does this print?",
            note=rules("Everything the csv module reads from a file is text, even when it looks like a number.", "<code>type(x).__name__</code> is the kind of thing x is. Text is called <code>str</code>, a decimal number <code>float</code>."),
            setup=OPTICS_SETUP,
            given=OPTICS_GIVEN,
            code=READ + '\n\noptic = read_optics("optics.csv")[0]\nprint(type(optic["temp"]).__name__)\nprint(type(float(optic["temp"])).__name__)\n',
            options=["str\nfloat", "float\nfloat", "str\nstr"],
            answer=0,
        ),
        SpotBug(
            id="read-l02-bug",
            prompt="This should print the ports whose received light (rx) is below -10. It stops with a TypeError: '<' not supported between instances of 'str' and 'int'. Tap the broken line.",
            note=rules("Every value from <code>csv.DictReader</code> is text.", "Python can't compare text with a number. <code>float(x)</code> turns text into a number first."),
            setup=OPTICS_SETUP,
            given=OPTICS_GIVEN,
            code=WEAK.replace('float(optic["rx"])', 'optic["rx"]'),
            bug_line=9,
            fixed_line='    if float(optic["rx"]) < -10:',
            explanation="optic[\"rx\"] holds the text \"-2.1\". Following one value from the file to this line shows it was never turned into a number.",
        ),
        Code(
            id="read-l02-code",
            prompt=(
                "<p>Write <code>average_temp(optics)</code>. It gets the list that <code>read_optics</code> returns and gives back the average temperature as a number, rounded to 1 decimal. For this file that's <code>56.1</code>.</p>"
                "<p>Before you write anything, work out what <code>optics</code> is, what one item of it is, and what <code>item[\"temp\"]</code> is.</p>"
            ),
            note=rules("Add up in a loop: start with <code>total = 0</code>, then <code>total += x</code> for each.", "<code>round(56.123, 1)</code> keeps 1 decimal, and <code>len(x)</code> counts the items."),
            setup=OPTICS_SETUP,
            given=OPTICS_GIVEN,
            starter=READ + '\n\ndef average_temp(optics):\n    # your code here\n    return 0\n\n\nprint(average_temp(read_optics("optics.csv")))\n',
            solution=READ + '''

def average_temp(optics):
    total = 0
    for optic in optics:
        total += float(optic["temp"])
    return round(total / len(optics), 1)


print(average_temp(read_optics("optics.csv")))
''',
            alternatives=[READ + '\n\ndef average_temp(optics):\n    return round(sum(float(o["temp"]) for o in optics) / len(optics), 1)\n\n\nprint(average_temp(read_optics("optics.csv")))\n'],
            checks='''check("this file", average_temp(read_optics("optics.csv")), 56.1)
check("two other optics", average_temp([{"temp": "10.0"}, {"temp": "21.0"}]), 15.5)
''',
            hints=["optics is a list of dicts, so loop over it. Each temperature is text, so it needs float().", "In the loop: total += float(optic[\"temp\"]). After it: return round(total / len(optics), 1)."],
        ),
    ],
)
