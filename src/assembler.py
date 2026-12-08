"""Parse and validate assembly source in YAML format."""

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class CommandSpec:
    """Opcode and operand width for one instruction."""

    opcode: int
    width: int


@dataclass(frozen=True)
class Instruction:
    """An instruction with a validated operand."""

    op: str
    arg: int


SPECS = {
    "const": CommandSpec(12, 22),
    "load": CommandSpec(0, 9),
    "store": CommandSpec(7, 26),
    "xor": CommandSpec(11, 26),
}


class AssemblyError(ValueError):
    """An invalid assembly source or machine instruction."""


def parse_source(text: str) -> list[Instruction]:
    """Parse a YAML list of mappings with op and arg fields."""
    try:
        source = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise AssemblyError(f"Invalid YAML: {exc}") from exc
    if not isinstance(source, list) or not source:
        raise AssemblyError("Source must be a non-empty YAML list")
    return [_parse_item(item, index) for index, item in enumerate(source, 1)]


def _parse_item(item: object, index: int) -> Instruction:
    """Validate one instruction and its operand."""
    if not isinstance(item, dict) or set(item) != {"op", "arg"}:
        raise AssemblyError(f"Instruction {index}: expected op and arg")
    op, arg = item["op"], item["arg"]
    if not isinstance(op, str) or op not in SPECS:
        raise AssemblyError(f"Instruction {index}: unknown op {op!r}")
    if type(arg) is not int or not 0 <= arg < (1 << SPECS[op].width):
        raise AssemblyError(f"Instruction {index}: invalid operand {arg!r}")
    return Instruction(op, arg)


def load_source(path: str) -> list[Instruction]:
    """Read and parse a UTF-8 source file."""
    return parse_source(Path(path).read_text(encoding="utf-8"))
