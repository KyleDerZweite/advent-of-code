//! Advent of Code {year} - Day {day}: {title}
//! {url}

use std::{fs, io, path::Path};

fn part1(_data: &str) -> i64 {
    todo!()
}

fn part2(_data: &str) -> i64 {
    todo!()
}

fn main() -> io::Result<()> {
    let input_path = Path::new(file!()).with_file_name("input.txt");
    let data = fs::read_to_string(input_path)?;
    println!("Part 1: {}", part1(&data));
    println!("Part 2: {}", part2(&data));
    Ok(())
}

#[cfg(test)]
mod tests {
    #[test]
    #[ignore = "add the example input and expected answers"]
    fn example() {
        todo!()
    }
}
