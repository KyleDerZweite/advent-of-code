"""Advent of Code {year} - Day {day}: {title}
{url}
"""

from pathlib import Path


INPUT_PATH = Path(__file__).with_name("input.txt")
EXAMPLE = "{example}"


def parse_input(data):
    return data


def part1(data):
    data = parse_input(data)


def part2(data):
    data = parse_input(data)


def main():
    data = EXAMPLE
    # data = INPUT_PATH.read_text(encoding="utf-8")
    print("Part 1:", part1(data))
    print("Part 2:", part2(data))


if __name__ == "__main__":
    main()
