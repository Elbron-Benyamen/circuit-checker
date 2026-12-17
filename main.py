"""
Check a built breadboard against its design.

    python main.py designs/led.json built/led_backwards.json
"""

import argparse
import sys

from circuit.breadboard import load_circuit
from circuit.compare import check
from circuit.explain import report
from circuit.netlist import built_netlist, design_netlist


def run(design_file, built_file):
    """Load both files, compare them, and return the text to show."""
    design = design_netlist(load_circuit(design_file))
    built = built_netlist(load_circuit(built_file))
    return report(check(design, built))


def main():
    parser = argparse.ArgumentParser(description="Check a breadboard against its design")
    parser.add_argument("design", help="design JSON, e.g. designs/led.json")
    parser.add_argument("built", help="built JSON, e.g. built/led_good.json")
    args = parser.parse_args()
    try:
        print(run(args.design, args.built))
    except (ValueError, FileNotFoundError) as error:
        print(f"Problem with the input files: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
