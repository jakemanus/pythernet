"""The practice shell against real bash: the same commands on the same files must print the same and end the same."""
import os
import shutil
import subprocess
import time

import pytest

from pfpp.shell import Shell, ShellError

ROUTES = "default via 10.0.0.1 dev eth0\n10.1.0.0/16 via 10.0.0.2 dev eth1\n10.2.0.0/16 via 10.0.0.2 dev eth1\n172.17.0.0/16 dev docker0 scope link\n"
LOG = "10.0.0.5 GET /a 200\n10.0.0.9 GET /b 404\n10.0.0.5 GET /c 200\n10.0.0.7 PUT /a 500\n10.0.0.5 GET /a 200\n"
CSV = "leaf1,SONiC,lon1\nleaf2,Cumulus,lon1\nleaf10,SONiC,fra1\n"


@pytest.fixture
def folder(tmp_path, monkeypatch):
    (tmp_path / "routes.txt").write_text(ROUTES)
    (tmp_path / "access.log").write_text(LOG)
    (tmp_path / "hosts.csv").write_text(CSV)
    (tmp_path / "leaf1.cfg").write_text("hostname leaf1\nntp server 10.0.0.50\n")
    (tmp_path / "leaf2.cfg").write_text("hostname leaf2\n")
    (tmp_path / "logs").mkdir()
    for name, days in (("old.log", 40), ("new.log", 0), ("notes.txt", 40)):
        p = tmp_path / "logs" / name
        p.write_text(f"{name}\n")
        os.utime(p, (time.time() - days * 86400 - 60,) * 2)
    monkeypatch.chdir(tmp_path)
    return tmp_path


def both(folder, script):
    """(ours, bash's), each as (what's on screen, exit code, files afterwards). Listing order is up to the disk, so find is sorted."""
    copy = folder.parent / "real"
    if copy.exists():
        shutil.rmtree(copy)
    shutil.copytree(folder, copy)
    sh = Shell()
    ours = sh.run(script)
    env = {**os.environ, "LC_ALL": "C", "PATH": "/usr/bin:/bin"}
    real = subprocess.run(["bash", "-c", script], cwd=copy, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    files = lambda top: {str(p.relative_to(top)): p.read_text() for p in sorted(top.rglob("*")) if p.is_file()}
    order = (lambda t: sorted(t.splitlines())) if script.startswith("find") else (lambda t: t)
    return (order(ours), sh.status, files(folder)), (order(real.stdout), real.returncode, files(copy))


SCRIPTS = r"""
cat routes.txt
grep default routes.txt
grep -v default routes.txt | wc -l
grep -v 'default|docker0' routes.txt | wc -l
grep -vE 'default|docker0' routes.txt | wc -l
grep -v 'default\|docker0' routes.txt
grep -v -e default -e docker0 routes.txt
grep -c eth1 routes.txt
grep -n 'eth[01]' routes.txt
grep -oE '[0-9]+\.[0-9]+' routes.txt
grep -E '^10\.' routes.txt
grep '^10.*eth1$' routes.txt
grep -E '[[:digit:]]{3}' routes.txt
grep -i DEFAULT routes.txt; echo $?
grep nothing routes.txt; echo $?
grep -q default routes.txt && echo yes || echo no
grep -L ntp *.cfg
grep -l ntp *.cfg
grep hostname *.cfg
grep -h hostname *.cfg
grep -c hostname *.cfg
grep -w eth routes.txt; echo $?
grep -F '10.1' routes.txt
grep x nofile; echo $?
awk '{print $1}' access.log | sort | uniq | wc -l
awk '{print $1}' access.log | sort | uniq -c | sort -rn
awk '{print $1}' access.log | uniq -c
awk '{print $1, $4}' access.log
awk '{print $1 $4}' access.log
awk '{print $NF}' access.log
awk '$4 == 200 {print $3}' access.log
awk '$4 != "200"' access.log
awk '$4 >= 400 && $2 == "GET" {print $1}' access.log
awk '/PUT/ {print $1 " wrote " $3}' access.log
awk '!/GET/' access.log
awk -F, '{print $2}' hosts.csv
awk -F, '$3 == "lon1" {print $1}' hosts.csv
awk 'NR > 1 {print NR, NF}' access.log
awk '{n += $4} END {print n, n / NR}' access.log
awk '$4 == 200 {n++} END {print n}' access.log
awk '{c[$1]++} END {for (ip in c) print ip, c[ip]}' access.log | sort
awk '{ if ($4 > 300) print $3; else print "ok" }' access.log
awk '$1 ~ /5$/ {print length($3), toupper($2), substr($1, 1, 4)}' access.log
awk '{print $9}' access.log
sort access.log
sort -u access.log
sort -k4 access.log
sort -k4,4n -k3,3r access.log
sort -t, -k2 hosts.csv
sort -rn -k4 access.log
printf '10\n9\n100\n' | sort
printf '10\n9\n100\n' | sort -n
printf 'b\na\nb\n' | uniq
printf 'a\na\nb\n' | uniq -d
printf 'leaf10\nleaf2\n' | sort -V
wc -l routes.txt
wc routes.txt
wc -l *.cfg
wc -w < routes.txt
cat routes.txt | wc
head -n 2 access.log
head -2 access.log | tail -n 1
tail -n +4 access.log
tail -1 access.log
cut -d, -f1 hosts.csv
cut -d, -f1,3 hosts.csv
cut -d' ' -f2- access.log
cut -c1-4 hosts.csv
tr 'a-z' 'A-Z' < hosts.csv
tr ',' ' ' < hosts.csv
echo a:b | tr -d ':'
seq 1 3 | while read n; do sleep 0; echo "n=$n"; done
while read -r ip verb rest; do echo "$ip $rest"; done < access.log
for f in *.cfg; do echo "$f"; done
for n in 1 2 3; do echo $n; done | wc -l
for h in leaf1 leaf2; do if grep -q ntp $h.cfg; then echo "$h ok"; else echo "$h missing"; fi; done
n=5; echo "$n" '$n' $((n + 2))
n=$(grep -c eth1 routes.txt); echo "eth1: $n"
if [ $(wc -l < routes.txt) -gt 3 ]; then echo big; fi
[ -f routes.txt ] && echo there
[ -f nope ] || echo missing
[ "a" = "b" ]; echo $?
false; echo $?
true && false || echo rescued
nosuchfile=1; cat nope; echo "still here"
echo one > out.txt; echo two >> out.txt; cat out.txt
echo one > out.txt; echo two > out.txt; cat out.txt
grep x nofile 2>/dev/null; echo $?
cat nofile routes.txt 2>/dev/null | wc -l
cp routes.txt routes.bak && ls
mv leaf1.cfg renamed.cfg; ls *.cfg
rm nofile; echo $?
rm -f nofile; echo $?
sort hosts.csv > hosts.csv; wc -l hosts.csv
find logs -type f
find logs -name '*.log'
find logs -type f -mtime +30
find logs -type f -mtime -1
find . -type d
find logs -type f -mtime +30 -exec rm -f {} \;
find logs -name '*.log' -exec grep -l new {} +
find logs -name '*.log' -mtime +30 -delete
awk "{print $1}" access.log
echo "two  spaces" two  spaces
f="routes.txt"; cat $f | head -1
exit 3; echo never
! grep -q ntp leaf2.cfg && echo "leaf2 has no ntp"
echo a | grep b | wc -l; echo $?
until [ -f done.txt ]; do touch done.txt; done; ls done.txt
""".strip().splitlines()


@pytest.mark.parametrize("script", SCRIPTS)
def test_does_what_bash_does(folder, script):
    ours, real = both(folder, script)
    assert ours == real


def test_says_plainly_what_it_does_not_have(folder):
    for script in ("sed -n 1p routes.txt", "grep -P x routes.txt", "awk '{printf $1}' routes.txt", "sort --parallel routes.txt"):
        sh = Shell()
        out = sh.run(script)
        assert "practice shell" in out and sh.status != 0, script


def test_a_script_it_cannot_read_says_where():
    for script, line in (("echo ok\necho 'open", 2), ("for x in 1 2\necho $x", 2), ("echo |", 1), ("if true; then echo a", 1)):
        with pytest.raises(ShellError) as e:
            Shell().run(script)
        assert e.value.line == line, script


def test_a_loop_that_never_ends_is_stopped():
    with pytest.raises(ShellError, match="never ends"):
        Shell().run("while true; do echo x; done")


def test_ports_come_from_the_question():
    sh = Shell(open_ports=[("leaf1", 22)])
    assert sh.run("nc -z leaf1 22 && echo open; nc -z leaf1 23 || echo closed") == "open\nclosed\n"
    rows = [("tcp", "0.0.0.0:443", "0.0.0.0:*", "LISTEN"), ("udp", "0.0.0.0:123", "0.0.0.0:*", "LISTEN"), ("tcp", "10.0.0.5:22", "10.0.0.9:50112", "ESTABLISHED")]
    assert "https" in Shell(listening=rows).run("netstat -tl | grep https")
    assert Shell(listening=rows).run("netstat -tln | grep -c 443") == "1\n"
    assert "ntp" not in Shell(listening=rows).run("netstat -tl")


def test_the_date_can_name_a_file(folder):
    assert Shell().run('cp routes.txt "routes.$(date +%F)"; ls routes.2*').startswith("routes.20")
