from __future__ import annotations

import argparse
from pathlib import Path

from chgksuite_xlsx_answer_exporter.exporter import export_answers


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create an XLSX answer file from a 4s file."
    )
    parser.add_argument("input", type=Path, help="Input .4s file")
    parser.add_argument(
        "output",
        nargs="?",
        type=Path,
        help="Output .xlsx file. Defaults to the input path with .xlsx suffix.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_path = export_answers(args.input, args.output)
    print(output_path)


if __name__ == "__main__":
    main()

