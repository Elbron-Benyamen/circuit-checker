"""What each kind of part is, and checks that a typed-in file makes sense."""

from circuit.breadboard import hole_to_node

# How many legs each kind of part has.
PIN_COUNT = {
    "source": 2, "resistor": 2, "led": 2, "diode": 2,
    "capacitor": 2, "cap_pol": 2, "inductor": 2, "pot": 3,
}

# Parts whose legs can be read in reverse order without changing the circuit.
# Reversing a pot's pin list keeps the wiper (the middle pin) in the middle,
# so swapping its two ends counts as "the same" too.
SYMMETRIC = {"resistor", "capacitor", "inductor", "pot"}

# Parts that only work one way round.
POLARISED = {"led", "diode", "cap_pol", "source"}

# Parts whose value we compare, and the unit used in messages.
UNITS = {"resistor": "ohms", "pot": "ohms", "capacitor": "F",
         "cap_pol": "F", "inductor": "H"}


def validate(parts, key):
    """
    Check a list of parts loaded from JSON. key is "nets" for a design file
    and "holes" for a built file. Raises ValueError with a clear message.
    """
    if not isinstance(parts, list) or not parts:
        raise ValueError("the file needs a non-empty list called 'parts'")
    seen = set()
    for part in parts:
        name, kind = part.get("name"), part.get("kind")
        if not name:
            raise ValueError(f"a part has no name: {part}")
        if name in seen:
            raise ValueError(f"two parts are called {name}")
        seen.add(name)
        if kind not in PIN_COUNT:
            raise ValueError(f"{name}: unknown kind {kind!r}")
        pins = part.get(key, [])
        if len(pins) != PIN_COUNT[kind]:
            raise ValueError(f"{name}: a {kind} needs {PIN_COUNT[kind]} {key}, "
                             f"got {len(pins)}")
        if key == "holes":
            for hole in pins:
                check_hole(hole, name)
        value = part.get("value")
        if value is not None and not isinstance(value, (int, float)):
            raise ValueError(f"{name}: value must be a number, got {value!r}")


def validate_wires(wires):
    """Each wire must be a pair of real hole names."""
    for wire in wires:
        if len(wire) != 2:
            raise ValueError(f"a wire needs exactly two holes: {wire}")
        for hole in wire:
            check_hole(hole, f"wire {wire}")


def check_hole(hole, owner):
    """Raise a clear error if hole is not a real hole name."""
    try:
        hole_to_node(hole)
    except (ValueError, IndexError):
        raise ValueError(f"{owner}: {hole!r} is not a hole name") from None

