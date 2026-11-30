import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 0}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 0}


def tests():
    rng = random.Random(1525)
    t = [
        fn("Three vertices", "connected_graphs", 3, expected=4),
        fn("Four vertices", "connected_graphs", 4, expected=38),
        fn("Five vertices", "connected_graphs", 5, expected=728),
        fn("One vertex", "connected_graphs", 1, expected=1),
        fn("Eight vertices", "connected_graphs", 8, expected=251548592),
        fn("Four vertices, two components", "graphs_with_components", 4, 2, expected=19),
        fn("Four vertices, no edges", "graphs_with_components", 4, 4, expected=1),
        fn("Empty graph on no vertices", "graphs_with_components", 0, 0, expected=1),
        fn("Five vertices, one component", "graphs_with_components", 5, 1, expected=728),
        fn("Forests on four vertices", "labelled_forests", 4, expected=38),
        fn("Forests on six vertices", "labelled_forests", 6, expected=2932),
        fn("Forests on one vertex", "labelled_forests", 1, expected=1),
    ]
    t.append(fn("Connected, n = 20", "connected_graphs", 20, hidden=True))
    t.append(fn("Connected, n = 50", "connected_graphs", 50, hidden=True))
    t.append(fn("Connected, n = 80", "connected_graphs", 80, hidden=True))
    t.append(fn("Random components", "graphs_with_components", rng.randint(10, 30), rng.randint(2, 6), hidden=True))
    t.append(fn("Sixty vertices, three components", "graphs_with_components", 60, 3, hidden=True))
    t.append(fn("Forests on 30 vertices", "labelled_forests", 30, hidden=True))
    t.append(fn("Forests on 80 vertices", "labelled_forests", 80, hidden=True))
    t += [
        fn("Follow-up: three vertices, fair coin", "prob_connected", 3, 0.5, expected=0.5, **F),
        fn("Follow-up: one vertex", "prob_connected", 1, 0.3, expected=1.0, **F),
        fn("Follow-up: two vertices", "prob_connected", 2, 0.3, expected=0.3, **F),
        fn("Follow-up: four vertices, fair coin", "prob_connected", 4, 0.5, expected=38 / 64, **F),
        fn("Follow-up: complete graph", "prob_connected", 7, 1.0, expected=1.0, **F),
        fn("Follow-up: ten vertices, p = 0.3", "prob_connected", 10, 0.3, **F),
        fn("Follow-up: random", "prob_connected", rng.randint(10, 25), round(rng.uniform(0.3, 0.6), 3), hidden=True, **F),
        fn("Follow-up: near the threshold", "prob_connected", 100, 0.06, hidden=True, **F),
        fn("Follow-up: 200 vertices", "prob_connected", 200, 0.04, hidden=True, **F),
    ]
    return t
