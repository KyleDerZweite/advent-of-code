"""Advent of Code 2026 - Day 02: Fulminating Farmland
https://adventofcode.com/2026/day/2
"""

from pathlib import Path


INPUT_PATH = Path(__file__).with_name("input.txt")
EXAMPLE = "obbvb"
PATTERN = ["r", "o", "y", "g", "b", "v"]


def parse_input(data):
    return data.strip()


def part1(data):
    data = parse_input(data)

    total_distance = 0
    current_index = 0

    for char in data:
        while True:
            current_index = (current_index + 1) % len(PATTERN)
            total_distance += 1
            if char == PATTERN[current_index]:
                break

    return total_distance


def part2(data):
    data = parse_input(data)

    total_distance = 0
    current_index = 0
    counts = {char: data.count(char) for char in set(data)}

    for _ in range(len(counts)):
        for distance in range(len(PATTERN), 0, -1):
            next_index = (current_index + distance) % len(PATTERN)
            color = PATTERN[next_index]
            if color in counts:
                count = counts.pop(color)
                total_distance += distance + (count - 1) * len(PATTERN)
                current_index = next_index
                break

    return total_distance


def main():
    # data = EXAMPLE
    data = INPUT_PATH.read_text(encoding="utf-8")
    print("Part 1:", part1(data))
    print("Part 2:", part2(data))


if __name__ == "__main__":
    main()
