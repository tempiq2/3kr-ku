"""Command-line interface for the assembler and interpreter."""

import argparse
import sys
from pathlib import Path

from .assembler import INSTRUCTION_SIZE, AssemblyError, assemble, load_source
from .dump import write_dump
from .vm import Machine


def make_parser() -> argparse.ArgumentParser:
    """Create the command-line parser."""
    parser = argparse.ArgumentParser(description="Variant 18 educational VM")
    sub = parser.add_subparsers(dest="command", required=True)
    asm = sub.add_parser("assemble", help="assemble a YAML program")
    asm.add_argument("source", help="YAML source file")
    asm.add_argument("output", help="binary output file")
    asm.add_argument(
        "--test", action="store_true", help="show encoded instructions"
    )
    run = sub.add_parser("run", help="execute a binary program")
    run.add_argument("binary", help="binary program file")
    run.add_argument("output", help="XML memory dump file")
    run.add_argument(
        "--start", required=True, type=int, help="first byte address"
    )
    run.add_argument(
        "--end", required=True, type=int, help="last byte address (inclusive)"
    )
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
            offset = index * INSTRUCTION_SIZE
            raw = data[offset:offset + INSTRUCTION_SIZE].hex(" ").upper()
            print(f"{index + 1}: {item.op} {item.arg} -> {raw}")
        print(f"Instructions: {len(instructions)}; bytes: {len(data)}")


def run_cli(args: argparse.Namespace) -> None:
    """Execute the program and write the selected XML memory range."""
    if Path(args.binary).resolve() == Path(args.output).resolve():
        raise ValueError("Binary and output must be different files")
    machine = Machine(Path(args.binary).read_bytes())
    machine.run()
    write_dump(machine.memory, args.output, args.start, args.end)
    print(f"Instructions executed: {machine.steps}; dump: {args.output}")


def main() -> int:
    """Execute a subcommand and return a suitable process status."""
    args = make_parser().parse_args()
    try:
        if args.command == "assemble":
            assemble_cli(args)
        else:
            run_cli(args)
    except (AssemblyError, ValueError, OSError, UnicodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
