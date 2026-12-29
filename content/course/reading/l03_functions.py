"""Reading lesson 3: what a function takes, gives back and changes."""
from course.reading.files import FIND, OPTICS_GIVEN, OPTICS_SETUP
from pfpp.schema import AnotherWay, Choose, Code, Explain, Lesson, Predict, SpotBug, Variant
from pfpp.text import rules

LESSON = Lesson(
    id="read-l03",
    title="What does each function give back?",
    minutes=9,
    steps=[
        Explain(
            id="read-l03-explain",
            body=(
                "<p>To explain a function you need three things, and none of them is a line by line tour:</p>"
                "<ul><li><b>What goes in?</b> The names in the brackets after <code>def</code>.</li>"
                "<li><b>What comes back?</b> Find every <code>return</code>. There may be several, and each one ends the function on the spot.</li>"
                "<li><b>What does it change?</b> Does it print, write a file or alter a device? That happens whether or not anything comes back.</li></ul>"
                "<p><code>print</code> and <code>return</code> are different jobs. <code>print</code> shows something to a person. <code>return</code> hands a value to the code that called.</p>"
                "<p>A function that ends without a <code>return</code> gives back <code>None</code>. So does a bare <code>return</code>.</p>"
            ),
            example='def show(port):\n    print("showing", port)\n\n\ndef label(port):\n    return "port " + port\n\n\na = show("Et1")\nb = label("Et1")\nprint(a)\nprint(b)\n',
        ),
        Choose(
            id="read-l03-none",
            prompt="What does find(\"Et9\") give back? There is no Et9 in the file.",
            note=rules("A <code>return</code> inside a loop ends the whole function as soon as it's reached.", "If the loop runs out, Python carries on with the line after it."),
            setup=OPTICS_SETUP,
            given=OPTICS_GIVEN,
            code=FIND + '\n\nprint(find("Et1")["vendor"])\n',
            options=["None, because no row matched and the loop ran out", "An empty dict", "It stops with an error"],
            answer=0,
            why="No row matches, so the return inside the loop is never reached. The loop ends and the last line returns None. Whoever calls find() has to be ready for that.",
        ),
        Predict(
            id="read-l03-predict",
            prompt="What does this print?",
            note=rules("<code>return</code> ends the function straight away.", "A function that ends without <code>return</code> gives back <code>None</code>."),
            code='def check(temp):\n    if temp > 70:\n        return "hot"\n    print("fine")\n\n\nprint(check(73))\nprint(check(41))\n',
            options=["hot\nfine", "hot\nfine\nNone", "hot\nfine\nfine"],
            answer=1,
        ),
        SpotBug(
            id="read-l03-bug",
            prompt="This should print the vendor, or \"not found\" when the port isn't in the file. For Et9 it stops with: 'NoneType' object is not subscriptable. Tap the broken line.",
            note=rules("<code>find(port)</code> gives back a dict, or <code>None</code> when nothing matches.", "<code>None[\"vendor\"]</code> is an error: there's nothing to look in. <code>if optic:</code> is true for a dict with something in it and false for None.", "<code>A if test else B</code> gives A when the test is true, and B when it isn't."),
            setup=OPTICS_SETUP,
            given=OPTICS_GIVEN,
            holds={"optic": "a dict for one row, or None when find() has no match"},
            code=FIND + '\n\noptic = find("Et9")\nprint(optic["vendor"])\n',
            bug_line=16,
            fixed_line='print(optic["vendor"] if optic else "not found")',
            explanation="find() is allowed to give back None, so the code that calls it has to check before it looks inside.",
        ),
        AnotherWay(
            id="read-l03-another",
            prompt="Which of these leave the same value in state as the first one?",
            note=rules("<code>return</code> hands a value back. <code>print</code> only shows it.", "Once a <code>return</code> has run, the rest of the function is skipped, so an <code>else</code> after it isn't needed."),
            setup="temp = 73\n",
            target="state",
            reference='def judge(t):\n    if t > 70:\n        return "hot"\n    else:\n        return "ok"\n\n\nstate = judge(temp)',
            variants=[
                Variant('def judge(t):\n    if t > 70:\n        return "hot"\n    return "ok"\n\n\nstate = judge(temp)', True, "The last line is only reached when the test was false, so it does the job of the else."),
                Variant('def judge(t):\n    if t > 70:\n        print("hot")\n    else:\n        print("ok")\n\n\nstate = judge(temp)', False, "This shows hot on screen but gives nothing back, so state is None."),
            ],
            when_to_use="You'll see the early return everywhere: it deals with the special case first and keeps the rest flat.",
        ),
        Code(
            id="read-l03-code",
            prompt=(
                "<p>Use the <code>find</code> that's already there. Write <code>vendor_of(port)</code> so it gives back the vendor of that port as text, or <code>\"unknown\"</code> when the port isn't in the file.</p>"
                "<p>Give the value back rather than printing it.</p>"
            ),
            note=rules("<code>find(port)</code> gives back a dict with the key <code>vendor</code>, or <code>None</code>.", "<code>if x is None:</code> asks whether x is None."),
            setup=OPTICS_SETUP,
            given=OPTICS_GIVEN,
            starter=FIND + '\n\ndef vendor_of(port):\n    # your code here\n    return ""\n\n\nprint(vendor_of("Et2"))\nprint(vendor_of("Et9"))\n',
            solution=FIND + '\n\ndef vendor_of(port):\n    optic = find(port)\n    if optic is None:\n        return "unknown"\n    return optic["vendor"]\n\n\nprint(vendor_of("Et2"))\nprint(vendor_of("Et9"))\n',
            alternatives=[FIND + '\n\ndef vendor_of(port):\n    optic = find(port)\n    return optic["vendor"] if optic else "unknown"\n\n\nprint(vendor_of("Et2"))\nprint(vendor_of("Et9"))\n'],
            checks='''check("a port in the file", vendor_of("Et2"), "Innolight")
check("another one", vendor_of("Et3"), "Finisar")
check("a port that isn't there", vendor_of("Et9"), "unknown")
''',
            hints=["Keep what find gives you: optic = find(port). Deal with None first.", "If optic is None, return \"unknown\". After that you know it's a dict, so return optic[\"vendor\"]."],
        ),
    ],
)
