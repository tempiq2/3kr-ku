"""A byte-addressed unified-memory virtual machine."""

from .assembler import INSTRUCTION_SIZE, decode_instruction

MEMORY_SIZE = 1 << 26
MAX_DUMP_CELLS = 65536
MAX_BYTE_VALUE = 255
WORD_SIZE = 4


class Memory:
    """Sparse byte memory, initially zero at every address."""

    def __init__(self, program: bytes):
        if len(program) > MEMORY_SIZE:
            raise ValueError("Program is larger than memory")
        self.cells = dict(enumerate(program))

    @staticmethod
    def check(address: int, length: int = 1) -> None:
        """Reject accesses outside the memory address space."""
        if address < 0 or length < 1 or address + length > MEMORY_SIZE:
            raise ValueError(f"Memory access outside address space: {address}")

    def read_byte(self, address: int) -> int:
        """Return the byte at an address."""
        self.check(address)
        return self.cells.get(address, 0)

    def write_byte(self, address: int, value: int) -> None:
        """Write a byte at an address."""
        self.check(address)
        if not 0 <= value <= MAX_BYTE_VALUE:
            raise ValueError("A memory byte must be between 0 and 255")
        self.cells[address] = value

    def read_word(self, address: int) -> int:
        """Read a little-endian unsigned 32-bit word."""
        self.check(address, WORD_SIZE)
        data = bytes(
            self.read_byte(address + offset) for offset in range(WORD_SIZE)
        )
        return int.from_bytes(data, "little")

    def write_word(self, address: int, value: int) -> None:
        """Write a little-endian unsigned 32-bit word."""
        self.check(address, WORD_SIZE)
        for offset, byte in enumerate(value.to_bytes(WORD_SIZE, "little")):
            self.write_byte(address + offset, byte)


class Machine:
    """Fetch and execute instructions from the same memory as the data."""

    def __init__(self, program: bytes):
        if not program or len(program) % INSTRUCTION_SIZE:
            raise ValueError(
                "Binary must contain a non-empty sequence of "
                "4-byte instructions"
            )
        self.memory = Memory(program)
        self.accumulator = 0
        self.pc = 0
        self.program_end = len(program)
        self.steps = 0

    def step(self) -> None:
        """Fetch one current instruction from memory and execute it."""
        raw = bytes(
            self.memory.read_byte(self.pc + i) for i in range(INSTRUCTION_SIZE)
        )
        instruction = decode_instruction(raw)
        self.pc += INSTRUCTION_SIZE
        op, arg = instruction.op, instruction.arg
        if op == "const":
            self.accumulator = arg
        elif op == "load":
            self.accumulator = self.memory.read_word(self.accumulator + arg)
        elif op == "store":
            self.memory.write_word(arg, self.accumulator)
        elif op == "xor":
            self.accumulator ^= self.memory.read_word(arg)
        self.steps += 1

    def run(self) -> None:
        """Run sequentially until the original program end is reached."""
        while self.pc < self.program_end:
            self.step()
