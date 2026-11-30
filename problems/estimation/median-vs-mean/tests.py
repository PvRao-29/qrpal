import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(4506)
    t = [
        fn("No contamination: 2/pi", "are_contaminated", 0.0, 3.0, expected=2 / math.pi, **T),
        fn("Contamination of the same width changes nothing", "are_contaminated", 0.4, 1.0, expected=2 / math.pi, **T),
        # (2/pi) (0.9 + 0.1/3)^2 (0.9 + 0.9)
        fn("10% at three times the width", "are_contaminated", 0.1, 3.0, expected=(2 / math.pi) * (2.8 / 3) ** 2 * 1.8, **T),
        fn("1% at ten times the width", "are_contaminated", 0.01, 10.0, **T),
        fn("A rare, enormous outlier", "are_contaminated", 1e-6, 1e4, **T),
        fn("Student t, 3 degrees of freedom", "are_student_t", 3, expected=16 / math.pi ** 2, **T),
        fn("Student t, 4 degrees of freedom", "are_student_t", 4, expected=9 / 8, **T),
        fn("Student t, 5 degrees of freedom", "are_student_t", 5, expected=256 / (27 * math.pi ** 2), **T),
        fn("Cauchy: the mean is useless", "are_student_t", 1, expected=None),
        fn("Two degrees of freedom", "are_student_t", 2, expected=None),
        # lgamma(5e6) is about 7e7: subtracting two of them leaves eight correct digits
        fn("Ten million degrees of freedom", "are_student_t", 1e7, **T),
        fn("A trillion degrees of freedom", "are_student_t", 1e12, **T),
    ]
    for i in range(3):
        t.append(fn(f"Contaminated, hidden #{i + 1}", "are_contaminated", round(rng.uniform(0.001, 0.5), 4),
                    round(10 ** rng.uniform(-1, 2), 3), hidden=True, **T))
    for i, nu in enumerate((2.5, round(rng.uniform(6, 60), 2), 137.5, 2.5e5, 3e9)):
        t.append(fn(f"Student t, hidden #{i + 1}", "are_student_t", nu, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: break-even at three times the width", "breakeven_contamination", 3.0, **F, **T),
        fn("Follow-up: break-even at ten times the width", "breakeven_contamination", 10.0, **F, **T),
        fn("Follow-up: twice the width is never enough", "breakeven_contamination", 2.0, expected=None, **F),
        fn("Follow-up: no contamination at all", "breakeven_contamination", 1.0, expected=None, **F),
        fn("Follow-up: a narrow spike", "breakeven_contamination", 0.1, **F, **T),
    ]
    for i, k in enumerate((round(rng.uniform(2.3, 4), 3), 25.0, 0.04)):
        t.append(fn(f"Follow-up: break-even, hidden #{i + 1}", "breakeven_contamination", k, hidden=True, **F, **T))
    return t
