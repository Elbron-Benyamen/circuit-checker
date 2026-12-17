"""All the wording. Change messages here without touching any detection logic."""

ADVICE = {
    "supply_short": (
        "The supply {part} is shorted: its + and - ({where}) are joined.",
        "Current flows straight from + to - with nothing to limit it, "
        "which can overheat wires or damage the supply.",
        "Disconnect power first, then find the wire or part joining the two rails.",
    ),
    "missing": (
        "Expected {want} {kind}(s) but found {have}.",
        "Every part in the design has a job, so the circuit cannot work as drawn.",
        "Add the missing {kind}.",
    ),
    "extra": (
        "Expected {want} {kind}(s) but found {have}.",
        "An extra part changes the circuit from the design.",
        "Remove the extra {kind}, or check the design file.",
    ),
    "short": (
        "{groups} are joined on {node}, but should not be.",
        "Joining separate nets changes the circuit and can bypass a part completely.",
        "Move one group to a free column.",
    ),
    "broken": (
        "{groups} should be joined (net {net}) but are not.",
        "With a gap, no current can flow along this path.",
        "Move a leg into the same strip, or add a jumper wire between them.",
    ),
    "reversed": (
        "{part} is in backwards.",
        "This part ({kind}) only conducts one way round, so it will not work.",
        "Swap its two legs.",
    ),
    "value": (
        "{part} is {actual} {unit}, expected {expected} {unit}.",
        "Currents and voltages will differ from the design.",
        "Replace it with a {expected} {unit} {kind}.",
    ),
    "unknown_value": (
        "I can't tell the value of {part}.",
        "If it is the wrong value, the circuit will not behave as designed.",
        "Read its markings or measure it, then add \"value\" to the built file.",
    ),
}


def tidy(details):
    """Turn raw details into text that reads well inside a sentence."""
    out = dict(details)
    if "groups" in out:  # list of lists of pin texts -> "A, B and C, D"
        out["groups"] = " | ".join(", ".join(g) for g in out["groups"])
    for key in ("expected", "actual"):
        if isinstance(out.get(key), (int, float)):
            out[key] = f"{out[key]:g}"  # 330.0 -> 330
    return out


def render(problem):
    """One Problem -> a three line What / Why / Fix message."""
    details = tidy(problem.details)
    what, why, fix = (t.format(**details) for t in ADVICE[problem.code])
    return f"What: {what}\nWhy:  {why}\nFix:  {fix}"


def report(problems):
    """The full text shown to the user."""
    if not problems:
        return "Circuit is correct."
    return "\n\n".join(f"{n}. {render(p)}" for n, p in enumerate(problems, start=1))
