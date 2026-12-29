"""Arguments lesson 3: one script, several actions."""
from course.args.typed import TYPE, typed
from pfpp.schema import AnotherWay, Choose, Code, Explain, Lesson, Reorder, Variant
from pfpp.text import rules

HEAD = '''import argparse

state = {"leaf1": "active", "leaf2": "drained"}


def show(name):
    print(name, "is", state[name])


def drain(name):
    state[name] = "drained"
    show(name)

'''
MAIN = '''
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["show", "drain"])
    parser.add_argument("device")
    args = parser.parse_args()
    if args.action == "show":
        show(args.device)
    elif args.action == "drain":
        drain(args.device)


if __name__ == "__main__":
    main()
'''
TOOL = HEAD + MAIN

LESSON = Lesson(
    id="args-l03",
    title="One script, several actions",
    minutes=9,
    steps=[
        Explain(
            id="args-l03-explain",
            body=(
                "<p>Tools like <code>git</code> do many jobs from one command: <code>git add</code>, <code>git log</code>. Scripts for network work often have the same shape. The first word says <b>what to do</b>, and the rest says <b>to what</b>:</p>"
                "<p><code>python fleet.py show leaf1</code><br><code>python fleet.py drain leaf1</code></p>"
                "<p>Such a script has three layers, and once you see them you can find your way around a long one:</p>"
                "<ul><li><b>One function for each job.</b> They take plain values and know nothing about the command line.</li>"
                "<li><b>The parser</b>, which says what may be typed. <code>choices=[...]</code> lists the allowed words, and anything else gets a clear error.</li>"
                "<li><b>The switchboard</b>: a chain of <code>if</code> lines that picks the function to call.</li></ul>"
                "<p>So to find out what <code>drain</code> does, don't read the whole file. Go to the switchboard, see which function it calls, and read that one.</p>"
                "<p>This one was started with <code>python fleet.py drain leaf1</code>:</p>"
            ),
            setup=typed("python fleet.py drain leaf1")[0],
            example=TOOL,
        ),
        Choose(
            id="args-l03-choose",
            prompt="You're asked to add an action called restore. Which parts of this script have to change?",
            note=rules("<code>choices=[...]</code> lists the words that may be typed. argparse refuses any other.", "The <code>if</code> and <code>elif</code> lines in <code>main</code> pick the function that runs."),
            setup=typed("python fleet.py show leaf2")[0],
            given=typed("python fleet.py show leaf2")[1],
            holds={"name": "text, a device's name"},
            code=TOOL,
            options=["Only the choices list", "A new function and the choices list", "A new function, the choices list and the if chain"],
            answer=2,
            why="Each layer needs its piece: the function does the work, choices lets the word through, and the if chain connects the two. Leave out the last one and the script says nothing at all.",
        ),
        Reorder(
            id="args-l03-reorder",
            prompt="Put the lines in order. The line you typed should make it print: up leaf1.",
            note=rules("Make the parser, say what may be typed, then read it. Only after that does <code>args</code> exist.", "Arguments without dashes are taken in the order you add them: the first word typed goes to the first one."),
            setup=typed("python ports.py up leaf1")[0],
            given=typed("python ports.py up leaf1")[1],
            lines=["import argparse", "parser = argparse.ArgumentParser()", 'parser.add_argument("action", choices=["up", "down"])', 'parser.add_argument("device")', "args = parser.parse_args()", "print(args.action, args.device)"],
        ),
        AnotherWay(
            id="args-l03-another",
            prompt="Which of these leave the same value in result as the first one?",
            note=rules("A function's name <b>without</b> brackets is the function itself, so it can be stored in a dict. Brackets after it call it.", "<code>jobs[action]</code> looks up the function, and <code>(...)</code> after that runs it."),
            setup='action = "drain"\n\n\ndef drain(name):\n    return name + " drained"\n\n\ndef restore(name):\n    return name + " active"\n',
            given={"Already in the script": 'action = "drain"\n\n\ndef drain(name):\n    return name + " drained"\n\n\ndef restore(name):\n    return name + " active"\n'},
            holds={"jobs": "a dict that links each word to its function"},
            target="result",
            reference='if action == "drain":\n    result = drain("leaf1")\nelif action == "restore":\n    result = restore("leaf1")',
            variants=[
                Variant('jobs = {"drain": drain, "restore": restore}\nresult = jobs[action]("leaf1")', True, "The dict links each word to its function. You'll see this in place of a long if chain."),
                Variant('jobs = {"drain": drain, "restore": restore}\nresult = jobs[action]', False, "Without the brackets the function is never called, so result is the function itself."),
            ],
            when_to_use="An if chain is easy to follow with two or three actions. With more, the dict keeps them on one line each.",
        ),
        Code(
            id="args-l03-code",
            prompt=(
                "<p>Add the action <code>restore</code> to this script. <code>python fleet.py restore leaf2</code> sets the state back to <code>active</code> and prints <code>leaf2 is active</code>. The two actions that are there must keep working.</p>"
            ),
            note=rules("Follow the three layers: a function that does the job, the word in <code>choices</code>, and a line in the <code>if</code> chain.", "<code>state[name] = x</code> stores x under that name in the dict."),
            setup=typed("python fleet.py show leaf2")[0],
            given=typed("python fleet.py show leaf2")[1],
            starter=TOOL,
            solution=HEAD + '''
def restore(name):
    state[name] = "active"
    show(name)

''' + MAIN.replace('"show", "drain"]', '"show", "drain", "restore"]').replace('        drain(args.device)\n', '        drain(args.device)\n    elif args.action == "restore":\n        restore(args.device)\n'),
            checks=TYPE + '''check("restore leaf2", _type("restore leaf2"), "leaf2 is active")
check("drain leaf1", _type("drain leaf1"), "leaf1 is drained")
check("show leaf1, which is still drained", _type("show leaf1"), "leaf1 is drained")
check("restore leaf1", _type("restore leaf1"), "leaf1 is active")
check("an action that doesn't exist", _type("explode leaf1"), "stopped with exit code 2")
''',
            hints=["restore is almost the same function as drain. Copy it and change the name and the word it stores.", "Then add \"restore\" to choices, and an elif args.action == \"restore\": that calls restore(args.device)."],
        ),
    ],
)
