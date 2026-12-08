"""Tests for the YAML assembler."""

import unittest

from src.assembler import AssemblyError, parse_source


class ParseTests(unittest.TestCase):
    def test_valid_instructions(self):
        instructions = parse_source("- {op: const, arg: 716}\n- {op: load, arg: 95}")
        self.assertEqual([(x.op, x.arg) for x in instructions],
                         [("const", 716), ("load", 95)])

    def test_invalid_sources(self):
        for text in ("[]", "- {op: missing, arg: 0}",
                     "- {op: load, arg: 512}", "- {op: const, arg: true}",
                     "- {op: store, arg: -1}", "- {op: xor}"):
            with self.subTest(text=text), self.assertRaises(AssemblyError):
                parse_source(text)
