"""The course. Units appear on the skill map bottom to top: Access first."""
from course.access import ACCESS
from course.apis import APIS
from course.args import ARGS
from course.automation import AUTOMATION
from course.core import CORE
from course.csvfiles import CSVFILES
from course.distribution import DISTRIBUTION
from course.incidents import INCIDENTS
from course.ipaddr import IPADDR
from course.netmiko_unit import NETMIKO
from course.reading import READING
from course.recall import DRILLS
from course.rewrites import REWRITES
from course.regex import REGEX
from course.shell import SHELL
from pfpp.schema import Course

COURSE = Course(
    version=1,
    units=[
        ACCESS,
        DISTRIBUTION,
        CSVFILES,
        READING,
        SHELL,
        ARGS,
        CORE,
        AUTOMATION,
        REGEX,
        IPADDR,
        NETMIKO,
        APIS,
    ],
    drills=DRILLS,
    drills_unlock_after="access",
    rewrites=REWRITES,
    incidents=INCIDENTS,
    incidents_unlock_after="access",
)
