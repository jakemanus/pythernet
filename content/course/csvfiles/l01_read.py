"""CSV files lesson 1: why split(",") isn't enough, csv.reader and csv.DictReader."""
from course.csvfiles.files import DEVICES_GIVEN, DEVICES_SETUP
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, TapFill, Variant
from pfpp.text import rules

STARTER = '''import csv

sonic = []
location = {}
with open("devices.csv", newline="") as f:
    for row in csv.DictReader(f):
        pass  # your code here

print(sonic)
print(location)
'''

LESSON = Lesson(
    id="csv-l01",
    title="Read a CSV file",
    minutes=8,
    steps=[
        Explain(
            id="csv-l01-explain",
            body=(
                "<p>Inventories, subnet lists and cable plans are often kept as CSV: one row per line, with commas between the fields. "
                "The structure is already there, so you don't have to pick text apart.</p>"
                "<p><code>line.split(\",\")</code> works until a field has a comma of its own. CSV puts quotes around that field, "
                "like <code>\"rack 4, rear\"</code>, and split doesn't know about quotes.</p>"
                "<p>Python's <code>csv</code> module does:</p>"
                "<ul><li><code>csv.reader(f)</code> gives each row as a <b>list</b>: <code>row[0]</code>, <code>row[1]</code>. The header line counts as a row.</li>"
                "<li><code>csv.DictReader(f)</code> gives each row as a <b>dict</b>, with the header line as the keys: <code>row[\"host\"]</code>. "
                "If the file has no header, name the columns yourself: <code>csv.DictReader(f, fieldnames=[\"host\", \"os\"])</code>.</li></ul>"
                "<p>Open the file with <code>newline=\"\"</code>. It leaves line breaks for the csv module to deal with, as its documentation asks.</p>"
            ),
            example=(
                "import csv\n\n"
                "line = 'leaf2,Cumulus,\"rack 4, rear\"'\n"
                'print(line.split(","))\n'
                "for row in csv.reader([line]):\n"
                "    print(row)\n"
            ),
        ),
        Predict(
            id="csv-l01-predict",
            prompt="This line has three fields: a host, its OS and its location. What does the code print?",
            note=rules(
                "<code>x.split(\",\")</code> cuts the text at every comma. It knows nothing about quotes.",
                "<code>len(x)</code> counts the items in a list.",
            ),
            code="line = 'leaf2,Cumulus,\"rack 4, rear\"'\nfields = line.split(\",\")\nprint(len(fields))",
            options=["4", "3", "2"],
            answer=0,
            holds={"fields": "a list of the pieces of text that split() made"},
        ),
        TapFill(
            id="csv-l01-tap",
            prompt="Fill the blanks so it prints the OS of each device: SONiC, Cumulus, SONiC. The header line shouldn't be printed.",
            note=rules(
                "<code>csv.reader(f)</code> gives every line as a list, the header line included. You pick a field by position: <code>row[0]</code>.",
                "<code>csv.DictReader(f)</code> uses the header line for the keys, then gives each later line as a dict. You pick a field by its key.",
            ),
            setup=DEVICES_SETUP,
            given=DEVICES_GIVEN,
            code='import csv\nwith open("devices.csv", newline="") as f:\n    for row in csv.{0}(f):\n        print(row[{1}])',
            tokens=["DictReader", "reader", '"os"', "1"],
            answer=["DictReader", '"os"'],
        ),
        AnotherWay(
            id="csv-l01-another",
            prompt="Different ways to collect every location. Which ones give the same places?",
            note=rules(
                "<code>csv.DictReader</code> uses the header line for the keys, so it never gives it to you as a row.",
                "<code>next(rows)</code> takes one row from a reader. The loop after it carries on from the second.",
                "<code>f.readlines()[1:]</code> is a list of every line except the first.",
            ),
            setup=DEVICES_SETUP,
            given=DEVICES_GIVEN,
            target="places",
            reference=(
                'import csv\nplaces = []\nwith open("devices.csv", newline="") as f:\n'
                '    for row in csv.DictReader(f):\n        places.append(row["location"])'
            ),
            variants=[
                Variant(
                    code=(
                        'import csv\nplaces = []\nwith open("devices.csv", newline="") as f:\n    rows = csv.reader(f)\n    next(rows)\n'
                        "    for row in rows:\n        places.append(row[2])"
                    ),
                    same=True,
                    why="Same result. You skip the header yourself, and row[2] breaks if someone adds a column before it.",
                ),
                Variant(
                    code=(
                        'places = []\nwith open("devices.csv") as f:\n    for line in f.readlines()[1:]:\n'
                        '        places.append(line.strip().split(",")[2])'
                    ),
                    same=False,
                    why="leaf2 comes out as \"rack 4 with a stray quote, because split cut the field at its own comma.",
                ),
            ],
            when_to_use=(
                "DictReader when the file has a header: the code says which column it means. csv.reader when there's no header, or when you'll write "
                "the rows straight back. split(\",\") only for a quick look at a file you know has no quotes."
            ),
        ),
        Code(
            id="csv-l01-code",
            prompt=(
                "Go through <code>devices.csv</code>, shown below, and fill in two things. <code>sonic</code>: a list of the host names whose OS is SONiC. "
                "<code>location</code>: a dict with each host name as the key and its location as the value. "
                "The results should be <code>[\"leaf1\", \"spine1\"]</code> and "
                "<code>{\"leaf1\": \"rack 4\", \"leaf2\": \"rack 4, rear\", \"spine1\": \"rack 9\"}</code>."
            ),
            note=rules(
                "<code>csv.DictReader(f)</code> gives one dict per row. Its keys are the words in the header line: <code>row[\"host\"]</code>.",
                "<code>d[key] = value</code> stores a value in a dict. <code>x.append(y)</code> adds y to a list.",
            ),
            setup=DEVICES_SETUP,
            given=DEVICES_GIVEN,
            starter=STARTER,
            solution=STARTER.replace(
                "        pass  # your code here\n",
                '        location[row["host"]] = row["location"]\n        if row["os"] == "SONiC":\n            sonic.append(row["host"])\n',
            ),
            checks=(
                'check("sonic", sonic, ["leaf1", "spine1"])\n'
                'check("location", location, {"leaf1": "rack 4", "leaf2": "rack 4, rear", "spine1": "rack 9"})\n'
            ),
            hints=[
                "Replace pass with two jobs: store this row's location, then check this row's OS.",
                "location[row[\"host\"]] = row[\"location\"] stores one entry.",
                "if row[\"os\"] == \"SONiC\": sonic.append(row[\"host\"])",
            ],
            alternatives=[
                'import csv\n\nwith open("devices.csv", newline="") as f:\n    rows = list(csv.DictReader(f))\n\n'
                'sonic = [row["host"] for row in rows if row["os"] == "SONiC"]\n'
                'location = {row["host"]: row["location"] for row in rows}\n\nprint(sonic)\nprint(location)\n',
            ],
        ),
    ],
)
