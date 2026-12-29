"""CSV files: read one, find a row, add a row, delete or change a row, and what each way costs."""
from course.csvfiles.l01_read import LESSON as L01
from course.csvfiles.l02_find import LESSON as L02
from course.csvfiles.l03_add import LESSON as L03
from course.csvfiles.l04_delete import LESSON as L04
from course.csvfiles.l05_safely import LESSON as L05
from course.csvfiles.labs import LABS
from course.csvfiles.quiz import QUIZ
from pfpp.schema import Unit

CSVFILES = Unit(id="csvfiles", title="CSV files", host="files-01", lessons=[L01, L02, L03, L04, L05], labs=LABS, quiz=QUIZ)
