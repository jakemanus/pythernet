"""The files this unit's lessons work on.

Unlike a lab, a lesson step has no files of its own. Its setup writes one instead: every run starts in a new empty
folder, both in the app and in the validator, so learner code really does append to it, empty it and replace it.
"""


def on_disk(name, text):
    """Setup code that puts a file in the folder the learner's code runs in. Show the text with given={name: text}."""
    return f"import pathlib\npathlib.Path({name!r}).write_text({text!r})\n"


DEVICES = """host,os,location
leaf1,SONiC,rack 4
leaf2,Cumulus,"rack 4, rear"
spine1,SONiC,rack 9
"""
DEVICES_SETUP = on_disk("devices.csv", DEVICES)
DEVICES_GIVEN = {"devices.csv": DEVICES}

SUBNETS = """cidr,name,site
10.10.0.0/21,fabric,lon1
10.10.0.0/23,rack1,lon1
10.10.2.0/23,rack2,lon1
10.20.0.0/21,fabric,fra1
10.20.0.0/23,rack1,fra1
"""
SUBNETS_SETUP = on_disk("subnets.csv", SUBNETS)
SUBNETS_GIVEN = {"subnets.csv": SUBNETS}

# For checks: the file as it is now, as rows. Doesn't mind which line endings the learner wrote.
READ_BACK = '''import csv, os, pathlib
def _rows():
    return list(csv.reader(pathlib.Path("subnets.csv").read_text().splitlines()))
'''
