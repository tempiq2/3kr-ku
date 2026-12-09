"""Integration tests for all three vector examples and the CLI."""

import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as xml
from pathlib import Path

from src.assembler import assemble, load_source
from src.vm import Machine

CASES = [
    ([1, 2, 3, 4, 5], [5, 4, 3, 2, 1], [4, 6, 0, 6, 4]),
    ([0, 255, 256, 1023, 65535], [255, 0, 1, 512, 255],
     [255, 255, 257, 511, 65280]),
    ([12345, 67890, 0, 4194303, 42], [54321, 12345, 0, 1, 42],
     [58376, 80139, 0, 4194302, 0]),
]


class VectorTests(unittest.TestCase):
    def test_vectors(self):
        for i, (first, second, expected) in enumerate(CASES, 1):
            with self.subTest(example=i):
                instructions = load_source(f"examples/vector{i}.yaml")
                machine = Machine(assemble(instructions))
                machine.run()
                self.assertEqual(machine.steps, 40)
                self.assertEqual([machine.memory.read_word(1000 + 4*j)
                                  for j in range(5)], first)
                self.assertEqual([machine.memory.read_word(1100 + 4*j)
                                  for j in range(5)], expected)
                self.assertEqual(
                    expected, [a ^ b for a, b in zip(first, second)]
                )

    def test_cli_xml(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = str(Path(directory) / "program.bin")
            output = str(Path(directory) / "result.xml")
            asm = subprocess.run([sys.executable, "-m", "src", "assemble",
                                  "examples/vector1.yaml", binary, "--test"],
                                 capture_output=True, text=True)
            self.assertEqual(asm.returncode, 0, asm.stderr)
            self.assertIn("Instructions: 40; bytes: 160", asm.stdout)
            run = subprocess.run([sys.executable, "-m", "src", "run", binary,
                                  output, "--start", "1100", "--end", "1119"],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            root = xml.parse(output).getroot()
            data = bytes(int(cell.text) for cell in root)
            self.assertEqual(len(data), 20)
            self.assertEqual([int.from_bytes(data[j:j+4], "little")
                              for j in range(0, 20, 4)], CASES[0][2])

    def test_failed_run_does_not_overwrite_output(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "bad.bin"
            output = Path(directory) / "result.xml"
            binary.write_bytes(b"\x01\x00\x00\x00")
            output.write_text("keep", encoding="utf-8")
            command = [
                sys.executable, "-m", "src", "run", str(binary),
                str(output), "--start", "0", "--end", "3",
            ]
            run = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertEqual(output.read_text(encoding="utf-8"), "keep")
