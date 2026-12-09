"""Tests for the virtual machine and XML dump."""

import tempfile
import unittest
import xml.etree.ElementTree as xml
from pathlib import Path

from src.assembler import assemble, load_source, parse_source
from src.dump import write_dump
from src.vm import MEMORY_SIZE, Machine, Memory


class MachineTests(unittest.TestCase):
    def test_copy(self):
        machine = Machine(assemble(load_source("examples/copy.yaml")))
        machine.run()
        self.assertEqual(machine.memory.read_word(1000), 12345)
        self.assertEqual(machine.memory.read_word(1100), 12345)
        self.assertEqual(machine.steps, 5)

    def test_read_offset(self):
        program = "- {op: const, arg: 77}\n- {op: store, arg: 103}\n" \
                  "- {op: const, arg: 100}\n- {op: load, arg: 3}"
        machine = Machine(assemble(parse_source(program)))
        machine.run()
        self.assertEqual(machine.accumulator, 77)

    def test_unified_memory_self_modification(self):
        """Check that the VM executes the overwritten instruction const 9."""
        program = "- {op: const, arg: 156}\n- {op: store, arg: 8}\n" \
                  "- {op: const, arg: 0}"
        machine = Machine(assemble(parse_source(program)))
        machine.run()
        self.assertEqual(machine.accumulator, 9)

    def test_bounds_and_binary_length(self):
        with self.assertRaises(ValueError):
            Memory(b"").read_word(MEMORY_SIZE - 3)
        for binary in (b"", b"123"):
            with self.subTest(binary=binary), self.assertRaises(ValueError):
                Machine(binary)

    def test_dump_inclusive(self):
        memory = Memory(b"\x01\x02")
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "dump.xml")
            write_dump(memory, path, 0, 2)
            root = xml.parse(path).getroot()
            self.assertEqual([(c.get("address"), c.text) for c in root],
                             [("0", "1"), ("1", "2"), ("2", "0")])
            with self.assertRaises(ValueError):
                write_dump(memory, path, 3, 2)

    def test_xor_and_write_back(self):
        source = ("- {op: const, arg: 170}\n- {op: store, arg: 1000}\n"
                  "- {op: const, arg: 204}\n- {op: xor, arg: 1000}\n"
                  "- {op: store, arg: 1100}")
        machine = Machine(assemble(parse_source(source)))
        machine.run()
        self.assertEqual(machine.accumulator, 102)
        self.assertEqual(machine.memory.read_word(1100), 102)

    def test_uninitialized_memory_is_zero(self):
        memory = Memory(b"")
        self.assertEqual(memory.read_word(2000), 0)
