"""Shell: answer questions about files and devices with one line of Linux."""
from course.shell.l01_grep import LESSON as L01
from course.shell.l02_pipes import LESSON as L02
from course.shell.l03_awk import LESSON as L03
from course.shell.l04_count import LESSON as L04
from course.shell.l05_exit import LESSON as L05
from course.shell.l06_find import LESSON as L06
from course.shell.l07_change import LESSON as L07
from course.shell.labs import LABS
from course.shell.quiz import QUIZ
from pfpp.schema import Unit

SHELL = Unit(id="shell", title="Linux shell", host="sh-01", lessons=[L01, L02, L03, L04, L05, L06, L07], labs=LABS, quiz=QUIZ)
