"""The nine Stage 2 tests. Run from the project root: python -m pytest"""

from circuit.breadboard import load_circuit
from circuit.compare import check
from circuit.netlist import built_netlist, design_netlist

# The design lives in the test, so changing data/designs/led.json can't break it.
LED_DESIGN = {"parts": [
    {"name": "V1", "kind": "source", "nets": ["vcc", "gnd"]},
    {"name": "R1", "kind": "resistor", "nets": ["vcc", "mid"], "value": 330},
    {"name": "D1", "kind": "led", "nets": ["mid", "gnd"]},
]}


def problems_for(board_file):
    design = design_netlist(LED_DESIGN)
    built = built_netlist(load_circuit(f"built/{board_file}"))
    return check(design, built)


def codes(found):
    return [p.code for p in found]


def test_correct_circuit():
    assert problems_for("led_good.json") == []


def test_same_circuit_other_columns():
    assert problems_for("led_other_columns.json") == []


def test_swapped_resistor_legs_are_fine():
    assert problems_for("led_swapped_resistor.json") == []


def test_reversed_led():
    found = problems_for("led_backwards.json")
    assert codes(found) == ["reversed"]
    assert found[0].parts == ["D1"]


def test_leg_one_column_off():
    found = problems_for("led_gap.json")
    assert codes(found) == ["broken"]
    assert found[0].details["net"] == "mid"
    assert set(found[0].parts) == {"R1", "D1"}


def test_wire_joining_the_rails():
    found = problems_for("led_rails_shorted.json")
    assert codes(found) == ["supply_short"]   # reported alone, before anything else


def test_wrong_value():
    found = problems_for("led_wrong_value.json")
    assert codes(found) == ["value"]
    assert found[0].details["actual"] == 3300


def test_unknown_value():
    assert codes(problems_for("led_unknown_value.json")) == ["unknown_value"]


def test_missing_part():
    found = problems_for("led_missing.json")
    assert codes(found) == ["missing"]
    assert found[0].details["kind"] == "resistor"
