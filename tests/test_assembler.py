"""Tests for the YAML assembler."""

import unittest

from src.assembler import AssemblyError, parse_source


class ParseTests(unittest.TestCase):
    def test_valid_instructions(self):
        source = "- {op: const, arg: 716}\n- {op: load, arg: 95}"
        instructions = parse_source(source)
        self.assertEqual([(x.op, x.arg) for x in instructions],
                         [("const", 716), ("load", 95)])

    def test_invalid_sources(self):
        for text in ("[]", "- {op: missing, arg: 0}",
                     "- {op: load, arg: 512}", "- {op: const, arg: true}",
                     "- {op: store, arg: -1}", "- {op: xor}"):
            with self.subTest(text=text), self.assertRaises(AssemblyError):
                parse_source(text)


class EncodingTests(unittest.TestCase):
    def test_examples_from_assignment(self):
        from src.assembler import assemble, decode_instruction
        source = "- {op: const, arg: 716}\n- {op: load, arg: 95}\n" \
                 "- {op: store, arg: 213}\n- {op: xor, arg: 967}"
        instructions = parse_source(source)
        data = assemble(instructions)
        self.assertEqual(data.hex(" ").upper(),
                         "CC 2C 00 00 F0 05 00 00 57 0D 00 00 7B 3C 00 00")
        self.assertEqual([decode_instruction(data[i:i + 4])
                          for i in range(0, len(data), 4)], instructions)

    def test_bad_binary(self):
        from src.assembler import decode_instruction
        for data in (b"", bytes([1, 0, 0, 0]), bytes([0, 0, 128, 0])):
            with self.subTest(data=data), self.assertRaises(AssemblyError):
                decode_instruction(data)
