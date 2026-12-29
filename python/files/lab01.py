"""Tests, hints and individual data for Lab 1. You may read this file."""
import json
import numpy as np

STUCK = "Use  lab01.hint({n})  for a hint."


class Stop(Exception):
    """A message without the long report of Python."""

    def _render_traceback_(self):
        return [str(self)]


def _not_here(*args, **kwargs):
    raise Stop("The function uses np.linalg. Write the algorithm yourself, with the functions of the exercises before.")


def _call(f, *args):
    """Call f on copies, so that a test does not depend on whether f changes its input. np.linalg cannot be used in f."""
    names = ("solve", "inv", "lstsq", "pinv")
    saved = {k: getattr(np.linalg, k) for k in names}
    try:
        for k in names:
            setattr(np.linalg, k, _not_here)
        out = f(*[a.copy() if isinstance(a, np.ndarray) else a for a in args])
    except Stop as e:
        return None, str(e)
    except Exception as e:
        if isinstance(e, ValueError) and "matmul" in str(e):
            return None, ("The two sides of @ have different lengths. The last column of the matrix is the right-hand side, "
                          "so a slice of a row has to stop before it:  U[i, i+1:n]  and not  U[i, i+1:].")
        return None, f"The function stops with {type(e).__name__}: {e}"
    finally:
        for k in names:
            setattr(np.linalg, k, saved[k])
    if out is None:
        return None, "The function gives nothing back. It should end with a return line."
    return np.asarray(out, dtype=float), None


def _report(n, message):
    if message is None:
        print(f"Exercise {n}: all tests passed.")
        return True
    print(f"Exercise {n}: not yet. {message}\n{STUCK.format(n=n)}")
    return False


def _compare(f, args, want, what):
    out, problem = _call(f, *args)
    if problem:
        return problem
    if out.shape != want.shape:
        return f"The result has shape {out.shape}, expected {want.shape}."
    if not np.allclose(out, want):
        return f"{what}\nInput:\n{args[0]}\nYour result:\n{out}\nExpected:\n{want}"
    return None


M1 = np.array([[2., 1, 1, 5], [4, 3, 3, 11], [6, 5, 7, 21]])
M2 = np.array([[1., 2, 0], [3, 4, 2]])
M4 = np.array([[1., 0, 2, 1, 3], [2, 1, 0, 1, 1], [0, 3, 1, 1, 2], [1, 1, 1, 5, 0]])
MZ = np.array([[0., 2, 1, 7], [1, 1, 1, 6], [2, 2, 5, 21]])      # first pivot is zero
MY = np.array([[1., 1, 1, 6], [2, 2, 5, 21], [1, 3, 1, 10]])     # second pivot becomes zero
MW = np.array([[0., 0, 1, 1], [0, 2, 1, 5], [1, 1, 1, 4]])       # first pivot is zero, and the next row does not help


# Expected results, as numbers
COLUMN = [
    (M1, 0, np.array([[2, 1, 1, 5], [0, 1, 1, 1], [0, 2, 4, 6]])),
    (M2, 0, np.array([[1, 2, 0], [0, -2, 2]])),
    (np.array([[2, 1, 1, 5], [0, 1, 1, 1], [0, 2, 4, 6]]), 1, np.array([[2, 1, 1, 5], [0, 1, 1, 1], [0, 0, 2, 4]])),
    (np.array([[1, 0, 2, 1, 3], [0, 1, -4, -1, -5], [0, 3, 1, 1, 2], [0, 1, -1, 4, -3]]), 1, np.array([[1, 0, 2, 1, 3], [0, 1, -4, -1, -5], [0, 0, 13, 4, 17], [0, 0, 3, 5, 2]])),
]
ECHELON = [
    (M1, np.array([[2, 1, 1, 5], [0, 1, 1, 1], [0, 0, 2, 4]])),
    (M2, np.array([[1, 2, 0], [0, -2, 2]])),
    (M4, np.array([[1, 0, 2, 1, 3], [0, 1, -4, -1, -5], [0, 0, 13, 4, 17], [0, 0, 0, 4.07692307692, -1.92307692308]])),
]


def test_1(f):
    for M, j, want in COLUMN:
        M = M.astype(float)
        problem = _compare(f, (M, j), want, f"Wrong entries for j = {j}.")
        if problem:
            return _report(1, problem)
    return _report(1, None)


def test_2(f):
    for M, want in ECHELON:
        problem = _compare(f, (M,), want, "Wrong entries.")
        if problem:
            return _report(2, problem)
    return _report(2, None)


def test_3(f):
    for M, U in ECHELON:
        want = np.linalg.solve(M[:, :-1], M[:, -1])
        problem = _compare(f, (U.astype(float),), want, "This is not the solution.")
        if problem:
            return _report(3, problem)
    return _report(3, None)


def test_4(f):
    for M in (M1, M4, MZ, MY, MW):
        want = np.linalg.solve(M[:, :-1], M[:, -1])
        with np.errstate(all="ignore"):
            problem = _compare(f, (M,), want, "This is not the solution. Is a pivot equal to 0, also after the exchange?")
        if problem:
            return _report(4, problem)
    return _report(4, None)


HINTS = {
    1: "The loop runs over the rows below row j:  for i in range(j + 1, M.shape[0]):\n"
       "The multiplier is m = M[i, j] / M[j, j]. Then row i becomes row i minus m times row j.",
    2: "Call eliminate_column for j = 0, 1, ..., up to the last row but one, and store the result in M each time.",
    3: "Row i says  U[i, i]*x[i] + U[i, i+1]*x[i+1] + ... = b, where b is the right-hand side U[i, n].\n"
       "The sum of the known terms is  U[i, i+1:n] @ x[i+1:].  Subtract it from b, then divide by U[i, i].",
    4: "Before column j is eliminated, look for a row k >= j with M[k, j] not 0.\n"
       "Exchange with  M[[j, k]] = M[[k, j]].  Large pivots are safer:  k = j + np.argmax(abs(M[j:, j]))",
}


def hint(n):
    print(HINTS[n])


def my_system(student_number):
    """Coefficients of your system: a function of t which returns the augmented matrix."""
    number = str(student_number).strip()
    if not number.isdecimal() or int(number) == 0:
        raise Stop("Enter your student number in the first cell of the notebook, between the quotes and only digits. "
                   "Run that cell, then this one again.")
    with open("lab01_data.json") as fh:
        rows = json.load(fh)
    r1, r2, r3, t_given = rows[int(number) % len(rows)]

    def system(t):
        return np.array([r1, r2, [r3[0], r3[1], t, r3[2]]], dtype=float)

    return system, t_given
