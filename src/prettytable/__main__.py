from __future__ import annotations

import argparse
import io
import sys

from prettytable import PrettyTable, TableStyle, from_csv
from prettytable.colortable import ColorTable, Theme, Themes

FIELD_NAMES = ["City name", "Area", "Population", "Annual Rainfall"]
ROWS = [
    ["Adelaide", 1295, 1158259, 600.5],
    ["Brisbane", 5905, 1857594, 1146.4],
    ["Darwin", 112, 120900, 1714.7],
    ["Hobart", 1357, 205556, 619.5],
    ["Melbourne", 1566, 3806092, 646.9],
    ["Perth", 5386, 1554769, 869.4],
    ["Sydney", 2058, 4336374, 1214.8],
]

# Map of user-facing style names to TableStyle enum values
STYLE_NAMES: dict[str, TableStyle] = {
    style.name.lower(): style for style in TableStyle
}


def build_demo_table() -> PrettyTable:
    """Build the demo PrettyTable with sample city data."""
    table = PrettyTable()
    table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            table.add_row(row, divider=True)
        else:
            table.add_row(row)
    return table


def build_demo_color_table() -> ColorTable:
    """Build the demo ColorTable with sample city data."""
    table = ColorTable()
    table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            table.add_row(row, divider=True)
        else:
            table.add_row(row)
    return table


def run_demo() -> None:
    """Run the full demo showing all styles and color themes."""
    table = build_demo_table()

    for style in TableStyle:
        print("PrettyTable style:", style.name)
        print()
        table.set_style(style)
        print(table)
        print()

    color_table = build_demo_color_table()

    for name, theme in vars(Themes).items():
        if isinstance(theme, Theme):
            print("ColorTable theme:", name)
            print()
            color_table.theme = theme
            print(color_table)
            print()


def read_table_from_stdin(style: str | None = None) -> PrettyTable:
    """Read CSV data from stdin and return a PrettyTable.

    Arguments:
        style: Optional style name to apply to the table
    """
    data = sys.stdin.read()
    if not data.strip():
        msg = "No data provided on stdin"
        raise SystemExit(msg)

    table = from_csv(io.StringIO(data))

    if style is not None:
        resolved = STYLE_NAMES.get(style.lower())
        if resolved is None:
            valid = ", ".join(sorted(STYLE_NAMES.keys()))
            msg = f"Unknown style '{style}'. Valid styles: {valid}"
            raise SystemExit(msg)
        table.set_style(resolved)

    return table


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the prettytable CLI."""
    parser = argparse.ArgumentParser(
        prog="prettytable",
        description="Display tabular data in a variety of formats and styles.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        default=False,
        help="Run the built-in demo showing all table styles and color themes.",
    )
    parser.add_argument(
        "--style",
        type=str,
        default=None,
        choices=sorted(STYLE_NAMES.keys()),
        help="Table style to apply (e.g., markdown, rst, single_border).",
    )
    parser.add_argument(
        "--output-format",
        type=str,
        default="text",
        choices=["text", "html", "json", "csv", "latex", "mediawiki", "rst"],
        help="Output format for the table (default: text).",
    )
    parser.add_argument(
        "--title",
        type=str,
        default=None,
        help="Optional title for the table.",
    )
    parser.add_argument(
        "--align",
        type=str,
        default=None,
        choices=["l", "c", "r"],
        help="Default column alignment: l(eft), c(enter), r(ight).",
    )
    parser.add_argument(
        "--sort-by",
        type=str,
        default=None,
        help="Name of the column to sort by.",
    )
    parser.add_argument(
        "--no-header",
        action="store_true",
        default=False,
        help="Hide the header row.",
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    """Main entry point for the prettytable CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.demo:
        run_demo()
        return

    # If stdin is a TTY (no piped data), run the demo by default
    if sys.stdin.isatty():
        run_demo()
        return

    # Read CSV from stdin
    table = read_table_from_stdin(style=args.style)

    if args.title:
        table.title = args.title
    if args.align:
        table.align = args.align
    if args.sort_by:
        table.sortby = args.sort_by
    if args.no_header:
        table.header = False

    print(table.get_formatted_string(args.output_format))


if __name__ == "__main__":
    main()
