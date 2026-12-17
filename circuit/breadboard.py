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

print(hole_to_node("c9"), hole_to_node("g9"), hole_to_node("+1"))