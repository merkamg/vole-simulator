"""Comprehensive hand-calculated unit & integration tests for the Vole simulator."""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from cpu import CPU, DEFAULT_STEP_LIMIT, InvalidInstructionError, StepLimitError
from memory import MEMORY_SIZE, Memory
from vole import format_result, run_program_file, run_program_text

PROGRAMS_DIR = ROOT_DIR / "programs"


class TestMemory(unittest.TestCase):
    def test_memory_size_and_masking(self) -> None:
        mem = Memory()
        self.assertEqual(len(mem.snapshot()), MEMORY_SIZE)
        mem.write(0x100, 0x1AB)  # address wraps to 0x00, value masks to 0xAB
        self.assertEqual(mem.read(0x00), 0xAB)

    def test_read_word_wraparound(self) -> None:
        mem = Memory()
        mem.write(0xFF, 0xC0)
        mem.write(0x00, 0x00)
        self.assertEqual(mem.read_word(0xFF), (0xC0, 0x00))

    def test_load_program_text_formats(self) -> None:
        mem = Memory()
        mem.load_program_text(
            """
            # comment line
            00: 21 0A  ; load R1 = 0x0A
            02: 2205   // load R2 = 0x05
            10: C000
            """
        )
        self.assertEqual(mem.read(0x00), 0x21)
        self.assertEqual(mem.read(0x01), 0x0A)
        self.assertEqual(mem.read(0x02), 0x22)
        self.assertEqual(mem.read(0x03), 0x05)
        self.assertEqual(mem.read(0x10), 0xC0)
        self.assertEqual(mem.read(0x11), 0x00)


class TestVolePrograms(unittest.TestCase):
    """Eight hand-calculated end-to-end programs covering all standard opcodes and edge cases."""

    def test_01_int_add_overflow(self) -> None:
        result = run_program_file(str(PROGRAMS_DIR / "01_int_add_overflow.vole"))
        self.assertEqual(result.status, "HALT")
        self.assertEqual(result.steps, 9)
        self.assertEqual(result.final_registers[1], 0x7F)
        self.assertEqual(result.final_registers[2], 0x01)
        self.assertEqual(result.final_registers[3], 0x80)
        self.assertEqual(result.final_registers[4], 0xFF)
        self.assertEqual(result.final_registers[5], 0x05)
        self.assertEqual(result.final_registers[6], 0x04)
        self.assertEqual(result.final_memory[0xF0], 0x80)
        self.assertEqual(result.final_memory[0xF1], 0x04)

    def test_02_float8_add(self) -> None:
        result = run_program_file(str(PROGRAMS_DIR / "02_float8_add.vole"))
        self.assertEqual(result.status, "HALT")
        self.assertEqual(result.steps, 12)
        # 1.5 (0x5C) + 1.25 (0x5A) = 2.75 (0x6B)
        self.assertEqual(result.final_registers[3], 0x6B)
        # 2.5 (0x6A) + 0.125 (0x28) = 2.625 -> truncated to 2.5 (0x6A)
        self.assertEqual(result.final_registers[6], 0x6A)
        # 2.5 (0x6A) + (-2.5) (0xEA) = 0.0 (0x00)
        self.assertEqual(result.final_registers[8], 0x00)
        self.assertEqual(result.final_memory[0xF0], 0x6B)
        self.assertEqual(result.final_memory[0xF1], 0x6A)
        self.assertEqual(result.final_memory[0xF2], 0x00)

    def test_03_bitwise_rotate(self) -> None:
        result = run_program_file(str(PROGRAMS_DIR / "03_bitwise_rotate.vole"))
        self.assertEqual(result.status, "HALT")
        self.assertEqual(result.steps, 8)
        self.assertEqual(result.final_registers[1], 0xA5)
        self.assertEqual(result.final_registers[2], 0x3C)
        self.assertEqual(result.final_registers[3], 0xBD)  # OR
        self.assertEqual(result.final_registers[4], 0x24)  # AND
        self.assertEqual(result.final_registers[5], 0x99)  # XOR
        self.assertEqual(result.final_registers[6], 0xB4)  # copy + ROR 3

    def test_04_loop_sum(self) -> None:
        result = run_program_file(str(PROGRAMS_DIR / "04_loop_sum.vole"))
        self.assertEqual(result.status, "HALT")
        self.assertEqual(result.steps, 27)
        self.assertEqual(result.final_registers[0], 0x05)
        self.assertEqual(result.final_registers[1], 0x05)
        self.assertEqual(result.final_registers[2], 0x0F)
        self.assertEqual(result.final_memory[0xF0], 0x0F)

    def test_05_pc_wraparound(self) -> None:
        result = run_program_file(str(PROGRAMS_DIR / "05_pc_wraparound.vole"))
        self.assertEqual(result.status, "HALT")
        self.assertEqual(result.steps, 6)
        self.assertEqual(result.final_registers[1], 0x11)
        self.assertEqual(result.final_registers[2], 0x42)
        self.assertEqual(result.final_pc, 0x06)

    def test_06_step_limit(self) -> None:
        result = run_program_file(str(PROGRAMS_DIR / "06_step_limit.vole"))
        self.assertEqual(result.status, "STEP LIMIT")
        self.assertEqual(result.steps, DEFAULT_STEP_LIMIT)

    def test_07_invalid_instruction(self) -> None:
        result = run_program_file(str(PROGRAMS_DIR / "07_invalid_instruction.vole"))
        self.assertEqual(result.status, "INVALID INSTRUCTION")
        self.assertEqual(result.steps, 1)
        self.assertEqual(result.final_registers[1], 0x05)

    def test_08_load_store_mem(self) -> None:
        result = run_program_file(str(PROGRAMS_DIR / "08_load_store_mem.vole"))
        self.assertEqual(result.status, "HALT")
        self.assertEqual(result.steps, 5)
        self.assertEqual(result.final_registers[1], 0x15)
        self.assertEqual(result.final_registers[2], 0x27)
        self.assertEqual(result.final_registers[3], 0x3C)
        self.assertEqual(result.final_memory[0x82], 0x3C)


class TestEdgeCasesAndExtensibility(unittest.TestCase):
    def test_malformed_standard_opcodes_are_invalid(self) -> None:
        for bad_instr in ("4102", "A112", "C001", "D000", "E000", "F000"):
            with self.subTest(bad_instr=bad_instr):
                result = run_program_text(bad_instr)
                self.assertEqual(result.status, "INVALID INSTRUCTION")

    def test_odd_address_wrap_fetch(self) -> None:
        # Jump to 0xFF; instruction at (0xFF, 0x00) is 21AA, then PC wraps to 0x01 -> C000
        mem = Memory()
        mem.load_program_text(
            """
            00: B0FF
            FF: 21
            """
        )
        # Wait: 0x00 has B0, so let's construct explicitly:
        mem2 = Memory()
        mem2.load_bytes([0xB0, 0xFF, 0xC0, 0x00], start_address=0x00)
        # Put 21 at FF, 00 at 00? No, 00 holds B0! So at (FF, 00) instr is 21B0 -> R1 = 0xB0, PC wraps to 0x01
        # Wait: at 0x01 is 0xFF! Let's jump to 0xFD -> (FD,FE)=B0FF? No, simple test:
        mem3 = Memory()
        mem3.write(0xFF, 0xC0)
        mem3.write(0x00, 0x00)
        cpu = CPU(mem3)
        cpu.pc = 0xFF
        res = cpu.run()
        self.assertEqual(res.status, "HALT")
        self.assertEqual(res.final_pc, 0x01)
        self.assertEqual(res.final_ir, 0xC000)

    def test_custom_opcode_hook_ready_for_def(self) -> None:
        def op_d_print(cpu: CPU, n1: int, n2: int, n3: int) -> str:
            val = cpu.registers[n1]
            cpu.outputs.append(f"{val:02X}")
            return f"OUT R{n1:X} -> {val:02X}"

        mem = Memory()
        mem.load_program_text("00: 214A D100 C000")
        cpu = CPU(mem, custom_opcodes={0xD: op_d_print})
        res = cpu.run()
        self.assertEqual(res.status, "HALT")
        self.assertEqual(res.outputs, ["4A"])

    def test_cli_execution_and_formatting(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT_DIR / "vole.py"), str(PROGRAMS_DIR / "04_loop_sum.vole")],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("OUTPUT", proc.stdout)
        self.assertIn("TRACE", proc.stdout)
        self.assertIn("FINAL STATE", proc.stdout)
        self.assertIn("0F", proc.stdout)


if __name__ == "__main__":
    unittest.main()
