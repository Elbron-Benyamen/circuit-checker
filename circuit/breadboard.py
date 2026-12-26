import json
from pathlib import Path

TOP_ROW = 'abcde'
BOTTOM_ROW = 'fghij'
DATA = Path(__file__).parent / "data"


def hole_to_node(hole):
    """
    Convert a hole name to its node name.
    Rows a-e in a column share node "L<column>", rows f-j share "R<column>".
    Rail holes (starting with + or -) are already nodes, so they pass through unchanged.
    e.g. 'c9' -> 'L9', 'g9' -> 'R9', '+1' -> '+1'
    """
    if hole[0] in '+-':
        return hole
    row, column = hole[0].lower(), int(hole[1:])
    if row in TOP_ROW:
        return f"L{column}"
    if row in BOTTOM_ROW:
        return f"R{column}"
    raise ValueError(f"unknown hole {hole}")


class UnionFind:
    """Keeps track of which nodes have been joined together."""

    # when calling the class makes an empty dictionary {} as the default.
    def __init__(self):
        self.parent = {}

    # These below are 'functions' for the class done by uf.method_name (uf = UnionFind())
    def find(self, x):
        # Return the representative (root) of the group containing x.
        self.parent.setdefault(x, x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        # Join the groups containing a and b.
        self.parent[self.find(a)] = self.find(b)

    def connected(self, a, b):
        #True if nodes a and b are in the same group (takes NODE names).
        return self.find(a) == self.find(b)

    def holes_connected(self, hole_a, hole_b):
        # Same as connected, but takes HOLE names like 'c5' 
        return self.connected(hole_to_node(hole_a), hole_to_node(hole_b))


def merge_wires(wires):
    """Take a list of (hole, hole) wires and return a UnionFind of nodes."""
    uf = UnionFind()
    for hole_a, hole_b in wires:
        uf.union(hole_to_node(hole_a), hole_to_node(hole_b))
    return uf


def load_circuit(filename):
    path = Path(filename)
    if not path.exists():
        path = DATA / filename
    with open(path) as f:
        return json.load(f)
