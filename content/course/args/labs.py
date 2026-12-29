"""Arguments boss lab: turn functions into a command-line tool."""
from course.args.typed import TYPE
from pfpp.schema import Lab

FLEET = """name,site,state
leaf1,lon1,active
leaf2,lon1,drained
leaf3,fra1,active
spine1,fra1,active
"""

HEAD = '''import argparse
import csv
import sys

FILE = "fleet.csv"


def load():
    with open(FILE, newline="") as f:
        return list(csv.DictReader(f))


def save(fleet):
    with open(FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, ["name", "site", "state"])
        writer.writeheader()
        writer.writerows(fleet)


def set_state(name, state):
    """Change one device's state in the file. True if the device is there."""
    fleet = load()
    for device in fleet:
        if device["name"] == name:
            device["state"] = state
            save(fleet)
            return True
    return False


'''

LABS = [
    Lab(
        id="lab-args-fleet",
        title="Build a command-line tool",
        prompt="""<p>The functions that read and change <code>fleet.csv</code> are written. Nobody can use them without editing the script, so give it a command line. Write <code>main()</code> so all of these work:</p>
<ul><li><code>python fleet.py list</code> prints every device, one on each line, like <code>leaf1 lon1 active</code>.</li>
<li><code>python fleet.py list --site fra1</code> prints only the devices at that site.</li>
<li><code>python fleet.py drain leaf1</code> sets leaf1 to <code>drained</code> in the file and prints <code>leaf1 drained</code>.</li>
<li><code>python fleet.py drain leaf1 --dry-run</code> prints <code>would drain leaf1</code> and leaves the file alone.</li>
<li><code>python fleet.py drain leaf9</code> prints <code>no such device: leaf9</code> and stops with exit code <b>1</b>.</li></ul>
<p>Any other action stops with a usage message, which argparse does for you.</p>
<p><code>list</code> has no device after it and <code>drain</code> does, so the device has to be allowed to be missing. <code>nargs="?"</code> on an argument means "one or none": it's <code>None</code> when nothing was typed. If someone types <code>drain</code> with no device, call <code>parser.error("drain needs a device")</code>, which prints that and stops with exit code 2.</p>
<p>Each check starts your <code>main()</code> as if that line had been typed. The Printed box shows what happens for <code>list</code>.</p>""",
        files={"fleet.csv": FLEET},
        starter=HEAD + '''def main():
    parser = argparse.ArgumentParser()
    # say what may be typed

    args = parser.parse_args()
    # call the right function


sys.argv = ["fleet.py", "list"]  # as if you typed: python fleet.py list
if __name__ == "__main__":
    main()
''',
        solution=HEAD + '''def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["list", "drain"])
    parser.add_argument("device", nargs="?")
    parser.add_argument("--site")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.action == "list":
        for device in load():
            if args.site is None or device["site"] == args.site:
                print(device["name"], device["site"], device["state"])
        return

    if args.device is None:
        parser.error("drain needs a device")
    if args.dry_run:
        print("would drain", args.device)
    elif set_state(args.device, "drained"):
        print(args.device, "drained")
    else:
        print("no such device:", args.device)
        sys.exit(1)


sys.argv = ["fleet.py", "list"]  # as if you typed: python fleet.py list
if __name__ == "__main__":
    main()
''',
        checks=TYPE.replace("drain.py", "fleet.py") + '''def _states():
    return " ".join(d["name"] + "=" + d["state"] for d in load())
check("fleet.py list", _type("list").splitlines(), ["leaf1 lon1 active", "leaf2 lon1 drained", "leaf3 fra1 active", "spine1 fra1 active"])
check("fleet.py list --site fra1", _type("list --site fra1").splitlines(), ["leaf3 fra1 active", "spine1 fra1 active"])
check("fleet.py drain leaf1 --dry-run", _type("drain leaf1 --dry-run"), "would drain leaf1")
check("the file after the dry run", _states(), "leaf1=active leaf2=drained leaf3=active spine1=active")
check("fleet.py drain leaf1", _type("drain leaf1"), "leaf1 drained")
check("the file after draining leaf1", _states(), "leaf1=drained leaf2=drained leaf3=active spine1=active")
check("fleet.py drain leaf9", _type("drain leaf9"), "stopped with exit code 1")
check("fleet.py drain, with no device", _type("drain"), "stopped with exit code 2")
check("fleet.py explode leaf1", _type("explode leaf1"), "stopped with exit code 2")
''',
        hints=[
            "Four <code>add_argument</code> lines: <code>\"action\"</code> with <code>choices=[\"list\", \"drain\"]</code>, <code>\"device\"</code> with <code>nargs=\"?\"</code>, <code>\"--site\"</code>, and <code>\"--dry-run\"</code> with <code>action=\"store_true\"</code>.",
            "For <code>list</code>, loop over <code>load()</code> and print a device when <code>args.site is None</code> or the site matches. Then <code>return</code>, so the drain part doesn't run.",
            "For <code>drain</code>, deal with the missing device first, then the dry run. <code>set_state</code> gives back True or False, which tells you whether to print <code>drained</code> or stop with <code>sys.exit(1)</code>.",
        ],
        holds={"args": "an object with what was typed, one value per argument", "state": "text, such as 'drained'", "name": "text, a device's name"},
    ),
]
