"""XML memory dump for the virtual machine."""

import xml.etree.ElementTree as xml
from pathlib import Path

from .vm import MAX_DUMP_CELLS, Memory


def write_dump(memory: Memory, path: str, start: int, end: int) -> None:
    """Write inclusive byte addresses and values as XML."""
    if start > end:
        raise ValueError("Dump start must not be greater than end")
    Memory.check(start)
    Memory.check(end)
    if end - start + 1 > MAX_DUMP_CELLS:
        raise ValueError(
            f"Dump cannot contain more than {MAX_DUMP_CELLS} bytes"
        )
    root = xml.Element("memory", start=str(start), end=str(end))
    for address in range(start, end + 1):
        cell = xml.SubElement(root, "cell", address=str(address))
        cell.text = str(memory.read_byte(address))
    tree = xml.ElementTree(root)
    xml.indent(tree, space="  ")
    tree.write(Path(path), encoding="utf-8", xml_declaration=True)
