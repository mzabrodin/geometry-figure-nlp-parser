from typing import Optional


def fmt_list(float_list):
    return ", ".join([fmt(number) for number in float_list if number is not None])


def fmt(val: Optional[float], numbers: int = 2) -> str:
    return f"{val:.{numbers}f}" if val is not None else "-"


def fmt_segments(values, sides):
    if not values or None in values or not all(sides):
        return "Не розраховано"

    result = list()
    pairs = sorted(zip(sides, values), key=lambda x: x[0])
    for side, value in pairs:
        result.append(f"{fmt(side)} -> {fmt(value)}")

    return ", ".join(result)
