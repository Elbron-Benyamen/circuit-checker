"""Decide what is wrong with a built circuit. No wording lives here."""

from dataclasses import dataclass, field
from itertools import permutations, product

from circuit.components import POLARISED, SYMMETRIC, UNITS

SEVERITY = {"supply_short": 0, "missing": 1, "extra": 1, "short": 2,
            "broken": 3, "reversed": 4, "value": 5, "unknown_value": 6}


@dataclass
class Problem:
    code: str                                     # a key of SEVERITY
    parts: list = field(default_factory=list)     # design names involved
    details: dict = field(default_factory=dict)   # what explain.py fills in


def value_matches(expected, actual, tolerance=0.05):
    """True, False, or None when we cannot tell."""
    if expected is None:
        return True
    if actual is None:
        return None
    return abs(actual - expected) <= tolerance * expected


def problems(expected, built, pairing, flips):
    """
    One interpretation: design part i is played by built part pairing[i],
    read in reverse if flips[i]. Returns (broken, shorts):
      broken: net  -> {node: [pins]}  for nets spread over 2+ nodes
      shorts: node -> {net:  [pins]}  for nodes holding 2+ nets
    A pin is (design index, design pin, built index, built pin).
    """
    nodes_of_net, nets_on_node = {}, {}
    for i, ((_, _, nets), j, flip) in enumerate(zip(expected, pairing, flips)):
        nodes = built[j][2]
        for pin, net in enumerate(nets):
            built_pin = len(nodes) - 1 - pin if flip else pin
            node = nodes[built_pin]
            label = (i, pin, j, built_pin)
            nodes_of_net.setdefault(net, {}).setdefault(node, []).append(label)
            nets_on_node.setdefault(node, {}).setdefault(net, []).append(label)
    broken = {n: v for n, v in nodes_of_net.items() if len(v) > 1}
    shorts = {n: v for n, v in nets_on_node.items() if len(v) > 1}
    return broken, shorts


def score(broken, shorts):
    """Number of extra nodes per net plus extra nets per node. 0 is perfect."""
    return (sum(len(v) - 1 for v in broken.values())
            + sum(len(v) - 1 for v in shorts.values()))


def value_misses(expected, built, pairing, exp_values, built_values):
    """How many paired parts have a value that is definitely wrong."""
    misses = 0
    for (name, kind, _), j in zip(expected, pairing):
        if kind in UNITS:
            if value_matches(exp_values.get(name), built_values.get(built[j][0])) is False:
                misses += 1
    return misses


MAX_TRIES = 20_000   # above this many combinations, stop trying them all


def cost(expected, built, pairing, flips, exp_values, built_values):
    """(wiring faults, wrong values). Tuples compare left to right, so wiring always wins."""
    return (score(*problems(expected, built, pairing, flips)),
            value_misses(expected, built, pairing, exp_values, built_values))


def pairings_by_kind(expected, built):
    """
    Every pairing where resistors only swap with resistors, LEDs with LEDs, etc.
    That is (resistors)! x (leds)! x ... instead of (all parts)!.
    """
    groups = {}
    for i, (_, kind, _) in enumerate(expected):
        groups.setdefault(kind, []).append(i)
    slots = [(design_idx, [j for j, b in enumerate(built) if b[1] == kind])
             for kind, design_idx in groups.items()]
    for choice in product(*(permutations(b) for _, b in slots)):
        pairing = [None] * len(expected)
        for (design_idx, _), chosen in zip(slots, choice):
            for i, j in zip(design_idx, chosen):
                pairing[i] = j
        yield tuple(pairing)


def count_tries(expected):
    """How many (pairing, flips) combinations the full search would try."""
    total, kinds = 1, {}
    for _, kind, _ in expected:
        kinds[kind] = kinds.get(kind, 0) + 1
        total *= kinds[kind]          # builds up k! for each kind
        if kind in SYMMETRIC:
            total *= 2                # each symmetric part can be flipped
    return total


def exhaustive(expected, built, exp_values, built_values):
    """Try everything. Always finds the best answer, only used when small."""
    choices = [(False, True) if e[1] in SYMMETRIC else (False,) for e in expected]
    best = None
    for pairing in pairings_by_kind(expected, built):
        for flips in product(*choices):
            c = cost(expected, built, pairing, flips, exp_values, built_values)
            if best is None or c < best[0]:
                best = (c, pairing, flips)
    return best


def greedy_start(expected, built, exp_values, built_values):
    """First guess: give each design part an unused built part of the same kind,
    preferring one whose value matches."""
    used, pairing = set(), []
    for name, kind, _ in expected:
        options = [j for j, b in enumerate(built) if b[1] == kind and j not in used]
        options.sort(key=lambda j: value_matches(exp_values.get(name),
                                                 built_values.get(built[j][0])) is not True)
        used.add(options[0])
        pairing.append(options[0])
    return pairing


def local_search(expected, built, exp_values, built_values):
    """
    Start from a guess, then keep making the single change (swap two same-kind
    parts, or flip one symmetric part) that lowers the cost, until nothing helps.
    Fast, but can stop at a 'good enough' answer instead of the very best.
    """
    pairing = greedy_start(expected, built, exp_values, built_values)
    flips = [False] * len(expected)
    best = cost(expected, built, pairing, flips, exp_values, built_values)
    improved = True
    while improved:
        improved = False
        for a in range(len(expected)):
            moves = []
            if expected[a][1] in SYMMETRIC:
                f = flips.copy()
                f[a] = not f[a]
                moves.append((pairing, f))
            for b in range(a + 1, len(expected)):
                if expected[a][1] == expected[b][1]:
                    p = pairing.copy()
                    p[a], p[b] = p[b], p[a]
                    moves.append((p, flips))
            for p, f in moves:
                c = cost(expected, built, p, f, exp_values, built_values)
                if c < best:
                    best, pairing, flips = c, p, f
                    improved = True
    return best, tuple(pairing), tuple(flips)


def best_match(expected, built, exp_values=None, built_values=None):
    """Return (cost, pairing, flips): the fairest reading of what the builder meant."""
    exp_values, built_values = exp_values or {}, built_values or {}
    if count_tries(expected) <= MAX_TRIES:
        return exhaustive(expected, built, exp_values, built_values)
    return local_search(expected, built, exp_values, built_values)


def check(design, built):
    """Compare two Netlists. Returns a list of Problems, most serious first."""
    expected, board = design.parts, built.parts

    # 1. A shorted supply is dangerous and makes everything else meaningless.
    #    Nodes are already union-find roots, so equal nodes = supply_shorted.
    for name, kind, nodes in board:
        if kind == "source" and nodes[0] == nodes[1]:
            return [Problem("supply_short", [name], {"part": name,
                    "where": " and ".join(built.holes[name])})]

    # 2. Without equal counts there is no pairing to try.
    found = []
    for kind in sorted({p[1] for p in expected + board}):
        want = sum(p[1] == kind for p in expected)
        have = sum(p[1] == kind for p in board)
        if want != have:
            code = "missing" if have < want else "extra"
            found.append(Problem(code, [], {"kind": kind, "want": want, "have": have}))
    if found:
        return found

    # 3. The fairest reading of what the builder meant.
    _, pairing, flips = best_match(expected, board, design.values, built.values)
    flips = list(flips)

    def wiring(f):
        return score(*problems(expected, board, pairing, f))

    # 4. Reversed parts: flipping a polarised part that lowers the score means
    #    "it's in backwards" explains those faults better. Supplies go last.
    order = sorted(range(len(expected)), key=lambda i: expected[i][1] == "source")
    for i in order:
        name, kind, _ = expected[i]
        if kind in POLARISED:
            trial = flips.copy()
            trial[i] = True
            if wiring(trial) < wiring(flips):
                flips = trial
                found.append(Problem("reversed", [name], {"part": name, "kind": kind}))

    # 5. Whatever wiring faults remain.
    def pin_text(label):
        i, pin, j, built_pin = label
        bname = board[j][0]
        hole = built.holes.get(bname, ["?"] * (built_pin + 1))[built_pin]
        return f"{expected[i][0]} pin {pin + 1} (hole {hole})"

    broken, shorts = problems(expected, board, pairing, flips)
    for net, nodes in broken.items():
        groups = [[pin_text(p) for p in pins] for pins in nodes.values()]
        names = sorted({expected[p[0]][0] for pins in nodes.values() for p in pins})
        found.append(Problem("broken", names, {"net": net, "groups": groups}))
    for node, nets in shorts.items():
        groups = [[pin_text(p) for p in pins] for pins in nets.values()]
        names = sorted({expected[p[0]][0] for pins in nets.values() for p in pins})
        found.append(Problem("short", names, {"node": node, "groups": groups}))

    # 6. Values, using the same pairing.
    for (name, kind, _), j in zip(expected, pairing):
        if kind not in UNITS:
            continue
        want, have = design.values.get(name), built.values.get(board[j][0])
        verdict = value_matches(want, have)
        details = {"part": name, "kind": kind, "unit": UNITS[kind],
                   "expected": want, "actual": have}
        if verdict is False:
            found.append(Problem("value", [name], details))
        elif verdict is None:
            found.append(Problem("unknown_value", [name], details))

    return sorted(found, key=lambda p: SEVERITY[p.code])