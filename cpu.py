"""Brookshear Vole (Appendix C) CPU execution engine."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from float8 import float8_add
from memory import Memory

NUM_REGISTERS = 16
DEFAULT_STEP_LIMIT = 1000


class VoleError(Exception):
    """Base exception for Brookshear Vole CPU execution errors."""


class InvalidInstructionError(VoleError):
    """Raised when the CPU encounters an invalid or malformed instruction."""


class StepLimitError(VoleError):
    """Raised when execution reaches the configured maximum step limit."""


@dataclass
class TraceEntry:
    """Record of a single executed CPU instruction."""

    step: int
    pc_before: int
    ir: int
    pc_after: int
    description: str
    registers: list[int]
    output: str | None = None


@dataclass
class ExecutionResult:
    """Summary of a completed CPU run."""

    status: str
    steps: int
    outputs: list[str]
    trace: list[TraceEntry]
    final_registers: list[int]
    final_pc: int
    final_ir: int
    final_memory: list[int]


class CPU:
    """16-register Brookshear Vole CPU with extensible opcodes and execution tracing."""

    def __init__(
        self,
        memory: Memory,
        step_limit: int = DEFAULT_STEP_LIMIT,
        custom_opcodes: dict[int, Callable[["CPU", int, int, int], str | None]]
        | None = None,
    ) -> None:
        """Initialize the CPU with attached memory, step limit, and optional custom opcodes."""
        self.memory: Memory = memory
        self.step_limit: int = step_limit
        self.custom_opcodes: dict[int, Callable[[CPU, int, int, int], str | None]] = (
            dict(custom_opcodes) if custom_opcodes is not None else {}
        )
        self.registers: list[int] = [0] * NUM_REGISTERS
        self.pc: int = 0
        self.ir: int = 0
        self.halted: bool = False
        self.step_count: int = 0
        self.outputs: list[str] = []
        self.trace: list[TraceEntry] = []

    def reset(self) -> None:
        """Reset registers, program counter, instruction register, halt state, outputs, and trace."""
        self.registers = [0] * NUM_REGISTERS
        self.pc = 0
        self.ir = 0
        self.halted = False
        self.step_count = 0
        self.outputs.clear()
        self.trace.clear()

    def fetch(self) -> int:
        """Fetch the next 16-bit instruction at PC and advance PC by 2 (wrapping mod 256)."""
        hi, lo = self.memory.read_word(self.pc)
        self.ir = ((hi & 0xFF) << 8) | (lo & 0xFF)
        self.pc = (self.pc + 2) & 0xFF
        return self.ir

    def decode(self, instruction: int) -> tuple[int, int, int, int]:
        """Decode a 16-bit instruction word into its four 4-bit nibbles (opcode, n1, n2, n3)."""
        opcode = (instruction >> 12) & 0xF
        n1 = (instruction >> 8) & 0xF
        n2 = (instruction >> 4) & 0xF
        n3 = instruction & 0xF
        return opcode, n1, n2, n3

    def step(self) -> TraceEntry:
        """Fetch, decode, and execute a single instruction, returning its TraceEntry."""
        if self.halted:
            raise VoleError("CPU is already halted")
        if self.step_count >= self.step_limit:
            raise StepLimitError("STEP LIMIT")

        pc_before = self.pc
        instr = self.fetch()
        opcode, n1, n2, n3 = self.decode(instr)
        xy = (n2 << 4) | n3
        outputs_before = len(self.outputs)

        if opcode == 0x1:
            # 1RXY: LOAD register R with the bit pattern found in memory cell XY
            val = self.memory.read(xy) & 0xFF
            self.registers[n1] = val
            description = f"LOAD R{n1:X} <- M[{xy:02X}] ({val:02X})"

        elif opcode == 0x2:
            # 2RXY: LOAD register R with the immediate bit pattern XY
            self.registers[n1] = xy
            description = f"LOAD R{n1:X} <- #{xy:02X}"

        elif opcode == 0x3:
            # 3RXY: STORE the bit pattern found in register R in memory cell XY
            val = self.registers[n1] & 0xFF
            self.memory.write(xy, val)
            description = f"STORE M[{xy:02X}] <- R{n1:X} ({val:02X})"

        elif opcode == 0x4:
            # 40RS: MOVE the bit pattern found in register R (n2) to register S (n3)
            if n1 != 0:
                raise InvalidInstructionError("INVALID INSTRUCTION")
            val = self.registers[n2]
            self.registers[n3] = val
            description = f"MOVE R{n3:X} <- R{n2:X} ({val:02X})"

        elif opcode == 0x5:
            # 5RST: ADD two's complement values in S (n2) and T (n3), store in R (n1)
            res = (self.registers[n2] + self.registers[n3]) & 0xFF
            self.registers[n1] = res
            description = f"ADD R{n1:X} <- R{n2:X} + R{n3:X} ({res:02X})"

        elif opcode == 0x6:
            # 6RST: ADD 8-bit floating-point values in S (n2) and T (n3), store in R (n1)
            res = float8_add(self.registers[n2], self.registers[n3]) & 0xFF
            self.registers[n1] = res
            description = f"FADD R{n1:X} <- R{n2:X} + R{n3:X} ({res:02X})"

        elif opcode == 0x7:
            # 7RST: OR bit patterns in S (n2) and T (n3), store in R (n1)
            res = (self.registers[n2] | self.registers[n3]) & 0xFF
            self.registers[n1] = res
            description = f"OR R{n1:X} <- R{n2:X} | R{n3:X} ({res:02X})"

        elif opcode == 0x8:
            # 8RST: AND bit patterns in S (n2) and T (n3), store in R (n1)
            res = (self.registers[n2] & self.registers[n3]) & 0xFF
            self.registers[n1] = res
            description = f"AND R{n1:X} <- R{n2:X} & R{n3:X} ({res:02X})"

        elif opcode == 0x9:
            # 9RST: XOR bit patterns in S (n2) and T (n3), store in R (n1)
            res = (self.registers[n2] ^ self.registers[n3]) & 0xFF
            self.registers[n1] = res
            description = f"XOR R{n1:X} <- R{n2:X} ^ R{n3:X} ({res:02X})"

        elif opcode == 0xA:
            # AR0X: ROTATE bit pattern in register R (n1) right by X (n3) bits
            if n2 != 0:
                raise InvalidInstructionError("INVALID INSTRUCTION")
            val = self.registers[n1] & 0xFF
            shift = n3 % 8
            if shift > 0:
                val = ((val >> shift) | (val << (8 - shift))) & 0xFF
            self.registers[n1] = val
            description = f"ROR R{n1:X} by {n3} ({val:02X})"

        elif opcode == 0xB:
            # BRXY: JUMP to XY if register R (n1) equals register 0
            if self.registers[n1] == self.registers[0]:
                self.pc = xy
                description = f"JUMP {xy:02X} (R{n1:X} == R0, taken)"
            else:
                description = f"JUMP {xy:02X} (R{n1:X} != R0, not taken)"

        elif opcode == 0xC:
            # C000: HALT execution
            if (n1, n2, n3) != (0, 0, 0):
                raise InvalidInstructionError("INVALID INSTRUCTION")
            self.halted = True
            description = "HALT"

        elif opcode in (0xD, 0xE, 0xF):
            if opcode not in self.custom_opcodes:
                raise InvalidInstructionError("INVALID INSTRUCTION")
            handler = self.custom_opcodes[opcode]
            custom_desc = handler(self, n1, n2, n3)
            description = (
                custom_desc
                if custom_desc is not None
                else f"CUSTOM {opcode:X}{n1:X}{n2:X}{n3:X}"
            )

        else:
            raise InvalidInstructionError("INVALID INSTRUCTION")

        self.step_count += 1
        if len(self.outputs) > outputs_before:
            new_outputs = self.outputs[outputs_before:]
            entry_output: str | None = (
                new_outputs[0] if len(new_outputs) == 1 else "\n".join(new_outputs)
            )
        else:
            entry_output = None

        entry = TraceEntry(
            step=self.step_count,
            pc_before=pc_before,
            ir=instr,
            pc_after=self.pc,
            description=description,
            registers=list(self.registers),
            output=entry_output,
        )
        self.trace.append(entry)
        return entry

    def run(self) -> ExecutionResult:
        """Run the CPU until halt, invalid instruction, or step limit."""
        status = "HALT"
        try:
            while not self.halted:
                self.step()
        except InvalidInstructionError:
            status = "INVALID INSTRUCTION"
        except StepLimitError:
            status = "STEP LIMIT"

        return ExecutionResult(
            status=status,
            steps=self.step_count,
            outputs=list(self.outputs),
            trace=list(self.trace),
            final_registers=list(self.registers),
            final_pc=self.pc,
            final_ir=self.ir,
            final_memory=self.memory.snapshot(),
        )
