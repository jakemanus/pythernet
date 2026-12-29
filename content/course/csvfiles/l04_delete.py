"""CSV files lesson 4: why a line can't be deleted in place, and read, keep, rewrite."""
from course.csvfiles.files import READ_BACK, SUBNETS_GIVEN, SUBNETS_SETUP
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Reorder, SpotBug, Variant
from pfpp.text import rules

ROWS_SETUP = '''rows = [
    ["10.10.0.0/23", "rack1", "lon1"],
    ["10.10.2.0/23", "rack2", "lon1"],
    ["10.20.0.0/23", "rack1", "fra1"],
]
'''

STARTER = '''import csv


def delete(name, site):
    # your code here
    return False


print(delete("rack1", "lon1"))
print(delete("rack9", "lon1"))
'''
SOLUTION = STARTER.replace(
    "    # your code here\n    return False\n",
    '''    with open("subnets.csv", newline="") as f:
        rows = list(csv.reader(f))
    kept = [row for row in rows if row[1:] != [name, site]]
    if len(kept) == len(rows):
        return False
    with open("subnets.csv", "w", newline="") as f:
        csv.writer(f).writerows(kept)
    return True
''',
)

LESSON = Lesson(
    id="csv-l04",
    title="Delete a row",
    minutes=10,
    steps=[
        Explain(
            id="csv-l04-explain",
            body=(
                "<p>Python has no \"delete this line\" for files, and no <code>f.remove()</code>. A file is one long run of characters on disk. "
                "Take a line out of the middle and everything after it has to move up to close the gap, so someone has to write it all again. "
                "Your editor does the same each time you press save.</p>"
                "<p>So deleting a row means writing the file again without it:</p>"
                "<ul><li><b>Read</b> every row into a list.</li>"
                "<li><b>Keep</b> the rows you want in a second list.</li>"
                "<li><b>Write</b> the kept rows back with <code>\"w\"</code>.</li></ul>"
                "<p>The order matters. <code>\"w\"</code> empties the file when it opens, so if you open it for writing before you've read it, there's nothing left to read.</p>"
                "<p>Say what to <b>keep</b> rather than removing rows from the list while you loop over it. Removing one shifts the rest along, and the loop then skips the next row.</p>"
            ),
            example=(
                "rows = [\n"
                '    ["10.10.0.0/23", "rack1", "lon1"],\n'
                '    ["10.10.2.0/23", "rack2", "lon1"],\n'
                "]\n"
                'kept = [row for row in rows if row[1:] != ["rack1", "lon1"]]\n'
                "print(kept)\n"
            ),
        ),
        Reorder(
            id="csv-l04-reorder",
            prompt="Put the lines in order so this deletes 10.10.2.0/23 from the file and prints 5, the number of lines it kept.",
            note=rules(
                "Opening a file with <code>\"w\"</code> empties it straight away.",
                "<code>list(csv.reader(f))</code> reads every line into a list of rows. <code>row[0]</code> is the first field.",
                "<code>.writerows(kept)</code> writes a list of rows.",
            ),
            setup=SUBNETS_SETUP,
            given=SUBNETS_GIVEN,
            lines=[
                "import csv",
                'with open("subnets.csv", newline="") as f:',
                "    rows = list(csv.reader(f))",
                'kept = [row for row in rows if row[0] != "10.10.2.0/23"]',
                'with open("subnets.csv", "w", newline="") as f:',
                "    csv.writer(f).writerows(kept)",
                "print(len(kept))",
            ],
        ),
        SpotBug(
            id="csv-l04-bug",
            prompt="This should delete only rack1 at lon1 and print 5, the number of lines left. It prints 4, because rack1 at fra1 went too. Tap the broken line.",
            note=rules(
                "<code>row[1]</code> is the name and <code>row[2]</code> is the site. <code>row[1:]</code> is a list of both.",
                "<code>[row for row in rows if test]</code> keeps the rows where the test is true.",
                "The header line is one of the rows.",
            ),
            setup=SUBNETS_SETUP,
            given=SUBNETS_GIVEN,
            code=(
                'import csv\nwith open("subnets.csv", newline="") as f:\n    rows = list(csv.reader(f))\nkept = [row for row in rows if row[1] != "rack1"]\n'
                'with open("subnets.csv", "w", newline="") as f:\n    csv.writer(f).writerows(kept)\nprint(len(kept))'
            ),
            bug_line=3,
            fixed_line='kept = [row for row in rows if row[1:] != ["rack1", "lon1"]]',
            explanation="The name alone matches two rows. Compare the name and the site together so only one row goes.",
        ),
        AnotherWay(
            id="csv-l04-another",
            prompt="Different ways to keep everything except rack1 at lon1. Which ones give the same kept?",
            note=rules(
                "<code>row[1:]</code> is a list of everything from position 1 on: here the name and the site.",
                "<code>a and b</code> is true only when both are. <code>a or b</code> is true when at least one is. <code>not x</code> swaps True and False.",
                "A row is kept when the test is true.",
            ),
            setup=ROWS_SETUP,
            target="kept",
            reference='kept = [row for row in rows if row[1:] != ["rack1", "lon1"]]',
            variants=[
                Variant(
                    code='kept = []\nfor row in rows:\n    if not (row[1] == "rack1" and row[2] == "lon1"):\n        kept.append(row)',
                    same=True,
                    why="Same rows. It spells out which row you don't want, then says not that one.",
                ),
                Variant(
                    code='kept = [row for row in rows if row[1] != "rack1" and row[2] != "lon1"]',
                    same=False,
                    why="This keeps a row only when the name and the site are both different, so all three rows are thrown away.",
                ),
                Variant(
                    code='kept = [row for row in rows if row[1] != "rack1" or row[2] != "lon1"]',
                    same=True,
                    why="Correct: a row stays if either field is different. It's easy to misread, which is why the first version is safer.",
                ),
            ],
            when_to_use="Compare the fields together as one list, or write the match and put not in front. Two != joined by and is a common way to delete too much.",
        ),
        Code(
            id="csv-l04-code",
            prompt=(
                "Write <code>delete(name, site)</code>. It takes the row with that name <b>and</b> site out of <code>subnets.csv</code>, keeps every other line in order "
                "(the header too) and returns <code>True</code>. If no row matches, it returns <code>False</code> and leaves the file as it was. "
                "The two calls at the bottom should print <code>True</code>, then <code>False</code>."
            ),
            note=rules(
                "<code>rows = list(csv.reader(f))</code> reads every line into a list of rows. <code>row[1:]</code> is the list <code>[name, site]</code>.",
                "<code>open(name, \"w\", newline=\"\")</code> empties the file, so read it first.",
                "<code>csv.writer(f).writerows(kept)</code> writes a list of rows.",
                "If <code>len(kept) == len(rows)</code>, nothing was taken out.",
            ),
            setup=SUBNETS_SETUP,
            given=SUBNETS_GIVEN,
            starter=STARTER,
            solution=SOLUTION,
            checks=READ_BACK + (
                'check("names left", [r[1] + " " + r[2] for r in _rows()], ["name site", "fabric lon1", "rack2 lon1", "fabric fra1", "rack1 fra1"])\n'
                'check("a row that isn\'t there", delete("rack2", "fra1"), False)\n'
                'check("lines after that", len(_rows()), 5)\n'
                'check("the last row", delete("rack1", "fra1"), True)\n'
                'check("lines at the end", len(_rows()), 4)\n'
            ),
            hints=[
                "Three steps: read all the rows into a list, build a second list of the rows to keep, write that list back.",
                "kept = [row for row in rows if row[1:] != [name, site]]",
                "Before you write: if len(kept) == len(rows): return False. After you write: return True.",
            ],
        ),
    ],
)
