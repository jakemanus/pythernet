"""What each name holds and what each piece of code does, on small questions."""
from pfpp.holds import question_names
from pfpp.pieces import pieces
from pfpp.schema import Code, Predict, SpotBug, TapFill
from pfpp.shellwords import shell_pieces


def rows(step):
    return {r["name"]: r for r in question_names(step)[1]}


def predict(code, options, **kw):
    return Predict(id="x-1", prompt="What does this print?", note="n", code=code, options=options, answer=0, **kw)


def test_says_what_kind_of_thing_a_name_is_and_what_it_holds():
    got = rows(predict('parts = "Et1 up".split()\nn = 3\nprint(parts[n - 2])', ["up", "Et1"]))
    assert (got["parts"]["what"], got["parts"]["value"]) == ("a list of 2 pieces of text", "['Et1', 'up']")
    assert got["n"]["what"] == "a number"


def test_a_name_set_before_the_code_crashes_is_still_described():
    got = rows(predict('try:\n    parts = "".split()\n    print(parts[1])\nexcept Exception as e:\n    print("oops")', ["oops", "x"]))
    assert got["parts"]["value"] == "[]"
    assert got["e"]["what"] == "the error that was caught"


def test_a_worked_out_value_that_is_the_answer_is_kept_back_but_its_kind_is_not():
    got = rows(predict('total = 2 + 3\nprint(total)', ["5", "23"]))
    assert got["total"]["what"] == "a number" and got["total"]["value"] == ""


def test_a_loop_shows_the_first_time_round_and_says_so():
    got = rows(predict('for p in ["Et1", "Et2"]:\n    print("hi")', ["hi\nhi", "hi"]))
    assert got["p"]["value"] == "'Et1'" and "first" in got["p"]["more"]


def test_blanks_are_filled_and_bugs_fixed_before_looking():
    tap = TapFill(id="x-2", prompt="Fill it in", note="n", code='x = {0}("7")\nprint(x)', tokens=["int", "str"], answer=["int"])
    bug = SpotBug(id="x-3", prompt="Tap it", note="n", code='x = "7"\ny = x + 1', bug_line=1, fixed_line="y = int(x) + 1", explanation="e")
    assert rows(tap)["x"]["what"] == "a number"
    assert rows(bug)["y"]["value"] == "8"


def test_code_steps_dont_give_away_what_the_learner_has_to_fill_in():
    step = Code(id="x-4", prompt="p", starter="n = None\n", solution="n = 42\n", checks='check("n", n, 42)\n', hints=["h"])
    assert rows(step)["n"]["what"] == "None for now" and "42" not in str(rows(step))


def test_a_name_that_never_gets_a_value_is_reported_unless_the_author_says_what_it_is():
    code = 'try:\n    a = "3" + 1\nexcept Exception:\n    print("no")'
    assert question_names(predict(code, ["no", "4"]))[2] == ["a"]
    told = predict(code, ["no", "4"], holds={"a": "never set"})
    assert question_names(told)[2] == [] and rows(told)["a"]["what"] == "never set"


def test_pieces_skip_what_the_note_covers_and_report_what_has_no_explanation():
    said, unknown = pieces(['x = "a b".split()\nprint(len(x))'], note="<code>len()</code> counts.")
    assert any(".split()" in p for p in said) and not any("len(" in p for p in said) and unknown == []
    assert pieces(["x = frobnicate(1)"], note="")[1] != []


def test_replacing_a_file_is_not_described_as_replacing_text():
    text = " ".join(pieces(['import os\nos.replace("a.tmp", "a.csv")'])[0])
    assert "os.replace(a, b)" in text and "swapped for b" not in text
    assert "swapped for b" in " ".join(pieces(['x = "a".replace("a", "b")'])[0])


def test_file_modes_say_what_happens_to_what_is_already_there():
    def said(code):
        return " ".join(pieces([code])[0])
    assert "empties" in said('f = open("a.csv", "w")')
    assert "adds to the end" in said('f = open("a.csv", "a")')
    assert "empties" not in said('f = open("a.csv")')


def test_shell_commands_options_and_symbols_are_explained_or_reported():
    said, unknown = shell_pieces(["grep -vE 'a|b' f.txt | wc -l"])
    text = " ".join(said)
    assert unknown == [] and all(x in text for x in ("grep -v", "grep -E", "means or", "a pipe", "wc -l"))
    assert not any("grep -v" in p for p in shell_pieces(["grep -v a f.txt"], note="<code>grep -v</code> flips it.")[0])
    assert shell_pieces(["grep -z x f.txt", "sed p f.txt"])[1] == ["grep -z", "sed"]


def test_shell_variables_say_what_they_hold():
    step = Predict(id="x-9", prompt="p", note="n", code='for h in leaf1 leaf2; do\n  echo "up $h"\ndone', options=["up leaf1\nup leaf2", "x"], answer=0, lang="shell")
    assert rows(step)["h"]["value"] == "leaf1" and "first" in rows(step)["h"]["more"]
