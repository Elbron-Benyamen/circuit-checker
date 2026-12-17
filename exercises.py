def total_series(resistors: list[float]) -> float:
    return sum(resistors)

def parallel(resistors: list[float]):
    return 1 / sum(1 / r for r in resistors)

def parse_hole(hole):
    return hole[0], int(hole[1:])

def bands_to_ohms(first, second, multiplier):
    colour = {"black": 0, "brown": 1, "red": 2, "orange": 3, "yellow": 4, 
         "green": 5, "blue": 6, "violet": 7, "grey": 8, "white": 9, }
    return (colour[first] * 10 + colour[second]) * 10 ** colour[multiplier]

