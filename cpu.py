"""Brookshear Vole (Appendix C / COE101) CPU execution engine."""

from __future__ import annotations

from dataclasses import dataclass

from float8 import FloatOverflowError, float8_add, format_float8_value
from memory import Memory, changed_cells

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
    disasm: str
    changes: str
    registers: list[int]
    output: str | None = None


@dataclass
class ExecutionResult:
    """Summary of a completed CPU run."""

    status: str
    stop_pc: int
    steps: int
    outputs: list[str]
    trace: list[TraceEntry]
    final_registers: list[int]
    final_pc: int
    final_ir: int
    final_memory: list[int]
    changed_memory: list[tuple[int, int]]


def disassemble(instruction: int) -> str:
    """Return a human-readable disassembly string for a 16-bit Vole instruction."""
    op = (instruction >> 12) & 0xF
    n1 = (instruction >> 8) & 0xF
    n2 = (instruction >> 4) & 0xF
    n3 = instruction & 0xF
    xy = (n2 << 4) | n3

    if op == 0x1:
        return f"LOAD R{n1:X} <- [{xy:02X}]"
    if op == 0x2:
        return f"LOAD R{n1:X} <- {xy:02X}"
    if op == 0x3:
        return f"STORE [{xy:02X}] <- R{n1:X}"
    if op == 0x4:
        return f"MOVE R{n3:X} <- R{n2:X}"
    if op == 0x5:
        return f"ADD R{n1:X} <- R{n2:X} + R{n3:X}"
    if op == 0x6:
        return f"FADD R{n1:X} <- R{n2:X} + R{n3:X}"
    if op == 0x7:
        return f"OR R{n1:X} <- R{n2:X} | R{n3:X}"
    if op == 0x8:
        return f"AND R{n1:X} <- R{n2:X} & R{n3:X}"
    if op == 0x9:
        return f"XOR R{n1:X} <- R{n2:X} ^ R{n3:X}"
    if op == 0xA:
        return f"ROT R{n1:X} >> {n3:X}"
    if op == 0xB:
        return f"JUMP {xy:02X} if R{n1:X} == R0"
    if op == 0xC:
        return "HALT"
    if op == 0xD:
        return f"LOAD R{n1:X} <- [R{n3:X}]"
    if op == 0xE:
        return f"STORE [R{n3:X}] <- R{n1:X}"
    if op == 0xF:
        mode_names = {0: "hex", 1: "signed", 2: "char", 3: "float"}
        return f"OUT R{n1:X} as {mode_names.get(n3, f'mode {n3:X}')}"
    return "INVALID"


class CPU:
    """16-register Brookshear Vole CPU implementing the COE101 instruction set."""

    def __init__(
        self,
        memory: Memory,
        start_pc: int = 0,
        step_limit: int = DEFAULT_STEP_LIMIT,
    ) -> None:
        """Initialize the CPU with attached memory, starting PC, and step limit."""
        self.memory: Memory = memory
        self.start_pc: int = start_pc & 0xFF
        self.step_limit: int = step_limit
        self._initial_memory: list[int] = memory.snapshot()
        self.registers: list[int] = [0] * NUM_REGISTERS
        self.pc: int = self.start_pc
        self.ir: int = 0
        self.halted: bool = False
        self.step_count: int = 0
        self.outputs: list[str] = []
        self.trace: list[TraceEntry] = []
        self.stop_pc: int = self.start_pc

    def reset(self, start_pc: int | None = None) -> None:
        """Reset registers, PC, IR, halt state, outputs, trace, and initial memory snapshot."""
        if start_pc is not None:
            self.start_pc = start_pc & 0xFF
        self.registers = [0] * NUM_REGISTERS
        self.pc = self.start_pc
        self.ir = 0
        self.halted = False
        self.step_count = 0
        self.outputs.clear()
        self.trace.clear()
        self.stop_pc = self.start_pc
        self._initial_memory = self.memory.snapshot()

    def fetch(self) -> int:
        """Fetch the next 16-bit instruction directly from memory at PC and advance PC by 2."""
        hi, lo = self.memory.read_word(self.pc)
        self.ir = ((hi & 0xFF) << 8) | (lo & 0xFF)
        self.pc = (self.pc + 2) & 0xFF
        return self.ir

    def decode(self, instruction: int) -> tuple[int, int, int, int]:
        """Decode a 16-bit instruction word into its four 4-bit nibbles (op, n1, n2, n3)."""
        op = (instruction >> 12) & 0xF
        n1 = (instruction >> 8) & 0xF
        n2 = (instruction >> 4) & 0xF
        n3 = instruction & 0xF
        return op, n1, n2, n3

    def step(self) -> TraceEntry:
        """Fetch, decode, and execute a single instruction, returning its TraceEntry."""
        if self.halted:
            raise VoleError("CPU is already halted")
        if self.step_count >= self.step_limit:
            self.stop_pc = self.pc
            raise StepLimitError("STEP LIMIT REACHED")

        if self.step_count == 0:
            self._initial_memory = self.memory.snapshot()

        pc_before = self.pc
        self.stop_pc = pc_before
        instr = self.fetch()
        op, n1, n2, n3 = self.decode(instr)
        xy = (n2 << 4) | n3
        disasm = disassemble(instr)
        entry_output: str | None = None

        if op == 0x0:
            raise InvalidInstructionError(f"INVALID INSTRUCTION at PC={pc_before:02X}")

        elif op == 0x1:
            # 1RXY: LOAD register R with the bit pattern found in memory cell XY
            val = self.memory.read(xy) & 0xFF
            self.registers[n1] = val
            changes = f"R{n1:X}={val:02X}"

        elif op == 0x2:
            # 2RXY: LOAD register R with the immediate bit pattern XY
            self.registers[n1] = xy
            changes = f"R{n1:X}={xy:02X}"

        elif op == 0x3:
            # 3RXY: STORE the bit pattern found in register R in memory cell XY
            val = self.registers[n1] & 0xFF
            self.memory.write(xy, val)
            changes = f"[{xy:02X}]={val:02X}"

        elif op == 0x4:
            # 40RS: MOVE the bit pattern found in register R (n2) to register S (n3)
            if n1 != 0:
                raise InvalidInstructionError(
                    f"INVALID INSTRUCTION at PC={pc_before:02X}"
                )
            val = self.registers[n2]
            self.registers[n3] = val
            changes = f"R{n3:X}={val:02X}"

        elif op == 0x5:
            # 5RST: ADD two's complement values in S (n2) and T (n3), store in R (n1)
            a, b = self.registers[n2], self.registers[n3]
            res = (a + b) & 0xFF
            signed_overflow = ((a ^ res) & (b ^ res) & 0x80) != 0
            self.registers[n1] = res
            changes = (
                f"R{n1:X}={res:02X} (OVERFLOW)"
                if signed_overflow
                else f"R{n1:X}={res:02X}"
            )

        elif op == 0x6:
            # 6RST: ADD 8-bit floating-point values in S (n2) and T (n3), store in R (n1)
            res = float8_add(self.registers[n2], self.registers[n3]) & 0xFF
            self.registers[n1] = res
            changes = f"R{n1:X}={res:02X}"

        elif op == 0x7:
            # 7RST: OR bit patterns in S (n2) and T (n3), store in R (n1)
            res = (self.registers[n2] | self.registers[n3]) & 0xFF
            self.registers[n1] = res
            changes = f"R{n1:X}={res:02X}"

        elif op == 0x8:
            # 8RST: AND bit patterns in S (n2) and T (n3), store in R (n1)
            res = (self.registers[n2] & self.registers[n3]) & 0xFF
            self.registers[n1] = res
            changes = f"R{n1:X}={res:02X}"

        elif op == 0x9:
            # 9RST: XOR bit patterns in S (n2) and T (n3), store in R (n1)
            res = (self.registers[n2] ^ self.registers[n3]) & 0xFF
            self.registers[n1] = res
            changes = f"R{n1:X}={res:02X}"

        elif op == 0xA:
            # AR0X: ROTATE bit pattern in register R (n1) right by X (n3) bits
            if n2 != 0:
                raise InvalidInstructionError(
                    f"INVALID INSTRUCTION at PC={pc_before:02X}"
                )
            val = self.registers[n1] & 0xFF
            shift = n3 % 8
            if shift > 0:
                val = ((val >> shift) | (val << (8 - shift))) & 0xFF
            self.registers[n1] = val
            changes = f"R{n1:X}={val:02X}"

        elif op == 0xB:
            # BRXY: JUMP to XY if register R (n1) equals register 0
            if self.registers[n1] == self.registers[0]:
                self.pc = xy
                changes = f"PC={xy:02X} (jump)"
            else:
                changes = "no jump"

        elif op == 0xC:
            # Cxxx: HALT execution regardless of operand digits
            self.halted = True
            changes = ""

        elif op == 0xD:
            # DR0S: LOAD register R (n1) indirectly from memory cell addressed by register S (n3)
            if n2 != 0:
                raise InvalidInstructionError(
                    f"INVALID INSTRUCTION at PC={pc_before:02X}"
                )
            addr = self.registers[n3] & 0xFF
            val = self.memory.read(addr) & 0xFF
            self.registers[n1] = val
            changes = f"R{n1:X}={val:02X}"

        elif op == 0xE:
            # ER0S: STORE register R (n1) indirectly to memory cell addressed by register S (n3)
            if n2 != 0:
                raise InvalidInstructionError(
                    f"INVALID INSTRUCTION at PC={pc_before:02X}"
                )
            addr = self.registers[n3] & 0xFF
            val = self.registers[n1] & 0xFF
            self.memory.write(addr, val)
            changes = f"[{addr:02X}]={val:02X}"

        elif op == 0xF:
            # FR0X: OUTPUT register R (n1) formatted according to mode X (n3)
            if n2 != 0 or n3 not in (0, 1, 2, 3):
                raise InvalidInstructionError(
                    f"INVALID INSTRUCTION at PC={pc_before:02X}"
                )
            val = self.registers[n1] & 0xFF
            if n3 == 0:
                out = f"{val:02X}"
            elif n3 == 1:
                signed_val = val - 256 if val >= 128 else val
                out = str(signed_val)
            elif n3 == 2:
                out = chr(val)
            else:
                out = format_float8_value(val)
            self.outputs.append(out)
            entry_output = out
            changes = f"output: {out}"

        else:
            raise InvalidInstructionError(f"INVALID INSTRUCTION at PC={pc_before:02X}")

        self.step_count += 1
        entry = TraceEntry(
            step=self.step_count,
            pc_before=pc_before,
            ir=instr,
            pc_after=self.pc,
            disasm=disasm,
            changes=changes,
            registers=list(self.registers),
            output=entry_output,
        )
        self.trace.append(entry)
        return entry

    def run(self) -> ExecutionResult:
        """Run the CPU until halt, invalid instruction, float overflow, or step limit."""
        if self.step_count == 0:
            self._initial_memory = self.memory.snapshot()

        status = "HALT"
        try:
            while not self.halted:
                self.step()
        except InvalidInstructionError:
            status = "INVALID INSTRUCTION"
        except FloatOverflowError:
            status = "FLOAT OVERFLOW"
        except StepLimitError:
            status = "STEP LIMIT REACHED"

        final_mem = self.memory.snapshot()
        changed = changed_cells(self._initial_memory, final_mem)

        return ExecutionResult(
            status=status,
            stop_pc=self.stop_pc,
            steps=self.step_count,
            outputs=list(self.outputs),
            trace=list(self.trace),
            final_registers=list(self.registers),
            final_pc=self.pc,
            final_ir=self.ir,
            final_memory=final_mem,
            changed_memory=changed,
        )
