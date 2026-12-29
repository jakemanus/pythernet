"""CSV files test-out quiz: pass it to skip the lessons."""
from course.csvfiles.files import DEVICES_GIVEN, DEVICES_SETUP, READ_BACK, SUBNETS_GIVEN, SUBNETS_SETUP
from pfpp.schema import Code, Predict, SpotBug, TapFill
from pfpp.text import rules

STARTER = '''import csv
import os


def delete_site(site):
    # your code here
    return 0


print(delete_site("lon1"))
'''

QUIZ = [
    Predict(
        id="csv-quiz-reader",
        prompt="What does this print?",
        note=rules(
            "<code>csv.reader</code> gives each line as a list of fields. A field in quotes stays in one piece, and the quotes are taken off.",
            "<code>[-1]</code> is the last item in a list.",
        ),
        code="import csv\nlines = ['leaf2,Cumulus,\"rack 4, rear\"']\nfor row in csv.reader(lines):\n    print(row[-1])",
        options=["rack 4, rear", "rear", '"rack 4, rear"', 'rear"'],
        answer=0,
        holds={"row": "a list of the fields in one line, each one text"},
    ),
    TapFill(
        id="csv-quiz-append",
        prompt="Fill the blanks so it adds spine2 to the end of the file, then prints the number of devices: 4. The header line isn't a device.",
        note=rules(
            "<code>open(name, \"a\")</code> adds to the end of a file. <code>open(name, \"w\")</code> empties it first.",
            "<code>csv.DictReader</code> uses the header line for its keys, so that line isn't one of its rows. <code>csv.reader</code> gives every line.",
        ),
        setup=DEVICES_SETUP,
        given=DEVICES_GIVEN,
        code=(
            'import csv\nwith open("devices.csv", {0}, newline="") as f:\n    csv.writer(f).writerow(["spine2", "SONiC", "rack 9"])\n'
            'with open("devices.csv", newline="") as f:\n    print(len(list(csv.{1}(f))))'
        ),
        tokens=['"a"', '"w"', "DictReader", "reader"],
        answer=['"a"', "DictReader"],
    ),
    SpotBug(
        id="csv-quiz-order",
        prompt="This should print each name in the file, then how many there are: 5. The names come out, but it ends with 0. Tap the broken line.",
        note=rules(
            "An open file remembers how far you've read. At the end, there's nothing left to give.",
            "<code>csv.DictReader(f)</code> hands out rows from the file one at a time. <code>list(x)</code> collects everything x hands out.",
            "You can go over a list as many times as you like.",
        ),
        setup=SUBNETS_SETUP,
        given=SUBNETS_GIVEN,
        code='import csv\nwith open("subnets.csv", newline="") as f:\n    rows = csv.DictReader(f)\n    for row in rows:\n        print(row["name"])\n    print(len(list(rows)))',
        bug_line=2,
        fixed_line="    rows = list(csv.DictReader(f))",
        explanation="The loop used up the reader, so there was nothing left to count. Put the rows in a list when you need them more than once.",
        holds={"rows": "the rows of the file, each one a dict"},
    ),
    SpotBug(
        id="csv-quiz-match",
        prompt="This should drop only rack2 at lon1 and print 2, the number of rows kept. It prints 0. Tap the broken line.",
        note=rules(
            "<code>a and b</code> is true only when both are. <code>a != b</code> is True when they're different.",
            "<code>row[1]</code> is the name, <code>row[2]</code> is the site, and <code>row[1:]</code> is a list of both.",
        ),
        code=(
            'rows = [["10.10.0.0/23", "rack1", "lon1"], ["10.10.2.0/23", "rack2", "lon1"], ["10.20.2.0/23", "rack2", "fra1"]]\nkept = []\n'
            'for row in rows:\n    if row[1] != "rack2" and row[2] != "lon1":\n        kept.append(row)\nprint(len(kept))'
        ),
        bug_line=3,
        fixed_line='    if row[1:] != ["rack2", "lon1"]:',
        explanation="With and, a row had to differ in both fields to be kept. Compare the two fields together instead.",
    ),
    Code(
        id="csv-quiz-code",
        prompt=(
            "Write <code>delete_site(site)</code>. It takes every row for that site out of <code>subnets.csv</code>, keeps the other lines in order (the header too) "
            "and returns how many rows it took out. Write the kept rows to <code>subnets.tmp</code> first, then move that file into the place of <code>subnets.csv</code>. "
            "<code>delete_site(\"lon1\")</code> should return <code>3</code>."
        ),
        note=rules(
            "<code>csv.reader(f)</code> gives each line as a list, the header line included. <code>row[2]</code> is the site.",
            "<code>open(name, \"w\", newline=\"\")</code> starts a new file. <code>csv.writer(f).writerows(rows)</code> writes a list of rows.",
            "<code>os.replace(a, b)</code> moves the file a into the place of b.",
        ),
        setup=SUBNETS_SETUP,
        given=SUBNETS_GIVEN,
        starter=STARTER,
        solution=STARTER.replace(
            "    # your code here\n    return 0\n",
            '''    with open("subnets.csv", newline="") as f:
        rows = list(csv.reader(f))
    kept = [row for row in rows if row[2] != site]
    with open("subnets.tmp", "w", newline="") as f:
        csv.writer(f).writerows(kept)
    os.replace("subnets.tmp", "subnets.csv")
    return len(rows) - len(kept)
''',
        ),
        checks=READ_BACK + (
            'check("rows left", _rows(), [["cidr", "name", "site"], ["10.20.0.0/21", "fabric", "fra1"], ["10.20.0.0/23", "rack1", "fra1"]])\n'
            'check("files in the folder", os.listdir(), ["subnets.csv"])\n'
            'check("a site that isn\'t there", delete_site("ams1"), 0)\n'
            'check("the other site", delete_site("fra1"), 2)\n'
            'check("only the header left", _rows(), [["cidr", "name", "site"]])\n'
        ),
        hints=[
            "Read all the rows into a list, then build a second list of the ones to keep.",
            "kept = [row for row in rows if row[2] != site]",
            "Write kept to subnets.tmp, then os.replace(\"subnets.tmp\", \"subnets.csv\"). Return len(rows) - len(kept).",
        ],
        alternatives=[
            '''import csv
import os


def delete_site(site):
    gone = 0
    with open("subnets.csv", newline="") as old, open("subnets.tmp", "w", newline="") as new:
        writer = csv.writer(new)
        for row in csv.reader(old):
            if row[2] == site:
                gone += 1
            else:
                writer.writerow(row)
    os.replace("subnets.tmp", "subnets.csv")
    return gone


print(delete_site("lon1"))
''',
        ],
    ),
]
