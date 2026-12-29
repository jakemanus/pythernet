"""CSV files boss lab: add to and delete from a subnet file without breaking it."""
from course.csvfiles.files import READ_BACK
from pfpp.schema import Lab

SUBNETS = """10.10.0.0/20,fabric,lon1
10.10.0.0/22,rack1,lon1
10.10.0.0/24,rack1 servers,lon1
10.10.1.0/24,"rack1, mgmt",lon1
10.10.4.0/22,rack2,lon1
10.20.0.0/20,fabric,fra1
10.20.0.0/22,rack1,fra1
"""

STARTER = '''import csv
import ipaddress
import os


def inside(cidr, parent):
    """True when the network cidr sits inside the network parent."""
    return ipaddress.ip_network(cidr).subnet_of(ipaddress.ip_network(parent))


def add(cidr, name, site):
    # your code here
    return ""


def delete(name, site):
    # your code here
    return ""


print(add("10.20.4.0/22", "rack2", "fra1"))
print(delete("rack1, mgmt", "lon1"))
print(delete("rack1", "lon1"))
print(delete("rack9", "lon1"))
'''
HEAD, _, REST = STARTER.partition("def add(")
CALLS = REST[REST.index("print(add("):]

LABS = [
    Lab(
        id="lab-csv-subnets",
        title="Subnet file: add and delete",
        prompt="""<p><code>subnets.csv</code> lists the subnets of a SONiC and Cumulus fabric at two sites. Each row is <code>cidr,name,site</code>. There's <b>no header line</b>, and a name can have a comma in it. Smaller subnets sit inside bigger ones: at lon1, <code>rack1 servers</code> is inside <code>rack1</code>, which is inside <code>fabric</code>.</p>
<p><code>add(cidr, name, site)</code> puts a new row at the end of the file and returns <code>"added"</code>. If a row with that name <b>and</b> site is already there, it returns <code>"exists"</code> and changes nothing.</p>
<p><code>delete(name, site)</code> takes out the row with that name <b>and</b> site. It returns one of three texts:</p>
<ul><li><code>"deleted"</code>: the row is gone, and every other row is still there in the same order.</li>
<li><code>"not found"</code>: no row has that name and site. Change nothing.</li>
<li><code>"has children"</code>: another row's subnet sits inside this one. Change nothing.</li></ul>
<p>The four calls at the bottom should print <code>added</code>, <code>deleted</code>, <code>has children</code> and <code>not found</code>. When you're done, <code>subnets.csv</code> should be the only file in the folder, so a temporary file has to be swapped into place, not left behind.</p>
<p><code>inside(cidr, parent)</code> is written for you. <code>inside("10.10.0.0/24", "10.10.0.0/22")</code> is True. A network also counts as inside itself, so don't compare the row with itself.</p>
<p>Useful pieces: <code>csv.reader(f)</code> gives each line as a list, <code>open(name, "a", newline="")</code> adds to the end of a file, <code>csv.writer(f).writerows(rows)</code> writes a list of rows, and <code>os.replace("subnets.tmp", "subnets.csv")</code> moves a finished copy into place.</p>""",
        files={"subnets.csv": SUBNETS},
        starter=STARTER,
        solution=HEAD + '''def read_rows():
    with open("subnets.csv", newline="") as f:
        return list(csv.reader(f))


def add(cidr, name, site):
    for row in read_rows():
        if row[1:] == [name, site]:
            return "exists"
    with open("subnets.csv", "a", newline="") as f:
        csv.writer(f).writerow([cidr, name, site])
    return "added"


def delete(name, site):
    rows = read_rows()
    kept = [row for row in rows if row[1:] != [name, site]]
    if len(kept) == len(rows):
        return "not found"
    gone = [row for row in rows if row[1:] == [name, site]][0]
    for row in kept:
        if inside(row[0], gone[0]):
            return "has children"
    with open("subnets.tmp", "w", newline="") as f:
        csv.writer(f).writerows(kept)
    os.replace("subnets.tmp", "subnets.csv")
    return "deleted"


''' + CALLS,
        checks=READ_BACK + '''check("names after the four calls", [r[1] + " " + r[2] for r in _rows()], ["fabric lon1", "rack1 lon1", "rack1 servers lon1", "rack2 lon1", "fabric fra1", "rack1 fra1", "rack2 fra1"])
check("add one that exists", add("10.99.0.0/22", "rack2", "lon1"), "exists")
check("add a name with a comma", add("10.20.4.0/24", "rack2, mgmt", "fra1"), "added")
check("how it reads back", _rows()[-1], ["10.20.4.0/24", "rack2, mgmt", "fra1"])
check("delete a parent", delete("rack2", "fra1"), "has children")
check("delete its child", delete("rack2, mgmt", "fra1"), "deleted")
check("then the parent", delete("rack2", "fra1"), "deleted")
check("the other site is untouched", ["10.10.4.0/22", "rack2", "lon1"] in _rows(), True)
check("a name at the wrong site", delete("rack1 servers", "fra1"), "not found")
check("rows left", len(_rows()), 6)
check("files in the folder", sorted(os.listdir()), ["subnets.csv"])
''',
        hints=[
            "Both functions start by reading the file, so give that its own small function that returns <code>list(csv.reader(f))</code>. <code>row[1:] == [name, site]</code> tells you if a row is the one.",
            "In <code>delete</code>, build <code>kept</code>, the rows that don't match. If it's as long as the full list, nothing matched. Then see whether any kept row is <code>inside</code> the row you're deleting. Do all of this before you open anything for writing.",
            "To finish <code>delete</code>: write <code>kept</code> to <code>subnets.tmp</code> with <code>csv.writer(f).writerows(kept)</code>, then, outside the <code>with</code>, call <code>os.replace(\"subnets.tmp\", \"subnets.csv\")</code>.",
        ],
    ),
]
