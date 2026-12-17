TOP_ROW = 'abcde'
BOTTOM_ROW = 'fghij'

def hole_to_node(hole):
    """
    Convert row a->e into the same node "L", and f->j into same node "R"
    Keep the same column number 
    if "+-", 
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

    def __init__(self):
        self.parent = {}

    def find(self, x):
        """Return the representative (root) of the group containing x."""
        self.parent.setdefault(x, x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]   # shorten the chain
            x = self.parent[x]
        return x

    def union(self, a, b):
        """Join the groups containing a and b."""
        self.parent[self.find(a)] = self.find(b)

    def connected(self, a, b):
        return self.find(a) == self.find(b)


def merge_wires(wires):
    """Take a list of (hole, hole) wires and return a UnionFind of nodes."""
    uf = UnionFind()
    for hole_a, hole_b in wires:
        uf.union(hole_to_node(hole_a), hole_to_node(hole_b))
    return uf