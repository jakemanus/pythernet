"""CSV files lesson 3: file modes, csv.writer, and appending instead of rewriting."""
from course.csvfiles.files import DEVICES_GIVEN, DEVICES_SETUP, READ_BACK, SUBNETS, SUBNETS_GIVEN, SUBNETS_SETUP
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant
from pfpp.text import rules

STARTER = '''import csv


def add(cidr, name, site):
    # your code here
    return True


print(add("10.10.4.0/23", "rack3", "lon1"))
print(add("10.10.6.0/23", "rack1", "lon1"))
'''
SOLUTION = STARTER.replace(
    "    # your code here\n",
    '''    with open("subnets.csv", newline="") as f:
        for row in csv.reader(f):
            if row[1] == name and row[2] == site:
                return False
    with open("subnets.csv", "a", newline="") as f:
        csv.writer(f).writerow([cidr, name, site])
''',
)
SHOW = 'with open("subnets.csv", newline="") as f:\n    rows = list(csv.reader(f))'

LESSON = Lesson(
    id="csv-l03",
    title="Add a row",
    minutes=9,
    steps=[
        Explain(
            id="csv-l03-explain",
            body=(
                "<p>The second thing you give <code>open()</code> is the <b>mode</b>:</p>"
                "<ul><li><code>\"r\"</code> reads. It's what you get if you say nothing.</li>"
                "<li><code>\"a\"</code> appends: what you write goes after what's already there.</li>"
                "<li><code>\"w\"</code> writes a new file. If the file exists, it's emptied <b>the moment you open it</b>, before you've written anything.</li></ul>"
                "<p>Adding a row is the one change that doesn't need a rewrite. Append touches only the end of the file, so it's as quick on a million rows as on ten.</p>"
                "<p><code>csv.writer(f).writerow([\"10.10.4.0/23\", \"rack3\", \"lon1\"])</code> writes the commas, the line break, and quotes around any field that needs them.</p>"
                "<p>Two things to watch. If the last line of the file has no line break, your new row lands on the end of that line. "
                "And <code>csv.writer</code> ends lines the Windows way (<code>\\r\\n</code>) unless you say <code>csv.writer(f, lineterminator=\"\\n\")</code>.</p>"
            ),
            example=(
                "import csv\n\n"
                'with open("subnets.csv", "w", newline="") as f:\n'
                '    csv.writer(f).writerow(["10.10.0.0/23", "rack1", "lon1"])\n'
                'with open("subnets.csv", "a", newline="") as f:\n'
                '    csv.writer(f).writerow(["10.10.2.0/23", "rack2, rear", "lon1"])\n\n'
                'with open("subnets.csv") as f:\n'
                "    print(f.read())\n"
            ),
        ),
        Predict(
            id="csv-l03-predict",
            prompt=f"The file below holds {len(SUBNETS)} characters. This opens it with \"w\", writes nothing, then reads it back. What does it print?",
            note=rules(
                "<code>open(name, \"w\")</code> starts a new, empty file, even if there was one with that name.",
                "<code>pass</code> means \"do nothing\".",
                "<code>len(text)</code> counts characters.",
            ),
            setup=SUBNETS_SETUP,
            given=SUBNETS_GIVEN,
            code='with open("subnets.csv", "w") as f:\n    pass\nwith open("subnets.csv") as f:\n    print(len(f.read()))',
            options=["0", str(len(SUBNETS)), "FileNotFoundError"],
            answer=0,
        ),
        SpotBug(
            id="csv-l03-bug",
            prompt="This should add rack3 to the 6 lines already in the file and print 7. It prints 1 instead, and the other rows are gone. Tap the broken line.",
            note=rules(
                "<code>\"r\"</code> reads a file, <code>\"a\"</code> adds to the end of it, <code>\"w\"</code> starts it again from empty.",
                "<code>csv.writer(f).writerow(x)</code> writes the list x as one row.",
            ),
            setup=SUBNETS_SETUP,
            given=SUBNETS_GIVEN,
            code=(
                'import csv\nnew = ["10.10.4.0/23", "rack3", "lon1"]\nwith open("subnets.csv", "w", newline="") as f:\n    csv.writer(f).writerow(new)\n'
                'with open("subnets.csv") as f:\n    print(len(f.readlines()))'
            ),
            bug_line=2,
            fixed_line='with open("subnets.csv", "a", newline="") as f:',
            explanation="\"w\" emptied the file as soon as it opened. \"a\" keeps what's there and writes after it.",
        ),
        TapFill(
            id="csv-l03-tap",
            prompt="Fill the blanks so it adds one device to the end of the file and keeps the rest. The new last line should be leaf3,SONiC,\"rack 5, rear\".",
            note=rules(
                "<code>\"a\"</code> adds to the end of a file. <code>\"w\"</code> starts it again from empty.",
                "<code>.writerow(x)</code> writes one row: x is a list of fields. <code>.writerows(x)</code> writes several: x is a list of rows.",
            ),
            setup=DEVICES_SETUP,
            given=DEVICES_GIVEN,
            code=(
                'import csv\nwith open("devices.csv", {0}, newline="") as f:\n    csv.writer(f).{1}(["leaf3", "SONiC", "rack 5, rear"])\n'
                'with open("devices.csv") as f:\n    print(f.read())'
            ),
            tokens=['"a"', '"w"', "writerow", "writerows"],
            answer=['"a"', "writerow"],
        ),
        AnotherWay(
            id="csv-l03-another",
            prompt="Different ways to add the row in new. Which ones leave the same rows in the file?",
            note=rules(
                "<code>\"a\"</code> adds to the end of a file. <code>\"w\"</code> starts it again from empty.",
                "<code>.writerow(x)</code> writes the list x as one row. <code>.writerows(x)</code> writes a list of rows.",
                "<code>\",\".join(new)</code> puts the pieces of new together with commas between them. It doesn't add quotes.",
                "Each version ends by reading the file back into rows, a list of lists.",
            ),
            setup=SUBNETS_SETUP + 'new = ["10.10.4.0/23", "rack3, rear", "lon1"]\n',
            given={**SUBNETS_GIVEN, "Already set for you": 'new = ["10.10.4.0/23",\n       "rack3, rear", "lon1"]'},
            target="rows",
            reference='import csv\nwith open("subnets.csv", "a", newline="") as f:\n    csv.writer(f).writerow(new)\n' + SHOW,
            variants=[
                Variant(
                    code=(
                        "import csv\n" + SHOW + '\nrows.append(new)\nwith open("subnets.csv", "w", newline="") as f:\n    csv.writer(f).writerows(rows)\n' + SHOW
                    ),
                    same=True,
                    why="Same rows, but it reads and rewrites the whole file to add one line. If it stops halfway through writing, you lose rows.",
                ),
                Variant(
                    code='import csv\nwith open("subnets.csv", "a") as f:\n    f.write(",".join(new) + "\\n")\n' + SHOW,
                    same=False,
                    why="Nothing puts quotes around rack3, rear, so the new row reads back as four fields instead of three.",
                ),
            ],
            when_to_use=(
                "Append with csv.writer when you're only adding. Rewrite when the new row has to go somewhere other than the end, such as in sorted order."
            ),
        ),
        Code(
            id="csv-l03-code",
            prompt=(
                "Write <code>add(cidr, name, site)</code>. If the file already has a row with that name <b>and</b> site, leave the file alone and return <code>False</code>. "
                "Otherwise add the row <code>cidr,name,site</code> to the end of the file and return <code>True</code>. "
                "The two calls at the bottom should print <code>True</code>, then <code>False</code>."
            ),
            note=rules(
                "<code>for row in csv.reader(f):</code> gives each line as a list: <code>row[0]</code> is the cidr, <code>row[1]</code> the name, <code>row[2]</code> the site.",
                "<code>return False</code> ends the function straight away, so nothing after it runs.",
                "<code>open(name, \"a\", newline=\"\")</code> opens a file to add to its end. <code>csv.writer(f).writerow([a, b, c])</code> writes one row.",
            ),
            setup=SUBNETS_SETUP,
            given=SUBNETS_GIVEN,
            starter=STARTER,
            solution=SOLUTION,
            checks=READ_BACK + (
                'check("the last row", _rows()[-1], ["10.10.4.0/23", "rack3", "lon1"])\n'
                'check("lines in the file", len(_rows()), 7)\n'
                'check("same name, other site", add("10.20.2.0/23", "rack2", "fra1"), True)\n'
                'check("same name and site", add("10.99.0.0/23", "rack2", "fra1"), False)\n'
                'check("a name with a comma", add("10.20.4.0/23", "rack3, rear", "fra1"), True)\n'
                'check("how it reads back", _rows()[-1], ["10.20.4.0/23", "rack3, rear", "fra1"])\n'
                'check("lines in the file now", len(_rows()), 9)\n'
            ),
            hints=[
                "Two parts: open the file to read and look for a match, then open it again to append.",
                "In the first part: if row[1] == name and row[2] == site: return False",
                "Second part: with open(\"subnets.csv\", \"a\", newline=\"\") as f: and inside it csv.writer(f).writerow([cidr, name, site])",
            ],
        ),
    ],
)
