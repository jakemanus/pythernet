"""Reading lesson 5: changing someone else's script without breaking the rest of it."""
from course.reading.files import OPTICS_GIVEN, OPTICS_SETUP, READ, SAVE
from pfpp.schema import Choose, Code, Explain, Lesson, SpotBug, TapFill
from pfpp.text import rules

BASE = READ + SAVE
SWAP = BASE + '''

def set_vendor(port, vendor):
    optics = read_optics("optics.csv")
    for optic in optics:
        if optic["port"] == port:
            optic["vendor"] = vendor
            save_optics("optics.csv", optics)
            return True
    return False
'''

LESSON = Lesson(
    id="read-l05",
    title="Change it without breaking it",
    minutes=11,
    steps=[
        Explain(
            id="read-l05-explain",
            body=(
                "<p>Reading a script is usually the first half of the job. The second half is \"can you make it do this as well?\"</p>"
                "<ul><li><b>Run it first</b>, unchanged, so you know what right looks like.</li>"
                "<li><b>Use what's there.</b> If a function already reads the file, call it. Don't write a second one.</li>"
                "<li><b>Copy the house style.</b> If the other functions return True or False, yours should too.</li>"
                "<li><b>Before you change a function, find who calls it.</b> Search for its name. Every caller gets the new behavior.</li>"
                "<li><b>Run it again</b>, the old jobs as well as the new one.</li></ul>"
                "<p>The script in this lesson has the shape you'll meet most: one function reads the file, one writes it back, and the others do their work in between.</p>"
            ),
            example='def read():\n    return ["leaf1", "leaf2"]\n\n\ndef count():\n    return len(read())\n\n\ndef first():\n    return read()[0]\n\n\n# read() has two callers: change it and both change\nprint(count(), first())\n',
        ),
        Choose(
            id="read-l05-choose",
            prompt="A colleague wants read_optics to skip rows over 70 degrees, so their report looks tidier. What else would happen the next time someone runs set_vendor?",
            note=rules(
                "<code>set_vendor</code> reads the file with <code>read_optics</code>, changes one row, and writes back the whole list.",
                "<code>open(path, \"w\")</code> empties the file, so only what's in the list is in the file afterwards.",
                "<code>csv.DictWriter(f, fields)</code> writes dicts as rows, and <code>.writeheader()</code> writes the header line first.",
            ),
            setup=OPTICS_SETUP,
            given=OPTICS_GIVEN,
            code=SWAP + '\n\nprint(set_vendor("Et2", "Coherent"))\n',
            options=["Nothing, set_vendor doesn't look at temperatures", "It would stop with an error on the skipped rows", "The rows over 70 would be gone from the file for good"],
            answer=2,
            why="set_vendor writes back exactly what read_optics gave it. Rows that were never read are never written. Skip them in the report instead, where they're only being shown.",
        ),
        TapFill(
            id="read-l05-tapfill",
            prompt="Fill in the new function so it uses the two that are already there. It should print 4, the number of rows still in the file, and then True.",
            note=rules("<code>read_optics(path)</code> gives back a list of dicts. <code>save_optics(path, optics)</code> writes a list of dicts over the file.", "<code>.append(x)</code> adds x to the end of a list, in memory only. The file doesn't change until it's saved."),
            setup=OPTICS_SETUP + BASE,
            given={**OPTICS_GIVEN, "Already in the script": BASE},
            holds={"optics": "a list of dicts, one for each row", "vendor": "text, such as 'Finisar'", "optic": "a dict for one row of the file"},
            code='''def rename(old, new):
    optics = {0}("optics.csv")
    for optic in optics:
        if optic["vendor"] == old:
            optic["vendor"] = new
    {1}("optics.csv", optics)


rename("Finisar", "Coherent")
names = [o["vendor"] for o in read_optics("optics.csv")]
print(len(names), names.count("Coherent"))
'''.replace('print(len(names), names.count("Coherent"))', 'print(len(names))\nprint("Coherent" in names)'),
            tokens=["open", "save_optics", "read_optics", "print"],
            answer=["read_optics", "save_optics"],
        ),
        SpotBug(
            id="read-l05-bug",
            prompt="remove_vendor should take one vendor's rows out of the file and keep the rest. Instead the file ends up with only the rows it should have removed. Tap the broken line.",
            note=rules("A list comprehension keeps the items that pass the test after <code>if</code>.", "<code>==</code> means equal, <code>!=</code> means different.", "<code>save_optics</code> writes exactly the list it's given."),
            setup=OPTICS_SETUP + BASE,
            given={**OPTICS_GIVEN, "Already in the script": BASE},
            holds={"kept": "a list of dicts, the rows to write back"},
            code='def remove_vendor(vendor):\n    optics = read_optics("optics.csv")\n    kept = [o for o in optics if o["vendor"] == vendor]\n    save_optics("optics.csv", kept)\n\n\nremove_vendor("Finisar")',
            bug_line=2,
            fixed_line='    kept = [o for o in optics if o["vendor"] != vendor]',
            explanation="The list holds what to keep, so the test has to be true for the rows that stay.",
        ),
        Code(
            id="read-l05-code",
            prompt=(
                "<p>Add <code>remove_port(port)</code> to this script. It takes the row for that port out of <code>optics.csv</code>. Follow the style of <code>set_vendor</code>: use <code>read_optics</code> and <code>save_optics</code>, and give back <code>True</code> when a row was removed or <code>False</code> when there was no such port.</p>"
                "<p>When there's no such port, leave the file as it is.</p>"
            ),
            note=rules("Build a second list of the rows to keep: <code>[o for o in optics if test]</code>.", "If the new list is as long as the old one, nothing was removed."),
            setup=OPTICS_SETUP,
            given=OPTICS_GIVEN,
            starter=SWAP + '\n\ndef remove_port(port):\n    # your code here\n    return False\n\n\nprint(remove_port("Et3"))\nprint(remove_port("Et9"))\n',
            solution=SWAP + '''

def remove_port(port):
    optics = read_optics("optics.csv")
    kept = [o for o in optics if o["port"] != port]
    if len(kept) == len(optics):
        return False
    save_optics("optics.csv", kept)
    return True


print(remove_port("Et3"))
print(remove_port("Et9"))
''',
            checks='''check("ports left after your two calls", [o["port"] for o in read_optics("optics.csv")], ["Et1", "Et2", "Et4"])
check("remove a port that's there", remove_port("Et1"), True)
check("remove it again", remove_port("Et1"), False)
check("ports left", [o["port"] for o in read_optics("optics.csv")], ["Et2", "Et4"])
check("set_vendor still works", set_vendor("Et2", "Coherent"), True)
check("a row reads back whole", read_optics("optics.csv")[0], {"port": "Et2", "vendor": "Coherent", "temp": "73.0", "rx": "-3.4"})
''',
            hints=["Three steps: read the list, build kept without that port, save kept.", "Between the second and third step, compare len(kept) with len(optics). If they're equal, return False before you save."],
        ),
    ],
)
