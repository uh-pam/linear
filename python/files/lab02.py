"""Tests, hints and individual data for Lab 2. You may read this file."""
import copy
import json

CHARACTERS = "abcdefghijklmnopqrstuvwxyz "            # the 26 small letters and the space
SYMBOLS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ.")          # as many symbols
CODE = dict(zip(CHARACTERS, "KDWRVFZAPJXTNEYOCGUIQBSLM.H"))      # each character with its symbol
MESSAGE = "KHNKOHAKUHKEHPEBVGUVHVLKWITMHSAVEHPIHPUHDPJVWIPBV"
STUCK = "Use  lab02.hint({n})  for a hint."


class Stop(Exception):
    """A message without the long report of Python."""

    def _render_traceback_(self):
        return [str(self)]


def _call(f, *args):
    """Call f on copies, so that a test does not depend on whether f changes its input. Gives the result and a message."""
    given = copy.deepcopy(args)
    try:
        out = f(*given)
        if given != args:
            return None, "The function changes the dictionary or set which is given to it. Leave it as it is, and make a new one."
        return out, None
    except KeyError as e:
        return None, f"The function looks up {e}, but this is not a key of the dictionary."
    except Exception as e:
        text = str(e)
        if "'dict' object is not callable" in text:
            return None, "A dictionary needs square brackets:  f[x]  and not  f(x)."
        return None, f"The function stops with {type(e).__name__}: {text}"


def _set(Y):
    return "{" + ", ".join(map(repr, sorted(Y))) + "}"          # always in the same order


def _report(n, message):
    if message is None:
        print(f"Exercise {n}: all tests passed.")
        return True
    print(f"Exercise {n}: not yet. {message}\n{STUCK.format(n=n)}")
    return False


NOTHING = "The function gives nothing back. It should end with a return line."

# Maps with the expected answers: map, answer, reason
INJECTIVE = [
    ({"a": 2, "b": 3, "c": 1}, True, "All values are different."),
    ({"a": 2, "b": 3, "c": 2}, False, "'a' and 'c' have the same value."),
    ({"a": 1, "b": 2, "c": 2}, False, "'b' and 'c' have the same value."),
    ({1: "x", 2: "x", 3: "x"}, False, "1, 2 and 3 have the same value."),
    ({1: 1, 2: 4, 3: 9, 4: 16}, True, "All values are different."),
    ({-1: 1, 0: 0, 1: 1}, False, "-1 and 1 have the same value."),
]
SURJECTIVE = [
    ({"a": 2, "b": 3, "c": 1}, {1, 2, 3}, True, "Every element of Y is a value."),
    ({"a": 2, "b": 3, "c": 1}, {1, 2, 3, 4}, False, "4 is not a value."),
    ({"a": 2, "b": 3, "c": 2}, {2, 3}, True, "Every element of Y is a value. The map does not have to be injective."),
    ({"a": 2, "b": 3, "c": 2}, {1, 2, 3}, False, "1 is not a value."),
    ({"a": 1, "b": 1, "c": 1}, {1, 2, 3}, False, "2 and 3 are not values."),
    ({1: "x", 2: "x"}, {"x"}, True, "Every element of Y is a value. The map does not have to be injective."),
]


def _truth(name, out, problem, want, shown, why):
    if problem:
        return f"{name}: {problem}"
    if out is None:
        return f"{name}: {NOTHING}"
    if type(out).__name__ not in ("bool", "bool_"):
        return f"{name} should give True or False, but it gives {out!r}."
    if bool(out) != want:
        extra = " If you compare f[x] with f[y], leave out the case x == y." if name == "is_injective" and want else ""
        return f"{name}({shown}) should be {want}. {why}{extra}"
    return None


def test_1(is_injective, is_surjective):
    for f, want, why in INJECTIVE:
        message = _truth("is_injective", *_call(is_injective, f), want, f"{f}", why)
        if message:
            return _report(1, message)
    for f, Y, want, why in SURJECTIVE:
        message = _truth("is_surjective", *_call(is_surjective, f, Y), want, f"{f}, {_set(Y)}", why)
        if message:
            return _report(1, message)
    return _report(1, None)


# Map, codomain, inverse (None if there is no inverse), reason
INVERSE = [
    ({"a": 3, "b": 1, "c": 2}, {1, 2, 3}, {1: "b", 2: "c", 3: "a"}, ""),
    ({"red": "x", "blue": "y"}, {"x", "y"}, {"x": "red", "y": "blue"}, ""),
    ({"a": 2, "b": 3, "c": 2}, {2, 3}, None, "The map is not injective: 'a' and 'c' have the same value."),
    ({"a": 2, "b": 3}, {1, 2, 3}, None, "The map is not surjective: 1 is not a value, so an inverse would have no value for 1."),
    ({"a": 1, "b": 2, "c": 2}, {1, 2, 3}, None, "The map is neither injective nor surjective: 'b' and 'c' have the same value, and 3 is not a value."),
    ({"a": 1, "b": 1, "c": 1}, {1, 2, 3}, None, "The map is neither injective nor surjective: all values are 1."),
    ({1: 2, 2: 3, 3: 1, 4: 4}, {1, 2, 3, 4}, {2: 1, 3: 2, 1: 3, 4: 4}, ""),
]


def test_2(inverse):
    for f, Y, want, why in INVERSE:
        out, problem = _call(inverse, f, Y)
        shown = f"inverse({f}, {_set(Y)})"
        if problem:
            return _report(2, problem)
        if want is None and out is not None:
            return _report(2, f"{shown} should be None. {why}\nYour result: {out}")
        if want is not None and out is None:
            return _report(2, f"{shown} gives None, but this map is bijective. Does the function reach a return line with the inverse, and does Exercise 1 pass all tests?")
        if out != want:
            return _report(2, f"{shown} is wrong.\nYour result: {out}\nExpected:    {want}")
    return _report(2, None)


ENCODE = [
    ({"a": "X", "b": "Y", "c": "Z"}, "cab", "ZXY"),
    ({"a": "X", "b": "Y", "c": "Z"}, "abba", "XYYX"),
    ({"X": "a", "Y": "b", "Z": "c"}, "ZXY", "cab"),
    ({"o": "1", "n": "0", " ": "-"}, "no on", "01-10"),
    ({"a": "X", " ": "-"}, " aa ", "-XX-"),
    ({"a": "b", "b": "a"}, "abb", "baa"),
]


def test_3(encode):
    for f, text, want in ENCODE:
        out, problem = _call(encode, f, text)
        if problem is None and out is None:
            problem = NOTHING
        if problem is None and isinstance(out, (list, set, tuple)):
            problem = f"The result should be a text, but it is a {type(out).__name__}: {out}. Begin with an empty text, \"\", and add one symbol after the other."
        if problem is None and out != want:
            problem = f"encode({f}, {text!r}) is wrong.\nYour result: {out!r}\nExpected:    {want!r}"
        if problem:
            return _report(3, problem)
    return _report(3, None)


COMPOSE = [      # g, f, the composition: first f, then g
    ({2: "red", 3: "blue"}, {"a": 2, "b": 3, "c": 2}, {"a": "red", "b": "blue", "c": "red"}),
    ({1: 2, 2: 3, 3: 1}, {1: 1, 2: 3, 3: 2}, {1: 2, 2: 1, 3: 3}),
    ({"x": 0, "y": 5, "z": 7}, {1: "z", 2: "x"}, {1: 7, 2: 0}),
    ({0: "r", 1: "s"}, {0: 1, 1: 0}, {0: "s", 1: "r"}),
]


def test_4(compose):
    for g, f, want in COMPOSE:
        out, problem = _call(compose, g, f)
        if problem and "not a key" in problem:
            problem += " Is f applied first, and g to its value?"
        if problem is None and out is None:
            problem = NOTHING
        if problem is None and out != want:
            problem = f"compose(g, f) is wrong for\ng = {g}\nf = {f}\nYour result: {out}\nExpected:    {want}"
        if problem:
            return _report(4, problem)
    return _report(4, None)


def test_5(compose_def):
    out, problem = _call(compose_def, lambda x: x + 1, lambda x: x ** 2)
    if problem is None and out is None:
        problem = NOTHING
    if problem is None and not callable(out):
        problem = f"The result should be a function, but it is {out!r}. Return the name of the inner function, without brackets."
    if problem is None:
        value, problem = _call(out, 3)
        if problem is None and value != 10:
            problem = f"With f(x) = x**2 and g(x) = x + 1 the composition should send 3 to 10, but it gives {value}."
    if problem is None and _call(_call(compose_def, len, str)[0], 1234)[0] != 4:
        problem = "The composition should work for all functions, for example first str and then len."
    return _report(5, problem)


HINTS = {
    1: "Injective: len(f) is the number of keys. Compare it with the number of different values; a set has no repetition.\n"
       "Surjective: the image is the set of all values. It has to be the same set as Y.",
    2: "First ask whether the map is injective and surjective, with the functions of Exercise 1. If not, return None.\n"
       "Otherwise return a dictionary in which the values of f are the keys:  {... : ... for x in f}",
    3: "Begin with the empty text  s = \"\".  Go through the text with  for c in text:  and add the symbol of c to s each time.\n"
       "To decode, use the inverse of CODE in the place of the code. Its codomain is SYMBOLS.",
    4: "x is sent to f[x] first. This value is then looked up in g. The keys of the composition are the keys of f.\n"
       "For  right:  what was done last is undone first.",
    5: "The inner function h takes x and gives back g of f of x, here with round brackets, since f and g are written with def.",
}


def hint(n):
    print(HINTS[n])


def my_code(student_number):
    """Your code table, the set of all symbols, and your message."""
    number = str(student_number).strip()
    if not number.isdecimal() or int(number) == 0:
        raise Stop("Enter your student number in the first cell of the notebook, between the quotes and only digits. "
                   "Run that cell, then this one again.")
    with open("lab02_data.json") as fh:
        rows = json.load(fh)
    symbols, message = rows[int(number) % len(rows)]
    return dict(zip(CHARACTERS, symbols)), set(SYMBOLS), message
