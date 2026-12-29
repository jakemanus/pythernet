"""Arguments: tell a script what to do from the command line."""
from course.args.l01_argv import LESSON as L01
from course.args.l02_argparse import LESSON as L02
from course.args.l03_actions import LESSON as L03
from course.args.labs import LABS
from course.args.quiz import QUIZ
from pfpp.schema import Unit

ARGS = Unit(id="args", title="Command-line arguments", host="cli-01", lessons=[L01, L02, L03], labs=LABS, quiz=QUIZ)
