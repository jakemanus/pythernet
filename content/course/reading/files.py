"""The script and file this unit reads: a small optics report somebody else wrote."""
from course.csvfiles.files import on_disk

OPTICS = """port,vendor,temp,rx
Et1,Finisar,41.5,-2.1
Et2,Innolight,73.0,-3.4
Et3,Finisar,38.4,-14.8
Et4,Innolight,71.5,-2.9
"""
OPTICS_SETUP = on_disk("optics.csv", OPTICS)
OPTICS_GIVEN = {"optics.csv": OPTICS}

READ = '''import csv


def read_optics(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))
'''

REPORT = '''import csv

LIMIT = 70


def read_optics(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def too_hot(optic):
    return float(optic["temp"]) > LIMIT


def main():
    for optic in read_optics("optics.csv"):
        if too_hot(optic):
            print(optic["port"], optic["temp"])


if __name__ == "__main__":
    main()
'''

FIND = READ + '''

def find(port):
    for optic in read_optics("optics.csv"):
        if optic["port"] == port:
            return optic
    return None
'''

LIST = '''optics = [
    {"port": "Et1", "vendor": "Finisar", "temp": 41},
    {"port": "Et2", "vendor": "Innolight", "temp": 73},
    {"port": "Et3", "vendor": "Finisar", "temp": 38},
    {"port": "Et4", "vendor": "Innolight", "temp": 71},
]
'''

SAVE = '''

def save_optics(path, optics):
    fields = ["port", "vendor", "temp", "rx"]
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fields)
        writer.writeheader()
        writer.writerows(optics)
'''

ASKED = "that's what this question asks"
