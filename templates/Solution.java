// Advent of Code {year} - Day {day}: {title}
// {url}

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

public class Solution {
    private static final String EXAMPLE = """
            {example}
            """;

    static String parseInput(String data) {
        return data;
    }

    static Object part1(String data) {
        var parsed = parseInput(data);
        return null;
    }

    static Object part2(String data) {
        var parsed = parseInput(data);
        return null;
    }

    public static void main(String[] args) throws IOException {
        var data = EXAMPLE;
        // var data = Files.readString(Path.of("input.txt"));
        System.out.println("Part 1: " + part1(data));
        System.out.println("Part 2: " + part2(data));
    }
}
