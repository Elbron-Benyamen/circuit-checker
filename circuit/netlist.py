"""Turn the two kinds of JSON file into netlists the checker can compare."""

from dataclasses import dataclass, field

from circuit.breadboard import hole_to_node, merge_wires
from circuit.components import validate, validate_wires


@dataclass
class Netlist:
    parts: list                                 # (name, kind, [node per pin])
    values: dict = field(default_factory=dict)  # name -> value, or None if unknown
    holes: dict = field(default_factory=dict)   # name -> [hole per pin] (built only)


def design_netlist(design):
    """The design file already names nets, so just reshape it."""
    parts = design.get("parts")
    validate(parts, "nets")
    return Netlist(
        parts=[(p["name"], p["kind"], list(p["nets"])) for p in parts],
        values={p["name"]: p.get("value") for p in parts},
    )


def built_netlist(built):
    """
    The built file names holes. Merge every wire first, then replace each
    leg's hole with the root of its merged node, so two legs share a node
    exactly when they are electrically joined.
    """
    parts = built.get("parts")
    validate(parts, "holes")
    wires = built.get("wires", [])
    validate_wires(wires)
    uf = merge_wires(wires)  # all wires must be merged BEFORE any find
    return Netlist(
        parts=[(p["name"], p["kind"],
                [uf.find(hole_to_node(h)) for h in p["holes"]]) for p in parts],
        values={p["name"]: p.get("value") for p in parts},
        holes={p["name"]: list(p["holes"]) for p in parts},
    )

