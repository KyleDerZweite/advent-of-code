"""Advent of Code 2026 - Day 01: Dusty Shed
https://adventofcode.com/2026/day/1
"""

from pathlib import Path


INPUT_PATH = Path(__file__).with_name("input.txt")


def part1(data: str) -> int | str:
    raise NotImplementedError


def part2(data: str) -> int | str:
    raise NotImplementedError


def test() -> None:
    # Add the example input and expected answers here.
    raise NotImplementedError


def main() -> None:
    data = INPUT_PATH.read_text(encoding="utf-8")
    print(f"Part 1: {part1(data)}")
    print(f"Part 2: {part2(data)}")


if __name__ == "__main__":
    main()
