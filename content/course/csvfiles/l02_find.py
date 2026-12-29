"""CSV files lesson 2: the whole file or a row at a time, and finding one row."""
from course.csvfiles.files import SUBNETS_GIVEN, SUBNETS_SETUP
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, TapFill, Variant
from pfpp.text import rules

STARTER = '''import csv


def find(name, site):
    with open("subnets.csv", newline="") as f:
        for row in csv.DictReader(f):
            pass  # your code here
    return None


print(find("rack1", "fra1"))
print(find("rack9", "fra1"))
'''

LESSON = Lesson(
    id="csv-l02",
    title="Whole file or row by row",
    minutes=9,
    steps=[
        Explain(
            id="csv-l02-explain",
            body=(
                "<p>There are two ways to get through a file.</p>"
                "<p><b>Read it all in.</b> <code>f.read()</code>, <code>f.readlines()</code> and <code>list(csv.reader(f))</code> put the whole file in memory. "
                "You can then sort it, count it and go over it as often as you like. That's the simple choice for a file of a few thousand rows.</p>"
                "<p><b>Go row by row.</b> <code>for row in csv.reader(f):</code> holds one row at a time. A 10 GB file needs no more memory than a small one, "
                "and you can stop as soon as you have what you came for. The price: you get one pass, in order.</p>"
                "<p>An open file remembers how far you've read. Once you reach the end there's nothing left, so a second loop over the same open file gets no rows. "
                "Open the file again, or keep the rows in a list.</p>"
                "<p>When you look for a row, check that the columns you compare really pick out <b>one</b> row. The same rack name can exist at two sites.</p>"
            ),
            example=(
                "import csv\n\n"
                'lines = ["cidr,name,site", "10.10.0.0/23,rack1,lon1", "10.20.0.0/23,rack1,fra1"]\n'
                "for row in csv.DictReader(lines):\n"
                '    if row["name"] == "rack1" and row["site"] == "fra1":\n'
                '        print(row["cidr"])\n'
            ),
        ),
        Predict(
            id="csv-l02-predict",
            prompt="The file has 6 lines, header included. What does this print?",
            note=rules(
                "<code>f.readlines()</code> gives a list of the lines from where you are in the file to its end.",
                "An open file remembers how far you've read.",
            ),
            setup=SUBNETS_SETUP,
            given=SUBNETS_GIVEN,
            code='with open("subnets.csv") as f:\n    first = len(f.readlines())\n    second = len(f.readlines())\nprint(first, second)',
            options=["6 0", "6 6", "3 3", "6 12"],
            answer=0,
            holds={"first": "how many lines the first readlines() gave", "second": "how many lines the second readlines() gave"},
        ),
        TapFill(
            id="csv-l02-tap",
            prompt=(
                "Fill the blanks so it finds rack2 at lon1 and stops there. It should print 10.10.2.0/23 and then 3, "
                "because that's the third row and the loop goes no further."
            ),
            note=rules(
                "<code>a and b</code> is true only when both are. <code>a or b</code> is true when at least one is.",
                "<code>break</code> stops the loop. <code>continue</code> skips to the next turn of the loop.",
                "<code>checked += 1</code> adds one to checked.",
            ),
            setup=SUBNETS_SETUP,
            given=SUBNETS_GIVEN,
            code=(
                'import csv\nchecked = 0\nwith open("subnets.csv", newline="") as f:\n    for row in csv.DictReader(f):\n        checked += 1\n'
                '        if row["name"] == "rack2" {0} row["site"] == "lon1":\n            print(row["cidr"])\n            {1}\nprint(checked)'
            ),
            tokens=["and", "or", "break", "continue"],
            answer=["and", "break"],
        ),
        AnotherWay(
            id="csv-l02-another",
            prompt="Different ways to count the subnets in the file. Which ones give the same count?",
            note=rules(
                "<code>csv.DictReader(f)</code> uses the header line for the keys, so it isn't one of the rows you get.",
                "<code>list(x)</code> collects everything x hands out into a list.",
                "<code>f.readlines()</code> gives a list of every line in the file.",
            ),
            setup=SUBNETS_SETUP,
            given=SUBNETS_GIVEN,
            target="count",
            reference='import csv\nwith open("subnets.csv", newline="") as f:\n    rows = list(csv.DictReader(f))\ncount = len(rows)',
            variants=[
                Variant(
                    code='import csv\ncount = 0\nwith open("subnets.csv", newline="") as f:\n    for row in csv.DictReader(f):\n        count += 1',
                    same=True,
                    why="Same count, holding one row at a time. This one still works when the file is bigger than your memory.",
                ),
                Variant(
                    code='with open("subnets.csv") as f:\n    count = len(f.readlines())',
                    same=False,
                    why="This counts the header line too, so it's one too many.",
                ),
            ],
            when_to_use=(
                "Read it all in when the file is small or you need the rows more than once. Go row by row when the file is big, "
                "when it might grow, or when you can stop early."
            ),
        ),
        Code(
            id="csv-l02-code",
            prompt=(
                "Finish <code>find(name, site)</code>. It returns the <code>cidr</code> of the row where <b>both</b> the name and the site match, as text, "
                "and stops reading there. If no row matches it returns <code>None</code>. <code>find(\"rack1\", \"fra1\")</code> should return "
                "<code>\"10.20.0.0/23\"</code>, and <code>find(\"rack9\", \"fra1\")</code> should return <code>None</code>."
            ),
            note=rules(
                "<code>csv.DictReader(f)</code> gives one dict per row: <code>row[\"cidr\"]</code>, <code>row[\"name\"]</code>, <code>row[\"site\"]</code>.",
                "<code>return x</code> ends the function straight away, even in the middle of a loop. <code>with</code> still closes the file.",
                "<code>a and b</code> is true only when both are.",
            ),
            setup=SUBNETS_SETUP,
            given=SUBNETS_GIVEN,
            starter=STARTER,
            solution=STARTER.replace(
                "            pass  # your code here\n",
                '            if row["name"] == name and row["site"] == site:\n                return row["cidr"]\n',
            ),
            checks=(
                'check("rack1 at fra1", find("rack1", "fra1"), "10.20.0.0/23")\n'
                'check("rack1 at lon1", find("rack1", "lon1"), "10.10.0.0/23")\n'
                'check("a rack that isn\'t there", find("rack9", "fra1"), None)\n'
                'check("a rack at the wrong site", find("rack2", "fra1"), None)\n'
            ),
            hints=[
                "Replace pass with an if that checks two things joined by and.",
                "The test is row[\"name\"] == name and row[\"site\"] == site.",
                "Inside the if: return row[\"cidr\"]. The return None at the end already covers \"no match\".",
            ],
            alternatives=[
                'import csv\n\n\ndef find(name, site):\n    with open("subnets.csv", newline="") as f:\n        for cidr, row_name, row_site in csv.reader(f):\n'
                '            if (row_name, row_site) == (name, site):\n                return cidr\n    return None\n\n\n'
                'print(find("rack1", "fra1"))\nprint(find("rack9", "fra1"))\n',
            ],
        ),
    ],
)
