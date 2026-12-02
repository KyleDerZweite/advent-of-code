#!/usr/bin/env python3
"""
fetch_aoc.py - Fetch Advent of Code puzzle descriptions.

Downloads puzzle descriptions and optionally personal inputs for specified
years and days from adventofcode.com.

Usage:
    uv run --locked fetch_aoc.py --years 2015-2025
    uv run --locked fetch_aoc.py --years 2024,2025 --days 1-10
    uv run --locked fetch_aoc.py --years 2023 --force --delay 3

⚠️  IMPORTANT DISCLAIMER:
    This script is intended for PERSONAL USE ONLY to help organize your own
    Advent of Code solutions. Please be respectful of adventofcode.com servers.
    
    Advent of Code is a labor of love by Eric Wastl. If you enjoy it, please:
    - Don't hammer the servers with excessive requests
    - Consider supporting AoC: https://adventofcode.com/support
    - Read the about page: https://adventofcode.com/about
    
    Puzzle content is © Advent of Code / Eric Wastl and is NOT included in
    version control. Keep puzzle descriptions and inputs for personal reference.
"""

import argparse
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

try:
    import requests
    from bs4 import BeautifulSoup
    import html2text
except ImportError as e:
    print(f"Missing dependency: {e}")
    print("From the repository root, run: uv sync --locked")
    print("Then use: uv run --locked fetch_aoc.py --help")
    sys.exit(1)


# Configuration
AOC_BASE_URL = "https://adventofcode.com"
AOC_ABOUT_URL = "https://adventofcode.com/about"
AOC_SUPPORT_URL = "https://adventofcode.com/support"
USER_AGENT = "Mozilla/5.0 (X11; Fedora; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/109.0"
FIRST_AOC_YEAR = 2015
SOLUTION_EXTENSIONS = {"python": "py", "rust": "rs"}
CONFIRM_THRESHOLD_DAYS = 5  # Require confirmation when fetching more than this many days


def show_disclaimer_and_confirm(total_fetches: int, years: list[int], days: list[int]) -> bool:
    """
    Show disclaimer and request user confirmation for bulk fetches.
    Returns True if user confirms, False otherwise.
    """
    disclaimer = f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                           ⚠️  IMPORTANT NOTICE ⚠️                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Advent of Code is created and maintained by Eric Wastl as a labor of love.  ║
║  Please be respectful of the servers and don't abuse this tool.              ║
║                                                                              ║
║  • This script is for PERSONAL USE to organize your own AoC solutions        ║
║  • Puzzle content is © Advent of Code and should not be redistributed        ║
║  • Consider supporting AoC: {AOC_SUPPORT_URL:<43}      ║
║  • Learn more: {AOC_ABOUT_URL:<55}       ║
╚══════════════════════════════════════════════════════════════════════════════╝

📊 You are about to fetch up to {total_fetches} puzzle descriptions.
   Years: {min(years)}-{max(years)} ({len(years)} years)
   Days:  {min(days)}-{max(days)} ({len(days)} days per year)
"""
    print(disclaimer)
    
    try:
        response = input("Do you accept these terms and wish to continue? [y/N]: ").strip().lower()
        return response in ('y', 'yes')
    except (KeyboardInterrupt, EOFError):
        print("\nAborted.")
        return False


def parse_range(range_str: str) -> list[int]:
    """Parse a range string like '2015-2025' or '2024,2025' into a list of integers."""
    result = []
    for part in range_str.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-", 1)
            result.extend(range(int(start), int(end) + 1))
        else:
            result.append(int(part))
    return sorted(set(result))


def get_available_days(year: int) -> int:
    """Get the number of available days for a given year."""
    now = datetime.now()
    if year < now.year:
        return 25
    elif year == now.year and now.month == 12:
        return min(now.day, 25)
    elif year == now.year and now.month > 12:
        return 25
    else:
        return 0


def fetch_response(
    url: str, delay: float, session: str | None
) -> requests.Response | None:
    time.sleep(max(delay, 1.0))
    try:
        response = requests.get(
            url,
            headers={"User-Agent": USER_AGENT},
            cookies={"session": session} if session else None,
            timeout=30,
            allow_redirects=False,
        )
    except requests.RequestException as error:
        print(f"  Request failed ({type(error).__name__})")
        return None

    if response.status_code != 200:
        print(f"  HTTP {response.status_code}")
        return None
    return response


def puzzle_markdown(html: str, day: int) -> tuple[str, str] | None:
    soup = BeautifulSoup(html, "html.parser")
    articles = soup.find_all("article", class_="day-desc")
    if not articles:
        return None

    heading = articles[0].find("h2")
    title = f"Day {day}"
    if heading:
        title_match = re.fullmatch(r"--- Day \d+: (.+?) ---", heading.get_text(strip=True))
        if title_match:
            title = title_match.group(1)
            heading.decompose()

    converter = html2text.HTML2Text(baseurl=AOC_BASE_URL)
    converter.body_width = 0
    converter.ignore_images = True
    converter.backquote_code_style = True
    sections = []
    for article in articles:
        heading = article.find("h2")
        if heading and heading.get_text(strip=True) == "--- Part Two ---":
            heading.string = "Part Two"
        for code in article.find_all("code"):
            # Markdown code spans and fenced blocks render their contents literally.
            code.string = code.get_text()
        sections.append(converter.handle(str(article)).strip())
    return title, "\n\n".join(sections)


def fetch_puzzle(
    year: int, day: int, delay: float, session: str | None = None
) -> tuple[str, str] | None:
    response = fetch_response(f"{AOC_BASE_URL}/{year}/day/{day}", delay, session)
    if response is None:
        return None

    result = puzzle_markdown(response.text, day)
    if result is None:
        print("  No puzzle content found")
    return result


def example_input(markdown: str) -> str:
    part_one = markdown.split("\n## Part Two", 1)[0]
    blocks = re.findall(r"^```[^\n]*\n(.*?)^```[ \t]*$", part_one, re.MULTILINE | re.DOTALL)
    return blocks[0] if len(blocks) == 1 else ""


def render_template(
    template_path: Path, year: int, day: int, title: str, example: str = ""
) -> str:
    if template_path.suffix == ".py":
        title = title.replace("\\", "\\\\").replace('"', '\\"')
        example = example.replace("\\", "\\\\").replace('"', '\\"')
        example = '"""\\\n' + example + '"""'
    else:
        hashes = "#"
        while f'"{hashes}' in example:
            hashes += "#"
        example = f'r{hashes}"{example}"{hashes}'

    fields = {
        "year": str(year),
        "day": f"{day:02d}",
        "title": title,
        "url": f"{AOC_BASE_URL}/{year}/day/{day}",
        '"{example}"': example,
    }
    return re.sub(
        r'"\{example\}"|\{(year|day|title|url)\}',
        lambda match: fields[match.group(1) or match.group()],
        template_path.read_text(encoding="utf-8"),
    )


def create_solution(
    path: Path, template_path: Path, year: int, day: int, title: str, markdown: str
) -> None:
    if path.exists():
        return
    content = render_template(template_path, year, day, title, example_input(markdown))
    try:
        with path.open("x", encoding="utf-8") as file:
            file.write(content)
    except FileExistsError:
        return
    print(f"  Day {day:02d}: Created {path.name} from template")


def update_readme_day(year: int, year_dir: Path, day: int, title: str) -> None:
    """Update a single day's entry in an existing README.md."""
    readme_path = year_dir / "README.md"
    content = readme_path.read_text()
    dd = f"{day:02d}"
    
    # Pattern to match the day's row: | 04 | [Day 4](...) | ... | ... | ... |
    # or | 04 | [Some Title](...) | ... | ... | ... |
    pattern = rf"^\| {dd} \| \[.*?\]\({AOC_BASE_URL}/{year}/day/{day}\) \|(.*)$"
    
    # Build the new puzzle link with the title
    puzzle_link = f"[{title}]({AOC_BASE_URL}/{year}/day/{day})"
    
    # Find and replace the line
    new_content, matches = re.subn(
        pattern,
        lambda match: f"| {dd} | {puzzle_link} |{match.group(1)}",
        content,
        flags=re.MULTILINE
    )
    
    if not matches:
        table = re.search(
            r"^\| Day \| Puzzle \| Part 1 \| Part 2 \| Solution \|\n"
            r"\|[- |]+\|(?:\n\|[^\n]*\|)*",
            content,
            re.MULTILINE,
        )
        if not table:
            print(f"  ⚠ Could not find the progress table in {readme_path.name}")
            return
        position = table.end()
        for row in re.finditer(r"^\| ([0-9]{2}) \|", table.group(), re.MULTILINE):
            if int(row.group(1)) == day:
                return
            if int(row.group(1)) > day:
                position = table.start() + row.start() - 1
                break
        row_text = f"\n| {dd} | {puzzle_link} | | | [solution](day_{dd}/) |"
        new_content = content[:position] + row_text + content[position:]

    if new_content != content:
        readme_path.write_text(new_content)
        print(f"  📝 Updated README.md (Day {day}: {title})")


def create_readme(year: int, year_dir: Path, puzzles: dict[int, str]) -> None:
    """Create or update README.md for a year with puzzle links."""
    readme_path = year_dir / "README.md"

    # If README exists, update only the specific days
    if readme_path.exists():
        for day, title in puzzles.items():
            update_readme_day(year, year_dir, day, title)
        return

    # Build progress table for new README
    rows = []
    for day in range(1, 26):
        dd = f"{day:02d}"
        if day in puzzles:
            title = puzzles[day]
            puzzle_link = f"[{title}]({AOC_BASE_URL}/{year}/day/{day})"
            solution_link = f"[solution](day_{dd}/)"
        else:
            puzzle_link = f"[Day {day}]({AOC_BASE_URL}/{year}/day/{day})"
            solution_link = ""
        rows.append(f"| {dd} | {puzzle_link} | | | {solution_link} |")

    table = "\n".join(rows)

    content = f"""# Advent of Code {year} 🎄

My solutions for [Advent of Code {year}]({AOC_BASE_URL}/{year}).

## Progress

| Day | Puzzle | Part 1 | Part 2 | Solution |
|-----|--------|--------|--------|----------|
{table}

## Running Solutions

Each day's solution is in its own folder (`day_XX/`). To run a solution:

```bash
cd day_01
# Run with appropriate command for the language
```

## Structure

```
aoc_{year}/
├── README.md
├── day_01/
│   ├── 01.md        # Puzzle description (git-ignored)
│   ├── input.txt    # Puzzle input (git-ignored)
│   └── solution.*   # Solution file
└── ...
```

## Legal Notice

Puzzle text and descriptions are © Advent of Code and are not included in this repository.
Links are provided to the original puzzles on [adventofcode.com]({AOC_BASE_URL}/{year}).
Input files are personal and git-ignored.

## Disclaimer

The docstrings and comments in the solution files were mostly generated with the assistance of AI (GitHub Copilot).
"""

    readme_path.write_text(content)
    print(f"  📝 Created README.md")


def main():
    parser = argparse.ArgumentParser(
        description="Fetch Advent of Code puzzle descriptions",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  uv run --locked fetch_aoc.py --years 2015-2025
  uv run --locked fetch_aoc.py --years 2024,2025 --days 1-10
  uv run --locked fetch_aoc.py --years 2023 --force --delay 3
  uv run --locked fetch_aoc.py --years 2015-2025 --dry-run
        """,
    )
    parser.add_argument(
        "--years",
        required=True,
        help="Years to fetch (e.g., '2015-2025' or '2024,2025')",
    )
    parser.add_argument(
        "--days",
        default="1-25",
        help="Days to fetch (e.g., '1-25' or '1,2,3'). Default: 1-25",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing puzzle description files",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=4.0,
        help="Delay before each request in seconds. Default: 4.0",
    )
    parser.add_argument(
        "--input",
        action="store_true",
        help="Also download missing personal inputs using AOC_SESSION",
    )
    parser.add_argument(
        "--language",
        choices=SOLUTION_EXTENSIONS,
        help="Create a starter file for the chosen solution language",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be fetched without writing files",
    )
    parser.add_argument(
        "-y", "--yes",
        action="store_true",
        help="Skip confirmation prompt (use responsibly)",
    )

    args = parser.parse_args()
    session = os.environ.get("AOC_SESSION", "").strip() or None
    if args.input and not args.dry_run and not session:
        parser.error("--input requires the AOC_SESSION environment variable")

    # Parse years and days
    years = parse_range(args.years)
    days = parse_range(args.days)

    # Validate years
    current_year = datetime.now().year
    years = [y for y in years if FIRST_AOC_YEAR <= y <= current_year]
    if not years:
        print(f"No valid years specified. AoC runs from {FIRST_AOC_YEAR} to {current_year}.")
        sys.exit(1)

    # Validate days
    days = [d for d in days if 1 <= d <= 25]
    if not days:
        print("No valid days specified. Days must be 1-25.")
        sys.exit(1)

    # Get repo root (where this script is located)
    repo_root = Path(__file__).parent.resolve()
    extension = SOLUTION_EXTENSIONS.get(args.language)
    template_path = repo_root / "templates" / f"template.{extension}" if extension else None

    # Calculate total potential fetches and show confirmation if needed
    total_potential_fetches = len(years) * len(days)
    needs_confirmation = (
        not args.yes 
        and not args.dry_run 
        and (len(days) > CONFIRM_THRESHOLD_DAYS or len(years) > 1)
    )
    
    if needs_confirmation:
        if not show_disclaimer_and_confirm(total_potential_fetches, years, days):
            print("\n❌ Operation cancelled.")
            sys.exit(0)
        print()  # Add spacing after confirmation

    # Stats
    stats = {"fetched": 0, "skipped": 0, "failed": 0, "created_dirs": 0}

    print(f"🎄 Advent of Code Puzzle Fetcher")
    print(f"   Years: {min(years)}-{max(years)} ({len(years)} years)")
    print(f"   Days: {min(days)}-{max(days)} ({len(days)} days)")
    print(f"   Delay: {args.delay}s between requests")
    if args.dry_run:
        print(f"   Mode: DRY RUN (no files will be written)")
    if args.force:
        print(f"   Mode: FORCE (overwriting existing files)")
    print()

    for year in years:
        print(f"📅 Year {year}")

        # Check available days
        available = get_available_days(year)
        if available == 0:
            print(f"  ⏭ No puzzles available yet for {year}")
            continue

        year_dir = repo_root / f"aoc_{year}"
        puzzles_fetched: dict[int, str] = {}

        # Create year directory if needed
        if not year_dir.exists():
            if not args.dry_run:
                year_dir.mkdir(parents=True)
                stats["created_dirs"] += 1
            print(f"  📁 Created aoc_{year}/")

        for day in days:
            if day > available:
                print(f"  ⏭ Day {day:02d}: Not yet available")
                continue

            dd = f"{day:02d}"
            day_dir = year_dir / f"day_{dd}"
            md_file = day_dir / f"{dd}.md"
            solution_file = day_dir / f"solution.{extension}" if extension else None
            if args.dry_run and solution_file and not solution_file.exists():
                print(f"  Day {dd}: Would create {solution_file.name} from template")

            input_file = day_dir / "input.txt"
            if args.input and not input_file.exists():
                if args.dry_run:
                    print(f"  Day {dd}: Would fetch personal input")
                else:
                    response = fetch_response(
                        f"{AOC_BASE_URL}/{year}/day/{day}/input", args.delay, session
                    )
                    if (
                        response is None
                        or not response.headers.get("Content-Type", "").startswith("text/plain")
                        or not response.content.strip()
                    ):
                        print(f"  Day {dd}: Could not fetch personal input")
                        stats["failed"] += 1
                        continue

                    day_dir.mkdir(parents=True, exist_ok=True)
                    with input_file.open("xb") as file:
                        file.write(response.content)
                    print(f"  Day {dd}: Saved personal input")

            # Check if file exists
            if md_file.exists() and not args.force:
                print(f"  ⏭ Day {dd}: Already exists (use --force to overwrite)")
                stats["skipped"] += 1
                if not args.dry_run:
                    existing = md_file.read_text(encoding="utf-8")
                    title_match = re.search(rf"^# Day 0?{day}: (.+)$", existing, re.MULTILINE)
                    if title_match:
                        puzzles_fetched[day] = title_match.group(1)
                    if solution_file and template_path:
                        title = puzzles_fetched.get(day, "Untitled puzzle")
                        create_solution(solution_file, template_path, year, day, title, existing)
                continue

            if args.dry_run:
                print(f"  🔍 Day {dd}: Would fetch")
                stats["fetched"] += 1
                continue

            print(f"  🔄 Day {dd}: Fetching...", end="", flush=True)
            result = fetch_puzzle(year, day, args.delay, session)

            if result is None:
                stats["failed"] += 1
                continue

            title, content = result
            puzzles_fetched[day] = title

            # Create day directory
            if not day_dir.exists():
                day_dir.mkdir(parents=True)
                stats["created_dirs"] += 1

            # Write puzzle file
            fetch_date = datetime.now().strftime("%Y-%m-%d")
            file_content = f"""<!-- Fetched from {AOC_BASE_URL}/{year}/day/{day} on {fetch_date} -->

# Day {day}: {title}

{content}
"""
            md_file.write_text(file_content)
            if solution_file and template_path:
                create_solution(solution_file, template_path, year, day, title, content)
            print(f"\r  ✓ Day {dd}: {title}")
            stats["fetched"] += 1

        # Create/update README for this year
        if puzzles_fetched and not args.dry_run:
            create_readme(year, year_dir, puzzles_fetched)

        print()

    # Summary
    print("=" * 50)
    print(f"📊 Summary:")
    print(f"   Fetched: {stats['fetched']}")
    print(f"   Skipped: {stats['skipped']}")
    print(f"   Failed:  {stats['failed']}")
    print(f"   Directories created: {stats['created_dirs']}")

    if stats["failed"]:
        sys.exit(1)

    if args.dry_run:
        print("\n💡 This was a dry run. No files were written.")
        print("   Remove --dry-run to actually fetch and save puzzles.")


if __name__ == "__main__":
    main()
