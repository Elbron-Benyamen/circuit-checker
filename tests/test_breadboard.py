import pytest
from circuit.breadboard import hole_to_node, UnionFind, merge_wires


# ---- hole_to_node: normal cases ----

def test_top_hole():
    assert hole_to_node("c9") == "L9"


def test_bottom_hole():
    assert hole_to_node("g9") == "R9"


def test_first_and_last_rows():
    assert hole_to_node("a1") == "L1"
    assert hole_to_node("e1") == "L1"
    assert hole_to_node("f1") == "R1"
    assert hole_to_node("j1") == "R1"


def test_two_digit_column():
    assert hole_to_node("b15") == "L15"
    assert hole_to_node("h30") == "R30"


def test_same_strip_same_node():
    assert hole_to_node("a5") == hole_to_node("e5")
    assert hole_to_node("f5") == hole_to_node("j5")


def test_centre_gap_separates():
    assert hole_to_node("e5") != hole_to_node("f5")


def test_different_columns_different_nodes():
    assert hole_to_node("a5") != hole_to_node("a6")


def test_rails_unchanged():
    assert hole_to_node("+1") == "+1"
    assert hole_to_node("-1") == "-1"
    assert hole_to_node("+2") == "+2"


def test_uppercase_row_accepted():
    assert hole_to_node("C9") == "L9"


# ---- hole_to_node: bad input ----

@pytest.mark.parametrize("bad", ["z3", "k1", "5a", "a"])
def test_invalid_holes_raise(bad):
    with pytest.raises(ValueError):
        hole_to_node(bad)


# ---- UnionFind ----

def test_new_node_is_its_own_group():
    uf = UnionFind()
    assert uf.find("L1") == "L1"


def test_union_joins_two():
    uf = UnionFind()
    uf.union("L1", "L2")
    assert uf.connected("L1", "L2")


def test_union_is_symmetric():
    uf = UnionFind()
    uf.union("L1", "L2")
    assert uf.connected("L2", "L1")


def test_union_chain():
    uf = UnionFind()
    uf.union("L9", "+1")
    uf.union("+1", "R20")
    assert uf.connected("L9", "R20")


def test_separate_groups_stay_separate():
    uf = UnionFind()
    uf.union("L1", "L2")
    uf.union("L3", "L4")
    assert not uf.connected("L1", "L3")


def test_union_same_twice_is_harmless():
    uf = UnionFind()
    uf.union("L1", "L2")
    uf.union("L1", "L2")
    assert uf.connected("L1", "L2")


def test_merging_two_groups_joins_all_members():
    uf = UnionFind()
    uf.union("L1", "L2")
    uf.union("L3", "L4")
    uf.union("L2", "L3")
    assert uf.connected("L1", "L4")


# ---- merge_wires ----

def test_no_wires():
    uf = merge_wires([])
    assert not uf.connected("L1", "L2")


def test_one_wire_joins_its_strips():
    uf = merge_wires([("c9", "+1")])
    assert uf.connected("L9", "+1")


def test_wire_joins_whole_strip_not_just_hole():
    uf = merge_wires([("c9", "+1")])
    assert uf.connected(hole_to_node("a9"), "+1")


def test_chain_of_wires():
    uf = merge_wires([("c9", "+1"), ("+1", "g20")])
    assert uf.connected("L9", "R20")


def test_unrelated_stays_apart():
    uf = merge_wires([("c9", "+1")])
    assert not uf.connected("L9", "-1")


def test_wire_across_gap_joins_both_sides():
    uf = merge_wires([("a5", "f5")])
    assert uf.connected("L5", "R5")


def test_wire_to_own_strip_changes_nothing():
    uf = merge_wires([("a5", "c5")])
    assert uf.connected("L5", "L5")
    assert not uf.connected("L5", "R5")