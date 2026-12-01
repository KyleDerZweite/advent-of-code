"""Advent of Code 2026 - Day 01: Dusty Shed
https://adventofcode.com/2026/day/1
"""

from pathlib import Path


INPUT_PATH = Path(__file__).with_name("input.txt")
EXAMPLE = """\
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""


def parse_input(data):
    data = data.splitlines()
    return data


def part1(data):
    data = parse_input(data)

    data_hash_map = {}
    for i in data:
        if i in data_hash_map:
            data_hash_map[i] += 1
        else:
            data_hash_map[i] = 1

    top_three = sorted(data_hash_map.items(), key=lambda x: x[1], reverse=True)[:3]
    # Multiply the top three values together
    result = 1
    for key, _ in top_three:
        result *= int(key)
    return result


def part2(data):
    data = parse_input(data)

    data_hash_map = {}
    for i in data:
        if i in data_hash_map:
            data_hash_map[i] += 1
        else:
            data_hash_map[i] = 1

    top_three = sorted(data_hash_map.items(), key=lambda x: x[1])[:3]
    # Multiply the last three values together
    result = 1
    for key, _ in top_three:
        result *= int(key)
    return result


def main():
    # data = EXAMPLE
    data = INPUT_PATH.read_text(encoding="utf-8")
    print("Part 1:", part1(data))
    print("Part 2:", part2(data))


if __name__ == "__main__":
    main()
