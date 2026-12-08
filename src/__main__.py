"""Command-line interface for the assembler and interpreter."""

import argparse
import sys
from pathlib import Path

from .assembler import AssemblyError, assemble, load_source


def make_parser() -> argparse.ArgumentParser:
    """Create the command-line parser."""
    parser = argparse.ArgumentParser(description="Variant 18 educational VM")
    sub = parser.add_subparsers(dest="command", required=True)
    asm = sub.add_parser("assemble", help="assemble a YAML program")
    asm.add_argument("source", help="YAML source file")
    asm.add_argument("output", help="binary output file")
    asm.add_argument("--test", action="store_true", help="show encoded instructions")
    return parser


def assemble_cli(args: argparse.Namespace) -> None:
    """Assemble the input file and write the resulting bytes."""
    if Path(args.source).resolve() == Path(args.output).resolve():
        raise ValueError("Source and output must be different files")
    instructions = load_source(args.source)
    data = assemble(instructions)
    Path(args.output).write_bytes(data)
    if args.test:
        for index, item in enumerate(instructions):
            raw = data[index * 4:index * 4 + 4].hex(" ").upper()
            print(f"{index + 1}: {item.op} {item.arg} -> {raw}")
        print(f"Instructions: {len(instructions)}; bytes: {len(data)}")


def main() -> int:
    """Execute a subcommand and return a suitable process status."""
    args = make_parser().parse_args()
    try:
        assemble_cli(args)
    except (AssemblyError, ValueError, OSError, UnicodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
