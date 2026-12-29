"""Shell boss lab: a morning check of a small fabric."""
from pfpp.schema import Lab

PORTS = """Ethernet0 up 400G spine1
Ethernet4 up 400G spine2
Ethernet8 down 100G leaf1
Ethernet12 up 100G leaf2
Ethernet16 admin-down 100G none
Ethernet20 down 100G leaf3
Ethernet24 down 100G leaf4
"""
LOG = """06:01 leaf1 bgp 10.0.0.1 Down
06:02 leaf1 link Ethernet8 Down
06:02 leaf2 bgp 10.0.0.3 Down
06:03 leaf2 bgp 10.0.0.3 Up
06:04 leaf3 link Ethernet4 Down
06:05 leaf2 bgp 10.0.0.3 Down
06:06 leaf3 link Ethernet4 Down
06:07 leaf1 link Ethernet8 Down
06:08 leaf1 link Ethernet8 Down
06:09 leaf2 bgp 10.0.0.3 Up
"""

LABS = [
    Lab(
        id="lab-shell-morning",
        title="Morning check",
        lang="shell",
        prompt="""<p>You have the port list of one switch, the night's log, and three configs. Write a short script that prints a morning report and saves a list of ports to look at.</p>
<p>It should print three lines:</p>
<ul><li><code>down: 3</code>, the number of ports whose state (column 2) is <b>exactly</b> <code>down</code>.</li>
<li><code>worst: 10.0.0.3</code>, the BGP neighbor (column 4) that went Down most often. Only count lines with both <code>bgp</code> and <code>Down</code>.</li>
<li><code>no ntp: leaf2.cfg</code>, the config file with no <code>ntp server</code> line. Print one such line for each file that has none.</li></ul>
<p>Then save the names of the ports that are down, one on each line, in <code>todo.txt</code>. Running the script again tomorrow must start that list afresh.</p>
<p>The checks run your script a second time on changed files, so it has to work the answers out.</p>
<p>Useful pieces: <code>echo "down: $(command)"</code> prints what a command found after your own words. <code>awk '$2 == "x" {print $1}'</code> picks lines by a column. The counting chain is <code>sort | uniq -c | sort -rn | head -n 1</code>, and its second column is the name.</p>""",
        files={
            "ports.txt": PORTS, "switch.log": LOG, "leaf1.cfg": "hostname leaf1\nntp server 10.0.0.50\n",
            "leaf2.cfg": "hostname leaf2\n", "leaf3.cfg": "hostname leaf3\nntp server 10.0.0.50\n",
        },
        starter='# 1. how many ports are down\necho "down: "\n\n# 2. the neighbor that went Down most\n\n# 3. configs with no ntp server\n\n# 4. save the ports that are down in todo.txt\n',
        solution='''# 1. how many ports are down
echo "down: $(awk '$2 == "down" {print $1}' ports.txt | wc -l)"

# 2. the neighbor that went Down most
worst=$(grep bgp switch.log | grep Down | awk '{print $4}' | sort | uniq -c | sort -rn | head -n 1 | awk '{print $2}')
echo "worst: $worst"

# 3. configs with no ntp server
for f in *.cfg; do
  grep -q 'ntp server' $f || echo "no ntp: $f"
done

# 4. save the ports that are down in todo.txt
awk '$2 == "down" {print $1}' ports.txt > todo.txt
''',
        checks='''import pathlib
def todo():
    p = pathlib.Path("todo.txt")
    return p.read_text().split() if p.exists() else "no such file"
lines = out.splitlines() + ["(no line)"] * 3
check("line 1", lines[0], "down: 3")
check("line 2", lines[1], "worst: 10.0.0.3")
check("line 3", lines[2], "no ntp: leaf2.cfg")
check("todo.txt", todo(), ["Ethernet8", "Ethernet20", "Ethernet24"])
pathlib.Path("ports.txt").write_text("Ethernet0 down 400G spine1\\nEthernet4 up 400G down2\\n")
pathlib.Path("switch.log").write_text("07:00 leaf9 bgp 10.0.0.9 Down\\n" * 2 + "07:01 leaf1 bgp 10.0.0.1 Down\\n" + "07:02 leaf1 bgp 10.0.0.1 Up\\n" * 4)
pathlib.Path("leaf3.cfg").write_text("hostname leaf3\\n")
check("on tomorrow's files", again(), "down: 1\\nworst: 10.0.0.9\\nno ntp: leaf2.cfg\\nno ntp: leaf3.cfg")
check("tomorrow's todo.txt", todo(), ["Ethernet0"])
''',
        hints=[
            "Do one line at a time and run the checks after each. For the first, get awk to print the down ports, pipe that to <code>wc -l</code>, then put the whole command inside <code>$( )</code> in the echo.",
            "For the worst neighbor: grep, grep, awk for column 4, then the counting chain. That leaves a line like <code>2 10.0.0.3</code>, so end with <code>awk '{print $2}'</code>.",
            "The configs are a loop: <code>for f in *.cfg; do ... done</code> with <code>grep -q 'ntp server' $f || echo ...</code> inside. For the file, use one <code>&gt;</code>, which starts afresh each time.",
        ],
    ),
]
