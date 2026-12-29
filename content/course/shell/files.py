"""The files this unit's commands work on. Made-up output in the style of SONiC and Linux switches."""
from course.csvfiles.files import on_disk

PORTS = """Ethernet0 up 400G spine1
Ethernet4 up 400G spine2
Ethernet8 down 100G leaf1
Ethernet12 up 100G leaf2
Ethernet16 admin-down 100G none
Ethernet20 down 100G leaf3
"""
PORTS_SETUP = on_disk("ports.txt", PORTS)
PORTS_GIVEN = {"ports.txt": PORTS}

LOG = """08:01 leaf1 bgp 10.0.0.1 Down
08:02 leaf1 link Ethernet8 Down
08:02 leaf2 bgp 10.0.0.3 Down
08:03 leaf1 bgp 10.0.0.1 Up
08:05 leaf1 bgp 10.0.0.1 Down
08:06 leaf3 link Ethernet4 Down
08:07 leaf2 bgp 10.0.0.3 Up
08:09 leaf1 bgp 10.0.0.1 Down
"""
LOG_SETUP = on_disk("switch.log", LOG)
LOG_GIVEN = {"switch.log": LOG}

ERRORS = """Ethernet0 9
Ethernet4 120
Ethernet8 0
Ethernet12 31
"""
ERRORS_SETUP = on_disk("errors.txt", ERRORS)
ERRORS_GIVEN = {"errors.txt (port, errors)": ERRORS}

DEVICES = """leaf1,SONiC,rack4
leaf2,Cumulus,rack4
spine1,SONiC,rack9
"""
DEVICES_SETUP = on_disk("devices.csv", DEVICES)
DEVICES_GIVEN = {"devices.csv": DEVICES}

CONFIGS = {
    "leaf1.cfg": "hostname leaf1\nntp server 10.0.0.50\n",
    "leaf2.cfg": "hostname leaf2\n",
    "leaf3.cfg": "hostname leaf3\nntp server 10.0.0.50\n",
}
CONFIGS_SETUP = "".join(on_disk(name, text) for name, text in CONFIGS.items())

HOSTS = """leaf1 10.0.0.11
leaf2 10.0.0.12
leaf20 10.0.0.30
spine1 10.0.0.1
"""
HOSTS_SETUP = on_disk("hosts.txt", HOSTS)
HOSTS_GIVEN = {"hosts.txt": HOSTS}

AGES = {"bgp.log": 45, "link.log": 2, "ntp.log": 31, "readme.txt": 90}
LOGS_SETUP = f"""import os, pathlib, time
pathlib.Path("logs").mkdir()
for name, days in {AGES!r}.items():
    path = pathlib.Path("logs", name)
    path.write_text(name)
    os.utime(path, (time.time() - days * 86400 - 60,) * 2)
"""
LOGS_GIVEN = {"In the folder logs": "".join(f"{name:<11}changed {days} days ago\n" for name, days in AGES.items())}

START = "# your command here\n"
