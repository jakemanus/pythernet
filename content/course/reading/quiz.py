"""Reading test-out quiz."""
from course.reading.files import ASKED, FIND, LIST, OPTICS_GIVEN, OPTICS_SETUP, READ, SAVE
from pfpp.schema import AnotherWay, Choose, Code, Predict, SpotBug, Variant
from pfpp.text import rules

COUNT = READ + '''

def by_vendor(optics):
    counts = {}
    for optic in optics:
        vendor = optic["vendor"]
        counts[vendor] = counts.get(vendor, 0) + 1
    return counts


def main():
    counts = by_vendor(read_optics("optics.csv"))
    for vendor in sorted(counts):
        print(vendor, counts[vendor])


if __name__ == "__main__":
    main()
'''

QUIZ = [
    Choose(
        id="read-quiz-1",
        prompt="Which sentence describes the whole script?",
        note=rules("<code>csv.DictReader(f)</code> gives one dict for each row under the header.", "<code>counts.get(vendor, 0)</code> gives the count so far, or 0 the first time a vendor comes up."),
        setup=OPTICS_SETUP,
        given=OPTICS_GIVEN,
        code=COUNT,
        options=["It sorts the CSV file by vendor and saves it.", "It reads a CSV file of optics and prints how many there are from each vendor.", "It prints every optic with its vendor."],
        answer=1,
        why="by_vendor builds a dict of counts, and main prints one line for each vendor in it. Nothing is written back to the file.",
    ),
    Choose(
        id="read-quiz-2",
        prompt="What does counts hold in main()?",
        note=rules("<code>counts[vendor] = x</code> stores x under the key vendor.", "<code>return counts</code> hands it back to main."),
        setup=OPTICS_SETUP,
        given=OPTICS_GIVEN,
        holds={"counts": ASKED},
        code=COUNT,
        options=["A list of vendor names", "One number, how many optics there are", "A dict: each vendor's name with its count"],
        answer=2,
        why="It starts as {} and gets one key for each vendor. For this file it's {'Finisar': 2, 'Innolight': 2}.",
    ),
    Predict(
        id="read-quiz-3",
        prompt="What does this print?",
        note=rules("<code>return</code> ends a function straight away. A function that ends without one gives back <code>None</code>."),
        setup=OPTICS_SETUP,
        given=OPTICS_GIVEN,
        holds={"optic": "a dict for one row of the file", "a": ASKED, "b": ASKED},
        code=FIND + '\n\na = find("Et4")\nb = find("Et7")\nprint(a["vendor"])\nprint(b)\n',
        options=["Innolight\nNone", "Innolight\n{}", "Et4\nNone"],
        answer=0,
    ),
    AnotherWay(
        id="read-quiz-4",
        prompt="Which of these leave the same value in cool as the first one?",
        note=rules("In <code>[a for o in x if test]</code>, read the <code>for</code> first, then the <code>if</code>, then the front.", "<code>all(...)</code> gives True or False."),
        setup=LIST,
        target="cool",
        reference='cool = [o["port"] for o in optics if o["temp"] < 50]',
        variants=[
            Variant('cool = []\nfor o in optics:\n    if o["temp"] < 50:\n        cool.append(o["port"])', True, "The same loop, written out."),
            Variant('cool = all(o["temp"] < 50 for o in optics)', False, "This is one True or False for the whole list, not a list of ports."),
        ],
        when_to_use="Use the short form when there's one simple test. Write the loop when a line gets hard to read.",
    ),
    SpotBug(
        id="read-quiz-5",
        prompt="tidy should take the spaces off every vendor name and keep every row. After it runs, only the first row is left in the file. Tap the broken line.",
        note=rules("<code>save_optics(path, optics)</code> writes the list it's given over the whole file.", "What's indented under the <code>for</code> runs once for each row.", "<code>.strip()</code> takes spaces off both ends."),
        setup=OPTICS_SETUP + READ + SAVE,
        given={**OPTICS_GIVEN, "Already in the script": READ + SAVE},
        holds={"optics": "a list of dicts, one for each row", "optic": "a dict for one row", "done": "a list of the rows dealt with so far"},
        code='def tidy():\n    done = []\n    for optic in read_optics("optics.csv"):\n        optic["vendor"] = optic["vendor"].strip()\n        done.append(optic)\n        return save_optics("optics.csv", done)\n\n\ntidy()',
        bug_line=5,
        fixed_line='    save_optics("optics.csv", done)',
        explanation="The return sits inside the loop, so the function ends after the first row. Saving belongs after the loop.",
    ),
    Code(
        id="read-quiz-6",
        prompt=(
            "<p>Write <code>is_vendor(port, vendor)</code>. It gives back True when that port is in the file <b>and</b> has that vendor, and False otherwise. Use <code>find</code>, which is already there.</p>"
        ),
        note=rules("<code>find(port)</code> gives back a dict with the key <code>vendor</code>, or <code>None</code> when there's no such port."),
        setup=OPTICS_SETUP,
        given=OPTICS_GIVEN,
        starter=FIND + '\n\ndef is_vendor(port, vendor):\n    # your code here\n    return None\n\n\nprint(is_vendor("Et1", "Finisar"))\n',
        solution=FIND + '\n\ndef is_vendor(port, vendor):\n    optic = find(port)\n    if optic is None:\n        return False\n    return optic["vendor"] == vendor\n\n\nprint(is_vendor("Et1", "Finisar"))\n',
        checks='''check("right vendor", is_vendor("Et1", "Finisar"), True)
check("wrong vendor", is_vendor("Et2", "Finisar"), False)
check("no such port", is_vendor("Et9", "Finisar"), False)
''',
        hints=["Call find(port) and keep the answer. What if it's None?", "Deal with None first, then return optic[\"vendor\"] == vendor."],
    ),
]
