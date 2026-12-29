"""Reading boss lab: take over a script, fix it and extend it."""
from pfpp.schema import Lab

FLEET = """name,site,state
leaf1,lon1,active
leaf2,lon1,drained
leaf1b,fra1,active
leaf2b,fra1,active
spine1,ams1,active
"""

STARTER = '''import csv

FILE = "fleet.csv"


def load():
    with open(FILE, newline="") as f:
        return list(csv.DictReader(f))


def save(fleet):
    with open(FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, ["name", "site", "state"])
        writer.writeheader()
        writer.writerows(fleet)


def get(fleet, name):
    for device in fleet:
        if device["name"] == name:
            return device
    return None


def busy(fleet, site):
    return any(d["site"] == site and d["state"] == "drained" for d in fleet)


def drain(name):
    fleet = load()
    device = get(fleet, name)
    if busy(fleet, device["site"]):
        return "site busy"
    device["state"] = "drained"
    save(fleet)
    return "drained"


# add restore and drained_by_site here


if __name__ == "__main__":
    print(drain("leaf1b"))
    print(drain("leaf1"))
'''

LABS = [
    Lab(
        id="lab-reading-handover",
        title="Take over a script",
        prompt="""<p>A colleague has left, and this script is yours now. It keeps track of which devices are taken out of service for maintenance (<b>drained</b>) in <code>fleet.csv</code>.</p>
<p>Read it from the outside in before you touch it: what starts it, what goes in, what comes out, and what each function gives back. Work out why it refuses to drain <code>leaf1</code>.</p>
<p><b>1. Fix it.</b> <code>drain("leaf9")</code> crashes, because there's no such device. It should return <code>"not found"</code> and change nothing.</p>
<p><b>2. Add <code>restore(name)</code></b>, the opposite of drain. It returns one of three texts:</p>
<ul><li><code>"active"</code>: the device was drained, and its state in the file is now <code>active</code>.</li>
<li><code>"already active"</code>: nothing to do, so change nothing.</li>
<li><code>"not found"</code>: no such device.</li></ul>
<p><b>3. Add <code>drained_by_site()</code></b>. It reads the file and returns a dict with <b>every</b> site and how many of its devices are drained. A site with none has 0. For the file as it starts, that's <code>{"lon1": 1, "fra1": 0, "ams1": 0}</code>.</p>
<p>Use the functions that are already there, and leave the rest of the script working as it does now.</p>
<p>Useful pieces: <code>if device is None:</code> asks whether get() found nothing. <code>counts.get(site, 0)</code> gives the count so far, or 0 the first time.</p>""",
        files={"fleet.csv": FLEET},
        starter=STARTER,
        solution=STARTER.replace('''    device = get(fleet, name)
    if busy''', '''    device = get(fleet, name)
    if device is None:
        return "not found"
    if busy''').replace("# add restore and drained_by_site here\n", '''def restore(name):
    fleet = load()
    device = get(fleet, name)
    if device is None:
        return "not found"
    if device["state"] == "active":
        return "already active"
    device["state"] = "active"
    save(fleet)
    return "active"


def drained_by_site():
    counts = {}
    for device in load():
        site = device["site"]
        counts[site] = counts.get(site, 0)
        if device["state"] == "drained":
            counts[site] += 1
    return counts
'''),
        checks='''def _states():
    return " ".join(d["name"] + "=" + d["state"] for d in load())
pathlib = __import__("pathlib")
pathlib.Path(FILE).write_text("""name,site,state
leaf1,lon1,active
leaf2,lon1,drained
leaf1b,fra1,active
leaf2b,fra1,active
spine1,ams1,active
""")
_before = _states()
check("counts at the start", drained_by_site(), {"lon1": 1, "fra1": 0, "ams1": 0})
check("drain a device that isn't there", drain("leaf9"), "not found")
check("restore a device that isn't there", restore("leaf9"), "not found")
check("restore one that's active", restore("leaf1"), "already active")
check("the file after those three", _states(), _before)
check("drain leaf1 while leaf2 is out", drain("leaf1"), "site busy")
check("restore leaf2", restore("leaf2"), "active")
check("now leaf1 can go", drain("leaf1"), "drained")
check("the file at the end", _states(), "leaf1=drained leaf2=active leaf1b=active leaf2b=active spine1=active")
check("counts at the end", drained_by_site(), {"lon1": 1, "fra1": 0, "ams1": 0})
''',
        hints=[
            "The crash is in <code>drain</code>: <code>get</code> gives back <code>None</code> for a name it doesn't know, and the next line looks inside it. Check for None between the two.",
            "<code>restore</code> has the same shape as <code>drain</code>: load, get, deal with the cases where there's nothing to do, change the state, save, return.",
            "In <code>drained_by_site</code>, loop over <code>load()</code>. For every device set <code>counts[site] = counts.get(site, 0)</code> so the site is there, then add 1 only if it's drained.",
        ],
    ),
]
