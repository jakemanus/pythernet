"""Reading: explain a script you didn't write, then change it."""
from course.reading.l01_outside import LESSON as L01
from course.reading.l02_values import LESSON as L02
from course.reading.l03_functions import LESSON as L03
from course.reading.l04_dense import LESSON as L04
from course.reading.l05_change import LESSON as L05
from course.reading.labs import LABS
from course.reading.quiz import QUIZ
from pfpp.schema import Unit

READING = Unit(id="reading", title="Reading a script", host="repo-01", lessons=[L01, L02, L03, L04, L05], labs=LABS, quiz=QUIZ)
