//! Advent of Code {year} - Day {day}: {title}
//! {url}

const EXAMPLE: &str = "{example}";

fn parse_input(data: &str) -> &str {
    data
}

fn part1(data: &str) -> Option<i64> {
    let _data = parse_input(data);
    None
}

fn part2(data: &str) -> Option<i64> {
    let _data = parse_input(data);
    None
}

fn main() {
    let data = EXAMPLE;
    // let data = &std::fs::read_to_string("input.txt").expect("Could not read input.txt");

    if let Some(answer) = part1(data) {
        println!("Part 1: {answer}");
    }
    if let Some(answer) = part2(data) {
        println!("Part 2: {answer}");
    }
}
