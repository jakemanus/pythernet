"""What each piece of Python in a question means, in plain words.

A question's note covers the rule it turns on. This covers everything else its code uses, so nobody has to know
a function or a keyword already. The course won't build if a question uses a piece that isn't in here.
Text is small HTML. Standard library only: the app runs this in Pyodide too.
"""
from __future__ import annotations

import ast
import builtins
import re

CALLS = {  # functions and methods, by name
    "print": "<code>print(x)</code> shows x on screen.",
    "len": "<code>len(x)</code> counts the items in a list or dict, or the characters in text.",
    "int": "<code>int(x)</code> turns text like <code>\"120\"</code> into a number.",
    "str": "<code>str(x)</code> turns x into text.",
    "float": "<code>float(x)</code> turns text into a number that can have a decimal point.",
    "bool": "<code>bool(x)</code> gives True or False. <code>None</code>, 0 and anything empty give False.",
    "repr": "<code>repr(x)</code> shows a value the way you'd type it, quotes included.",
    "list": "<code>list(x)</code> collects the items of x into a list.",
    "dict": "<code>dict(x)</code> makes a dict from pairs.",
    "type": "<code>type(x)</code> tells you what kind of thing x is.",
    "sorted": "<code>sorted(x)</code> gives a new list in order. x itself doesn't change.",
    "sort": "<code>x.sort()</code> puts the list itself in order.",
    "sum": "<code>sum(x)</code> adds up the numbers in x.",
    "min": "<code>min(x)</code> gives the smallest item.",
    "max": "<code>max(x)</code> gives the biggest item.",
    "any": "<code>any(x)</code> is True when at least one item is true.",
    "all": "<code>all(x)</code> is True when every item is true.",
    "round": "<code>round(x)</code> rounds to a whole number. <code>round(x, 1)</code> keeps one decimal.",
    "range": "<code>range(3)</code> counts 0, 1, 2.",
    "enumerate": "<code>enumerate(x)</code> gives each item's position along with the item.",
    "zip": "<code>zip(a, b)</code> pairs up the first items of a and b, then the second ones, and so on.",
    "next": "<code>next(x)</code> gives the next item from something that hands them out one at a time.",
    "open": "<code>open(\"file.txt\")</code> opens a file for reading.",
    "read": "<code>f.read()</code> gives the whole file as one piece of text.",
    "readline": "<code>f.readline()</code> gives the next line of the file.",
    "readlines": "<code>f.readlines()</code> gives a list of the lines.",
    "write": "<code>f.write(text)</code> writes text to the file. It adds no line break of its own.",
    "seek": "<code>f.seek(0)</code> goes back to the start of the file.",
    "reader": "<code>csv.reader(f)</code> gives each line of a CSV file as a list of its fields.",
    "DictReader": "<code>csv.DictReader(f)</code> gives each row of a CSV file as a dict, with the header line's words as the keys.",
    "DictWriter": "<code>csv.DictWriter(f, fields)</code> writes dicts to a file as CSV rows, with the columns in the order of fields.",
    "writeheader": "<code>.writeheader()</code> writes the header line.",
    "writer": "<code>csv.writer(f)</code> writes rows to a file as CSV, with quotes where they're needed.",
    "writerow": "<code>.writerow(x)</code> writes the list x as one row.",
    "writerows": "<code>.writerows(x)</code> writes a list of rows.",
    "listdir": "<code>os.listdir()</code> gives a list of the names of the files in the folder.",
    "join": "<code>\",\".join(x)</code> puts the pieces of text in x together, with a comma between them.",
    "close": "<code>f.close()</code> closes the file.",
    "split": "<code>x.split()</code> chops text into a list of words. <code>x.split(\",\")</code> chops at commas.",
    "splitlines": "<code>x.splitlines()</code> chops text into a list of its lines.",
    "strip": "<code>x.strip()</code> gives the text without spaces and line breaks at the ends.",
    "lower": "<code>x.lower()</code> gives the text in lowercase.",
    "replace": "<code>x.replace(a, b)</code> gives the text with every a swapped for b.",
    "startswith": "<code>x.startswith(\"Et\")</code> is True when the text begins with Et.",
    "isdigit": "<code>x.isdigit()</code> is True when every character is a digit.",
    "format": "<code>\"{} {}\".format(a, b)</code> puts a and b where the braces are.",
    "append": "<code>x.append(y)</code> adds y to the end of the list x.",
    "extend": "<code>x.extend(y)</code> adds every item of the list y to the end of the list x.",
    "get": "<code>d.get(key)</code> looks up a key in a dict and gives <code>None</code> if it's missing. <code>d.get(key, x)</code> gives x instead.",
    "items": "<code>d.items()</code> gives every key with its value.",
    "values": "<code>d.values()</code> gives every value, without the keys.",
    "update": "<code>d.update(other)</code> adds the keys and values of another dict to d.",
    "Counter": "<code>Counter(x)</code> counts how often each item appears.",
    "combinations": "<code>combinations(x, 2)</code> gives every pair of items in x, each pair once.",
    "loads": "<code>json.loads(text)</code> turns JSON text into Python dicts and lists.",
    "search": "<code>re.search(pattern, text)</code> finds the first place the pattern fits, or gives <code>None</code>.",
    "fullmatch": "<code>re.fullmatch(pattern, text)</code> needs the whole text to fit the pattern, or gives <code>None</code>.",
    "findall": "<code>re.findall(pattern, text)</code> gives a list of every match.",
    "finditer": "<code>re.finditer(pattern, text)</code> goes through every match, one match object at a time.",
    "sub": "<code>re.sub(pattern, new, text)</code> gives the text with every match replaced by new.",
    "compile": "<code>re.compile(pattern)</code> saves a pattern to use again.",
    "group": "<code>m.group()</code> is the text that matched. <code>m.group(1)</code> is what the first parentheses in the pattern matched.",
    "groups": "<code>m.groups()</code> gives what each pair of parentheses in the pattern matched.",
    "groupdict": "<code>m.groupdict()</code> gives a dict of each named group and what it matched.",
    "ip_address": "<code>ipaddress.ip_address(text)</code> turns text into an address.",
    "ip_network": "<code>ipaddress.ip_network(text)</code> turns text like <code>\"10.1.0.0/24\"</code> into a network.",
    "ip_interface": "<code>ipaddress.ip_interface(text)</code> takes an address with its mask, like <code>\"10.1.0.5/24\"</code>.",
    "hosts": "<code>net.hosts()</code> gives the usable addresses in a network.",
    "subnets": "<code>net.subnets(new_prefix=26)</code> splits a network into smaller ones.",
    "subnet_of": "<code>a.subnet_of(b)</code> is True when network a sits inside network b.",
    "overlaps": "<code>a.overlaps(b)</code> is True when two networks share addresses.",
    "ConnectHandler": "<code>ConnectHandler(...)</code> logs in to a device and gives you the connection.",
    "send_command": "<code>conn.send_command(\"show ...\")</code> runs a show command on the device and gives back its output as text.",
    "send_config_set": "<code>conn.send_config_set(lines)</code> enters config mode on the device and sends the lines.",
    "save_config": "<code>conn.save_config()</code> saves the running config on the device.",
    "find_prompt": "<code>conn.find_prompt()</code> gives the device's prompt, such as <code>leaf1#</code>.",
    "disconnect": "<code>conn.disconnect()</code> logs out of the device.",
    "json": "<code>r.json()</code> turns an API's JSON reply into Python dicts and lists.",
    "post": "<code>requests.post(url, json=...)</code> sends data to an API.",
    "patch": "<code>requests.patch(url, json=...)</code> asks an API to change part of something.",
    "raise_for_status": "<code>r.raise_for_status()</code> raises an error if the API answered with an error code, and does nothing otherwise.",
    "exit": "<code>sys.exit(2)</code> ends the script with exit code 2. 0 means it worked, anything else means it didn't.",
    "ArgumentParser": "<code>argparse.ArgumentParser()</code> makes a parser: it reads what was typed after the script's name.",
    "add_argument": "<code>parser.add_argument(\"name\")</code> says what may be typed. A name that starts with <code>--</code> is an option that can be left out.",
    "parse_args": "<code>parser.parse_args()</code> reads what was typed and gives an object with one value per argument, such as <code>args.name</code>. If it doesn't fit, it prints a usage message and stops the script.",
    "Session": "<code>requests.Session()</code> keeps settings such as the login for every request made with it.",
}

ATTRIBUTES = {  # read without calling
    "argv": "<code>sys.argv</code> is a list of the words typed after <code>python</code>, starting with the script's own name.",
    "__name__": "<code>type(e).__name__</code> is the name of e's type as text, such as <code>ValueError</code>.",
    "status_code": "<code>r.status_code</code> is the number the API answered with. 200 means OK.",
    "ok": "<code>r.ok</code> is True when the API's answer wasn't an error.",
    "text": "<code>r.text</code> is the API's reply as plain text.",
    "headers": "<code>.headers</code> holds the extra information sent with each request, such as a token.",
    "auth": "<code>.auth</code> holds the username and password sent with each request.",
    "environ": "<code>os.environ</code> works like a dict of settings kept outside the script.",
    "exceptions": "<code>requests.exceptions</code> holds the errors a request can raise.",
    "network": "<code>.network</code> is the network an address belongs to.",
    "ip": "<code>.ip</code> is the address without its mask.",
    "network_address": "<code>net.network_address</code> is the first address in a network.",
    "num_addresses": "<code>net.num_addresses</code> counts every address in a network.",
    "prefixlen": "<code>net.prefixlen</code> is the number after the slash.",
}

ERRORS = {
    "Exception": "<code>except Exception</code> catches almost any error.",
    "ValueError": "<code>ValueError</code>: a value that can't be used, such as <code>int(\"routed\")</code>.",
    "KeyError": "<code>KeyError</code>: a dict key that doesn't exist.",
    "IndexError": "<code>IndexError</code>: a list position that doesn't exist.",
    "TypeError": "<code>TypeError</code>: types that don't work together, such as text plus a number.",
    "FileNotFoundError": "<code>FileNotFoundError</code>: there's no file with that name.",
    "ZeroDivisionError": "<code>ZeroDivisionError</code>: dividing by zero.",
    "JSONDecodeError": "<code>json.JSONDecodeError</code>: the text isn't valid JSON.",
    "NetmikoTimeoutException": "<code>NetmikoTimeoutException</code>: the device didn't answer.",
    "NetmikoAuthenticationException": "<code>NetmikoAuthenticationException</code>: the device refused the username or password.",
    "RequestException": "<code>RequestException</code> covers any problem with a request.",
    "HTTPError": "<code>HTTPError</code>: the API answered with an error code.",
    "Timeout": "<code>Timeout</code>: the API took too long to answer.",
    "ConnectionError": "<code>ConnectionError</code>: the script couldn't reach the other end.",
}

# name -> (how to spot it, words that show the note already covers it, what it means)
def _is(*types):
    return lambda n: isinstance(n, types)


def _index(kind):
    return lambda n: isinstance(n, ast.Subscript) and kind(n.slice)


def _number(n):
    return isinstance(n, ast.Constant) and isinstance(n.value, int) or (isinstance(n, ast.UnaryOp) and _number(n.operand))


def _opens(mode):
    return lambda n: (
        isinstance(n, ast.Call) and getattr(n.func, "id", "") == "open" and len(n.args) > 1 and getattr(n.args[1], "value", "") == mode
    )


def _compares(*ops):
    return lambda n: isinstance(n, ast.Compare) and any(isinstance(o, ops) for o in n.ops)


SYNTAX = [
    (lambda n: isinstance(n, ast.Name) and n.id == "__name__", r"__main__", "<code>if __name__ == \"__main__\":</code> is true when you start the file with <code>python script.py</code>. When another script imports the file, the lines under it are skipped."),
    (_opens("w"), r"\"w\"|&quot;w&quot;", "<code>open(name, \"w\")</code> opens a file to write a new version of it. If the file exists, that empties it straight away."),
    (_opens("a"), r"\"a\"|&quot;a&quot;", "<code>open(name, \"a\")</code> opens a file to write more: it adds to the end and keeps what's there."),
    (_opens("r+"), r"\"r\+\"", "<code>open(name, \"r+\")</code> opens a file to read and write, without emptying it."),
    (lambda n: isinstance(n, ast.Call) and any(k.arg == "newline" for k in n.keywords), r"newline=",
     "<code>newline=\"\"</code> leaves line breaks to the csv module. Use it whenever you open a CSV file."),
    (_is(ast.JoinedStr), r"f-string|<code>f\"", "An <code>f</code> before the quotes makes an f-string: each <code>{name}</code> in it is swapped for that variable's value."),
    (lambda n: isinstance(n, ast.List) and not n.elts and isinstance(n.ctx, ast.Load), r"empty list", "<code>[]</code> is an empty list."),
    (lambda n: isinstance(n, ast.List) and n.elts and isinstance(n.ctx, ast.Load), r"$^", "<code>[a, b]</code> is a list: items in order."),
    (lambda n: isinstance(n, ast.Dict) and not n.keys, r"empty dict", "<code>{}</code> is an empty dict."),
    (lambda n: isinstance(n, ast.Dict) and n.keys, r"$^", "<code>{key: value}</code> is a dict: you look a value up by its key."),
    (lambda n: isinstance(n, ast.Tuple) and isinstance(n.ctx, ast.Load), r"$^", "Values with commas between them, like <code>(a, b)</code>, make a tuple: a fixed group."),
    (lambda n: isinstance(n, ast.Tuple) and isinstance(n.ctx, ast.Store), r"puts? the|gives (two|each|every|keys)", "<code>a, b = ...</code> or <code>for a, b in ...</code> puts the first of two values in a and the second in b."),
    (_index(_number), r"\[-?\d\]|[Pp]ositions? count", "<code>x[0]</code> is the first item of a list, <code>x[1]</code> the second and <code>x[-1]</code> the last."),
    (_index(lambda s: isinstance(s, ast.Slice)), r"\[\w*:\w*\]", "<code>x[2:]</code> is everything from position 2 on, and <code>x[:2]</code> is everything before it. Positions count from 0."),
    (_index(lambda s: not isinstance(s, ast.Slice) and not _number(s)), r"\[(key|\"|&quot;)|square bracket", "<code>d[key]</code> is the value stored under that key in a dict. <code>d[key] = x</code> stores one."),
    (_is(ast.For), r"<code>for|\bfor\b.*loop", "<code>for x in items:</code> runs the indented lines once for each item, with that item in x."),
    (_is(ast.While), r"while", "<code>while test:</code> repeats the indented lines for as long as the test is true."),
    (_is(ast.If), r"<code>if", "<code>if test:</code> runs the indented lines only when the test is true. <code>else:</code> runs when it isn't."),
    (_is(ast.IfExp), r"if test else", "<code>A if test else B</code> gives A when the test is true, and B when it isn't."),
    (_is(ast.ListComp), r"for \w+ in \w+|for l in", "<code>[f(x) for x in items if test]</code> builds a list: f(x) for each item that passes the test."),
    (_is(ast.DictComp), r"dict comprehension", "<code>{key: value for x in items}</code> builds a dict with one entry per item."),
    (_is(ast.GeneratorExp), r"for \w+ in \w+", "<code>f(x) for x in items</code> inside a function's brackets hands it f(x) for each item."),
    (_is(ast.Lambda), r"lambda", "<code>lambda x: ...</code> is a small function with no name: it takes x and gives back what's after the colon."),
    (_is(ast.AugAssign), r"\+=", "<code>x += 1</code> means <code>x = x + 1</code>."),
    (_is(ast.With), r"<code>with", "<code>with ... as x:</code> opens something as x and closes it for you after the indented lines."),
    (lambda n: isinstance(n, ast.With) and len(n.items) > 1, r"$^", "<code>with open(a) as x, open(b) as y:</code> opens two files at once and closes both."),
    (_is(ast.Try), r"<code>try", "Python runs the lines under <code>try:</code>. If one raises an error, it jumps to the <code>except</code> that names that error."),
    (lambda n: isinstance(n, ast.ExceptHandler) and n.name, r" as e", "<code>except ... as e</code> keeps the error in e."),
    (_is(ast.Continue), r"continue", "<code>continue</code> skips to the next turn of the loop."),
    (_is(ast.Break), r"break", "<code>break</code> stops the loop."),
    (_is(ast.Pass), r"pass", "<code>pass</code> means \"do nothing\"."),
    (_is(ast.FunctionDef), r"<code>def|[Aa] function", "<code>def name(inputs):</code> makes a function. Its lines run when the function is called, not before."),
    (_is(ast.Return), r"return", "<code>return x</code> ends the function and hands x back to whoever called it."),
    (_is(ast.Raise), r"raise", "<code>raise</code> stops with an error."),
    (_is(ast.Import, ast.ImportFrom), r"import", "<code>import</code> loads extra tools that come with Python or that you've installed."),
    (_compares(ast.In), r" in \w+</code>|a in b", "<code>a in b</code> is True when a is one of the items in b, or a piece of the text b. For a dict it checks the keys."),
    (_compares(ast.NotIn), r"not in", "<code>a not in b</code> is True when a isn't in b."),
    (_compares(ast.Eq), r"==", "<code>a == b</code> is True when both are equal. A single <code>=</code> stores a value instead."),
    (_compares(ast.NotEq), r"!=", "<code>a != b</code> is True when they're different."),
    (_compares(ast.Lt, ast.Gt, ast.LtE, ast.GtE), r"&lt;|&gt;", "<code>&lt;</code> is less than, <code>&gt;</code> more than, <code>&lt;=</code> at most and <code>&gt;=</code> at least."),
    (_compares(ast.Is, ast.IsNot), r"\bis None", "<code>x is None</code> asks whether x is None."),
    (lambda n: isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not), r"<code>not ", "<code>not x</code> is True when x is false or empty."),
    (lambda n: isinstance(n, ast.BoolOp) and isinstance(n.op, ast.And), r"\band\b.*</code>", "<code>a and b</code> is true only when both are."),
    (lambda n: isinstance(n, ast.BoolOp) and isinstance(n.op, ast.Or), r"A or B", "<code>a or b</code> is true when at least one is."),
    (lambda n: isinstance(n, ast.Constant) and n.value is None, r"None", "<code>None</code> is Python's word for \"nothing here\"."),
    (lambda n: isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add), r"\+", "<code>+</code> adds numbers, or joins two pieces of text."),
    (lambda n: isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Sub, ast.Mult, ast.Div)), r"$^", "<code>-</code> subtracts, <code>*</code> multiplies and <code>/</code> divides."),
    (lambda n: isinstance(n, ast.Set), r"$^", "<code>{a, b}</code> without colons is a set: a group with no repeats."),
    (lambda n: isinstance(n, ast.Call) and any(k.arg for k in n.keywords), r"\w=", "<code>name=value</code> inside a function's brackets sets one of its options by name."),
    (lambda n: isinstance(n, ast.Call) and any(k.arg is None for k in n.keywords), r"\*\*", "<code>f(**d)</code> hands every key and value in the dict d to the function as named options."),
]

# Python with nothing more to say about it, or that is covered as part of something above.
PLAIN = (
    ast.Module, ast.Expr, ast.Assign, ast.Name, ast.Constant, ast.Call, ast.Attribute, ast.Subscript, ast.Slice, ast.Compare, ast.BoolOp,
    ast.UnaryOp, ast.List, ast.Dict, ast.Tuple, ast.Set, ast.JoinedStr, ast.FormattedValue, ast.arguments, ast.arg, ast.keyword, ast.withitem,
    ast.comprehension, ast.alias, ast.ExceptHandler, ast.expr_context, ast.For, ast.While, ast.If, ast.IfExp, ast.ListComp, ast.DictComp,
    ast.GeneratorExp, ast.Lambda, ast.AugAssign, ast.With, ast.Try, ast.Continue, ast.Break, ast.Pass, ast.FunctionDef, ast.Return, ast.Raise,
    ast.Import, ast.ImportFrom, ast.And, ast.Or, ast.Not, ast.USub, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.In, ast.NotIn, ast.Eq, ast.NotEq,
    ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Is, ast.IsNot, ast.BinOp,
)

PATTERNS = [  # inside a regex, checked against the note the same way
    (r"\\d", "\\d", "In a pattern, <code>\\d</code> is one digit and <code>\\d+</code> is one or more."),
    (r"\\S", "\\S", "In a pattern, <code>\\S+</code> is one or more characters that aren't spaces."),
    (r"\\b", "\\b", "In a pattern, <code>\\b</code> is the edge of a word."),
    (r"\\\.", "\\.", "In a pattern, <code>\\.</code> is a real dot."),
    (r"\^", "^", "In a pattern, <code>^</code> is the start of the text."),
    (r"\$$", "$", "In a pattern, <code>$</code> is the end of the text."),
    (r"\.[*+]", ".", "In a pattern, <code>.</code> is any one character, <code>.*</code> any number of them and <code>.+</code> at least one."),
    (r"\?P<", "?P", "In a pattern, <code>(?P&lt;name&gt;...)</code> is a pair of parentheses with a name."),
    (r"(?<!\\)\((?!\?)", "arenthes", "In a pattern, parentheses mark a part you want to pick out."),
]

RAW = "The <code>r</code> before the quotes tells Python to leave backslashes alone, as patterns need."
LINE_BREAK = "<code>\\n</code> inside quotes is a line break."


def pieces(codes, note="", setup=""):
    """(explanations, unknown): what each piece of the code means unless the note says, and any we have no words for."""
    out, unknown = {}, []
    trees = []
    for code in codes:
        try:
            trees.append(ast.parse(code))
        except SyntaxError:
            pass
    try:
        own = {n.name for t in [*trees, ast.parse(setup)] for n in ast.walk(t) if isinstance(n, ast.FunctionDef)} - {"open"}
    except SyntaxError:
        own = set()

    def say(text):
        out.setdefault(text)

    def named(name, table):
        if name not in table:
            unknown.append(name)
        elif not re.search(rf"\b{re.escape(name)}\b", note):
            say(table[name])

    for tree in trees:
        unknown += [type(n).__name__ for n in ast.walk(tree) if not isinstance(n, PLAIN)]
        for n in sorted((n for n in ast.walk(tree) if hasattr(n, "lineno")), key=lambda n: (n.lineno, n.col_offset)):
            for spot, covered, text in SYNTAX:
                if spot(n) and not re.search(covered, note):
                    say(text)
            if isinstance(n, ast.Call):
                name = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
                if set(name) == {"_"}:
                    continue  # a blank to fill in
                if name in own:
                    if not re.search(rf"\b{re.escape(name)}\b", note):
                        say(f"<code>{name}(...)</code> runs the function called {name}, defined on this page.")
                elif isinstance(n.func, ast.Subscript):
                    if "](" not in note and "(...)" not in note:
                        say("<code>jobs[name](x)</code> looks up a function stored in a dict, then runs it.")
                elif name == "get" and getattr(n.func.value, "id", "") == "requests":
                    if "requests.get" not in note:
                        say("<code>requests.get(url)</code> asks an API for data and gives back its reply.")
                elif name == "replace" and getattr(n.func.value, "id", "") == "os":
                    if "os.replace" not in note:
                        say("<code>os.replace(a, b)</code> moves the file a into the place of b, in one step.")
                else:
                    named(name, CALLS)
                if name in ("search", "fullmatch", "findall", "finditer", "sub", "compile") and n.args and isinstance(n.args[0], ast.Constant):
                    for spot, covered, text in PATTERNS:
                        if re.search(spot, str(n.args[0].value)) and covered not in note:
                            say(text)
            elif isinstance(n, ast.Attribute) and getattr(n.value, "id", "") == "args":
                if "args." not in note:
                    say("<code>args.name</code> is what was typed for the argument called name.")
            elif isinstance(n, ast.Attribute) and not _called(tree, n):
                named(n.attr, next((t for t in (ERRORS, ATTRIBUTES, CALLS) if n.attr in t), ATTRIBUTES))
            elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id not in own:
                if n.id in ERRORS:
                    named(n.id, ERRORS)
                elif isinstance(getattr(builtins, n.id, None), type) and issubclass(getattr(builtins, n.id), BaseException):
                    unknown.append(n.id)
    source = "\n".join(codes)
    if re.search(r"\br[\"']", source) and "<code>r</code>" not in note:
        say(RAW)
    if "\\n" in source and "\\n" not in note:
        say(LINE_BREAK)
    return list(out), sorted(set(unknown))


def _called(tree, attribute):
    return any(isinstance(n, ast.Call) and n.func is attribute for n in ast.walk(tree))
