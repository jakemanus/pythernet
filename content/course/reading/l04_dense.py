"""Reading lesson 4: taking a dense line apart."""
from course.reading.files import LIST
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, Variant
from pfpp.text import rules

LESSON = Lesson(
    id="read-l04",
    title="Take a dense line apart",
    minutes=9,
    steps=[
        Explain(
            id="read-l04-explain",
            body=(
                "<p>Experienced people pack a loop into one line. Don't read it left to right. Start in the middle:</p>"
                "<p><code>hot = [o[\"port\"] for o in optics if o[\"temp\"] &gt; 70]</code></p>"
                "<ul><li><b>1. The for:</b> <code>for o in optics</code>. Go through optics, and call each one o.</li>"
                "<li><b>2. The if:</b> <code>if o[\"temp\"] &gt; 70</code>. Keep only these.</li>"
                "<li><b>3. The front:</b> <code>o[\"port\"]</code>. This is what goes in the new list.</li></ul>"
                "<p>So: \"the port of every optic over 70 degrees\".</p>"
                "<p>The same shape turns up inside a function's brackets:</p>"
                "<ul><li><code>any(test for o in optics)</code>: is it true for <b>at least one</b>? Gives True or False.</li>"
                "<li><code>all(test for o in optics)</code>: is it true for <b>every one</b>?</li>"
                "<li><code>sum(number for o in optics)</code>: add them up.</li></ul>"
            ),
            example=LIST + '\nprint([o["port"] for o in optics if o["temp"] > 70])\nprint(any(o["temp"] > 70 for o in optics))\nprint(all(o["temp"] > 70 for o in optics))\n',
        ),
        Predict(
            id="read-l04-predict",
            prompt="What does this print?",
            note=rules("<code>any(test for o in optics)</code> is True when the test is true for at least one item.", "<code>all(test for o in optics)</code> is True only when it's true for every item."),
            setup=LIST,
            code='print(any(o["vendor"] == "Finisar" for o in optics))\nprint(all(o["vendor"] == "Finisar" for o in optics))\n',
            options=["True\nTrue", "False\nFalse", "True\nFalse"],
            answer=2,
        ),
        Reorder(
            id="read-l04-reorder",
            prompt="Put the lines in order to build the long version of: hot = [o[\"port\"] for o in optics if o[\"temp\"] > 70]. It should print ['Et2', 'Et4'].",
            note=rules("In the one-line version, read the <code>for</code> first, then the <code>if</code>, then the front.", "<code>hot.append(x)</code> adds x to the end of the list hot."),
            setup=LIST,
            lines=["hot = []", "for o in optics:", '    if o["temp"] > 70:', '        hot.append(o["port"])', "print(hot)"],
        ),
        AnotherWay(
            id="read-l04-another",
            prompt="Which of these leave the same value in found as the first one?",
            note=rules("<code>any(...)</code> gives True or False, not the item it found.", "<code>break</code> stops a loop early.", "A list comprehension always gives a list, even with one item in it."),
            setup=LIST,
            target="found",
            reference='found = any(o["port"] == "Et3" for o in optics)',
            variants=[
                Variant('found = False\nfor o in optics:\n    if o["port"] == "Et3":\n        found = True\n        break', True, "This is any() written out: start with False, turn True at the first match, then stop."),
                Variant('found = "Et3" in [o["port"] for o in optics]', True, "It makes a list of the ports, then asks if Et3 is in it."),
                Variant('found = [o for o in optics if o["port"] == "Et3"]', False, "This gives a list with the matching dict in it, not True."),
            ],
            when_to_use="any() reads best for a yes or no question. Write the loop when you need to do more with the match.",
        ),
        Code(
            id="read-l04-code",
            prompt=(
                "<p>This line works, but nobody on your team can read it. Write <code>hot_vendors(optics)</code> so it gives the same list with a plain <code>for</code> loop: every vendor with an optic over 70, each vendor <b>once</b>, in the order they first come up.</p>"
                "<p><code>list(dict.fromkeys(o[\"vendor\"] for o in optics if o[\"temp\"] &gt; 70))</code></p>"
                "<p>For the list below that's <code>['Innolight']</code>.</p>"
            ),
            note=rules("<code>dict.fromkeys(x)</code> makes a dict with the items of x as keys. A dict can't have the same key twice, so repeats drop out.", "In a loop you can do that with <code>if x not in result:</code> before you append."),
            setup=LIST,
            starter="def hot_vendors(optics):\n    result = []\n    # your loop here\n    return result\n\n\nprint(hot_vendors(optics))\n",
            solution='def hot_vendors(optics):\n    result = []\n    for o in optics:\n        if o["temp"] > 70 and o["vendor"] not in result:\n            result.append(o["vendor"])\n    return result\n\n\nprint(hot_vendors(optics))\n',
            checks='''check("this list", hot_vendors(optics), ["Innolight"])
_more = [{"vendor": v, "temp": t} for v, t in (("B", 80), ("A", 75), ("B", 90), ("C", 10))]
check("two hot vendors, one of them twice", hot_vendors(_more), ["B", "A"])
check("none hot", hot_vendors([{"vendor": "A", "temp": 70}]), [])
check_style(uses=["a for loop"])
''',
            hints=["Read the line from the middle: for o in optics, if o[\"temp\"] > 70, then o[\"vendor\"]. Each part becomes a line of your loop.", "There are two conditions: it's over 70, and the vendor isn't in result yet. Join them with and."],
        ),
    ],
)
