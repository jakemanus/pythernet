"""CSV files lesson 5: big files and safe rewrites. Stream to a temporary file, then os.replace."""
from course.csvfiles.files import READ_BACK, SUBNETS_GIVEN, SUBNETS_SETUP
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, Variant
from pfpp.text import rules

STARTER = '''import csv
import os


def set_cidr(name, site, cidr):
    with open("subnets.csv", newline="") as old, open("subnets.tmp", "w", newline="") as new:
        writer = csv.writer(new)
        for row in csv.reader(old):
            # change the row if it's the one
            writer.writerow(row)
    # swap the files


set_cidr("rack2", "lon1", "10.10.4.0/22")
with open("subnets.csv") as f:
    print(f.read())
'''
SOLUTION = STARTER.replace(
    "            # change the row if it's the one\n",
    "            if row[1] == name and row[2] == site:\n                row[0] = cidr\n",
).replace("    # swap the files\n", '    os.replace("subnets.tmp", "subnets.csv")\n')

STREAM = '''import csv
import os
with open("subnets.csv", newline="") as old, open("subnets.tmp", "w", newline="") as new:
    writer = csv.writer(new)
    for row in csv.reader(old):
        if row[1:] != ["rack1", "lon1"]:
            writer.writerow(row)
os.replace("subnets.tmp", "subnets.csv")
'''
COUNT = 'with open("subnets.csv") as f:\n    left = len(f.readlines())'

LESSON = Lesson(
    id="csv-l05",
    title="Big files and safe rewrites",
    minutes=10,
    steps=[
        Explain(
            id="csv-l05-explain",
            body=(
                "<p>There are three ways to take out or change a row. Each costs something different.</p>"
                "<p><b>Read it all, write it back.</b> The shortest code, and fine for a small file. It holds the whole file in memory, and from the moment "
                "<code>\"w\"</code> empties the file until the last row is written, a crash loses data.</p>"
                "<p><b>Copy row by row to a temporary file, then swap.</b> It holds one row at a time, so the size of the file doesn't matter. The original isn't touched until "
                "<code>os.replace(\"subnets.tmp\", \"subnets.csv\")</code> puts the finished copy in its place in one step. Anyone reading the file sees the old version or the new one, "
                "never half of it. It needs disk space for a second copy, in the same folder.</p>"
                "<p><b>Edit the file in place.</b> This only works when the new text is exactly as long as the old. Take a line out and everything after it still has to be rewritten, "
                "with no copy to go back to. It's rarely worth it.</p>"
                "<p>You can mix them: read a small file into a list, write the temporary file, then swap. That's a good habit for any file you'd miss.</p>"
                "<p>If you change rows all day long, or several people do at once, the data belongs in a database, which is built to change one row without rewriting the rest.</p>"
            ),
            example=(
                "import os\n\n"
                'with open("site.txt", "w") as f:\n    f.write("old")\n'
                'with open("site.tmp", "w") as f:\n    f.write("new")\n'
                'os.replace("site.tmp", "site.txt")\n\n'
                'with open("site.txt") as f:\n    print(f.read())\n'
                "print(os.listdir())\n"
            ),
        ),
        Predict(
            id="csv-l05-predict",
            prompt="The file has 6 lines. This starts to rewrite it, but hits an error after the first line. What does it print?",
            note=rules(
                "<code>\"w\"</code> empties the file when it opens.",
                "<code>int(\"oops\")</code> raises a <code>ValueError</code>. Python leaves the <code>with</code> block, which closes the file, and jumps to <code>except ValueError:</code>.",
                "<code>pass</code> means \"do nothing\". <code>f.readlines()</code> gives a list of the lines.",
            ),
            setup=SUBNETS_SETUP,
            given=SUBNETS_GIVEN,
            code=(
                'try:\n    with open("subnets.csv", "w") as f:\n        f.write("cidr,name,site\\n")\n        int("oops")\nexcept ValueError:\n    pass\n'
                'with open("subnets.csv") as f:\n    print(len(f.readlines()))'
            ),
            options=["1", "6", "0", "7"],
            answer=0,
        ),
        SpotBug(
            id="csv-l05-bug",
            prompt=(
                "This should take rack1 at lon1 out of subnets.csv and print 5, the number of lines left. "
                "Instead it stops with a FileNotFoundError, because subnets.csv is gone. Tap the broken line."
            ),
            note=rules(
                "<code>os.replace(a, b)</code> moves the file a to the name b. If there was already a file called b, it's replaced. Afterwards there's no file called a.",
                "Here <code>old</code> is the file being read and <code>new</code> is the temporary copy being written.",
                "<code>row[1:]</code> is a list of the name and the site.",
            ),
            setup=SUBNETS_SETUP,
            given=SUBNETS_GIVEN,
            code=STREAM.replace('"subnets.tmp", "subnets.csv"', '"subnets.csv", "subnets.tmp"') + 'with open("subnets.csv") as f:\n    print(len(f.readlines()))',
            bug_line=7,
            fixed_line='os.replace("subnets.tmp", "subnets.csv")',
            explanation="The arguments were the wrong way round, so the original was moved over the finished copy. Think \"put this file, in this place\".",
        ),
        AnotherWay(
            id="csv-l05-another",
            prompt="Three ways to delete rack1 at lon1. left counts the lines in the file afterwards. Which ones give the same count?",
            note=rules(
                "<code>\"w\"</code> empties a file. <code>\"r+\"</code> opens it to read <b>and</b> write, and doesn't empty it.",
                "<code>f.seek(0)</code> goes back to the start of the file. What you write then goes over what was there. Anything after that stays.",
                "<code>os.replace(a, b)</code> moves the file a into the place of b.",
            ),
            setup=SUBNETS_SETUP,
            given=SUBNETS_GIVEN,
            target="left",
            reference=(
                'import csv\nwith open("subnets.csv", newline="") as f:\n    rows = list(csv.reader(f))\nkept = [row for row in rows if row[1:] != ["rack1", "lon1"]]\n'
                'with open("subnets.csv", "w", newline="") as f:\n    csv.writer(f).writerows(kept)\n' + COUNT
            ),
            variants=[
                Variant(
                    code=STREAM + COUNT,
                    same=True,
                    why="Same file at the end. It never holds more than one row, and the original is safe until the swap.",
                ),
                Variant(
                    code=(
                        'with open("subnets.csv", "r+") as f:\n    lines = f.readlines()\n    f.seek(0)\n    for line in lines:\n'
                        '        if line.strip() != "10.10.0.0/23,rack1,lon1":\n            f.write(line)\n' + COUNT
                    ),
                    same=False,
                    why=(
                        "The kept lines are shorter than the old file, so the end of the old file is still there and the last row shows up twice. "
                        "f.truncate() after the loop would cut it off, but a crash halfway still leaves a broken file."
                    ),
                ),
            ],
            when_to_use=(
                "A small file nobody would miss: read it all and write it back. A big file, or one that matters: write a temporary copy and swap it in. "
                "In place: only if you have a reason not to use the other two."
            ),
        ),
        Code(
            id="csv-l05-code",
            prompt=(
                "Finish <code>set_cidr(name, site, cidr)</code>, which changes one row without reading the whole file in. It copies <code>subnets.csv</code> to "
                "<code>subnets.tmp</code> a row at a time. When the name <b>and</b> site match, give that row the new cidr. Every other row stays as it is. "
                "Once both files are closed, move <code>subnets.tmp</code> into the place of <code>subnets.csv</code>. "
                "After the call at the bottom, rack2's line should read <code>10.10.4.0/22,rack2,lon1</code>."
            ),
            note=rules(
                "Each row is a list: <code>row[0]</code> is the cidr, <code>row[1]</code> the name, <code>row[2]</code> the site. <code>row[0] = x</code> changes the first field.",
                "<code>os.replace(a, b)</code> moves the file a into the place of b.",
                "The files are closed once the code is no longer indented under <code>with</code>.",
            ),
            setup=SUBNETS_SETUP,
            given=SUBNETS_GIVEN,
            starter=STARTER,
            solution=SOLUTION,
            checks=READ_BACK + (
                'check("rack2 at lon1", _rows()[3], ["10.10.4.0/22", "rack2", "lon1"])\n'
                'check("lines in the file", len(_rows()), 6)\n'
                'check("files in the folder", os.listdir(), ["subnets.csv"])\n'
                'set_cidr("rack1", "fra1", "10.20.8.0/23")\n'
                'check("the cidrs after another change", [r[0] for r in _rows()], ["cidr", "10.10.0.0/21", "10.10.0.0/23", "10.10.4.0/22", "10.20.0.0/21", "10.20.8.0/23"])\n'
            ),
            hints=[
                "Two gaps to fill. Inside the loop, before writerow: an if that changes row[0]. After the with block: the swap.",
                "if row[1] == name and row[2] == site: and under it row[0] = cidr",
                "The last line of the function, level with with: os.replace(\"subnets.tmp\", \"subnets.csv\")",
            ],
        ),
    ],
)
