"""Comprehensive unit & integration test suite matching the COE101 Vole specification."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from cpu import CPU, DEFAULT_STEP_LIMIT, disassemble
from memory import MEMORY_SIZE, Memory, ProgramLoadError
from vole import format_result, run_program_file, run_program_text

TESTS_PROGRAMS_DIR = Path(__file__).resolve().parent / "programs"


class TestMemoryLoader(unittest.TestCase):
    def test_memory_size_and_wrap(self) -> None:
        mem = Memory()
        self.assertEqual(len(mem.snapshot()), MEMORY_SIZE)
        mem.write(0x100, 0x1AB)
        self.assertEqual(mem.read(0x00), 0xAB)
        mem.write(0xFF, 0xC0)
        mem.write(0x00, 0x00)
        self.assertEqual(mem.read_word(0xFF), (0xC0, 0x00))

    def test_bad_file_reports_every_invalid_line_without_crashing(self) -> None:
        mem = Memory()
        with self.assertRaises(ProgramLoadError) as ctx:
            mem.load_program_file(str(TESTS_PROGRAMS_DIR / "test_err_bad_file.txt"))
        bad_lines = [line_no for line_no, _ in ctx.exception.errors]
        self.assertEqual(bad_lines, [3, 4, 5, 6, 7])
        # Memory must remain untouched when loading fails
        self.assertEqual(mem.snapshot(), [0] * MEMORY_SIZE)

    def test_cli_bad_file_and_missing_file_never_crash(self) -> None:
        p1 = subprocess.run(
            [sys.executable, str(ROOT_DIR / "vole.py"), str(TESTS_PROGRAMS_DIR / "test_err_bad_file.txt")],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(p1.returncode, 0)
        combined = p1.stdout + p1.stderr
        for ln in ("Line 3:", "Line 4:", "Line 5:", "Line 6:", "Line 7:"):
            self.assertIn(ln, combined)

        p2 = subprocess.run(
            [sys.executable, str(ROOT_DIR / "vole.py"), "does_not_exist.txt"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(p2.returncode, 0)
        self.assertNotIn("Traceback", p2.stdout + p2.stderr)

        p3 = subprocess.run(
            [sys.executable, str(ROOT_DIR / "vole.py"), str(TESTS_PROGRAMS_DIR / "sample_pdf_add.txt"), "--start", "ZZ"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(p3.returncode, 0)
        self.assertNotIn("Traceback", p3.stdout + p3.stderr)


class TestVoleSpecPrograms(unittest.TestCase):
    def test_sample_pdf_add(self) -> None:
        res = run_program_file(str(TESTS_PROGRAMS_DIR / "sample_pdf_add.txt"))
        self.assertEqual(res.status, "HALT")
        self.assertEqual(res.stop_pc, 0x0A)
        self.assertEqual(res.outputs, ["12"])
        self.assertEqual(res.final_registers[0], 0x05)
        self.assertEqual(res.final_registers[1], 0x07)
        self.assertEqual(res.final_registers[2], 0x0C)
        self.assertEqual(res.changed_memory, [(0x80, 0x0C)])

    def test_a1_indirect_def_and_output_modes(self) -> None:
        res = run_program_file(str(TESTS_PROGRAMS_DIR / "test_a1_indirect_def.txt"))
        self.assertEqual(res.status, "HALT")
        self.assertEqual(res.stop_pc, 0x12)
        self.assertEqual(res.outputs, ["41", "65", "A", "-2"])
        self.assertEqual(res.final_registers[3], 0x41)
        self.assertEqual(res.final_registers[4], 0xFE)
        self.assertEqual(res.changed_memory, [(0x91, 0x41)])

    def test_a2_self_modifying_code_and_halt_any_operand(self) -> None:
        res = run_program_file(str(TESTS_PROGRAMS_DIR / "test_a2_self_modify.txt"))
        self.assertEqual(res.status, "HALT")
        self.assertEqual(res.stop_pc, 0x06)
        self.assertEqual(res.final_registers[0], 0xC0)
        self.assertEqual(res.final_registers[1], 0x01)
        self.assertEqual(res.changed_memory, [(0x06, 0xC0)])

    def test_b1_loop_and_signed_overflow_in_trace(self) -> None:
        res = run_program_file(str(TESTS_PROGRAMS_DIR / "test_b1_loop_twos_comp.txt"))
        self.assertEqual(res.status, "HALT")
        self.assertEqual(res.stop_pc, 0x1A)
        self.assertEqual(res.outputs, ["15", "-128"])
        self.assertEqual(res.final_registers[2], 0x0F)
        self.assertEqual(res.final_registers[5], 0x80)
        self.assertEqual(res.changed_memory, [(0xF0, 0x0F)])
        overflow_entries = [t for t in res.trace if "OVERFLOW" in t.changes]
        self.assertEqual(len(overflow_entries), 1)
        self.assertEqual(overflow_entries[0].pc_before, 0x16)

    def test_b2_bitwise_rotate_and_pc_wraparound(self) -> None:
        res = run_program_file(str(TESTS_PROGRAMS_DIR / "test_b2_bitwise_rot_wrap.txt"))
        self.assertEqual(res.status, "HALT")
        self.assertEqual(res.stop_pc, 0x1A)
        self.assertEqual(res.outputs, ["B4"])
        self.assertEqual(res.final_registers[1], 0xA5)
        self.assertEqual(res.final_registers[2], 0x3C)
        self.assertEqual(res.final_registers[3], 0xBD)
        self.assertEqual(res.final_registers[4], 0x24)
        self.assertEqual(res.final_registers[5], 0x99)
        self.assertEqual(res.final_registers[6], 0xB4)
        self.assertEqual(res.changed_memory, [])

    def test_c1_float8_ops_truncation_underflow_mode3(self) -> None:
        res = run_program_file(str(TESTS_PROGRAMS_DIR / "test_c1_float8_ops.txt"))
        self.assertEqual(res.status, "HALT")
        self.assertEqual(res.stop_pc, 0x1E)
        self.assertEqual(res.outputs, ["2.75", "2.5", "0", "0"])
        self.assertEqual(res.final_registers[3], 0x6B)
        self.assertEqual(res.final_registers[6], 0x6A)
        self.assertEqual(res.final_registers[8], 0x00)
        self.assertEqual(res.final_registers[0xB], 0x00)

    def test_c2_float_overflow_stops_execution(self) -> None:
        res = run_program_file(str(TESTS_PROGRAMS_DIR / "test_c2_float_overflow.txt"))
        self.assertEqual(res.status, "FLOAT OVERFLOW")
        self.assertEqual(res.stop_pc, 0x04)
        self.assertEqual(res.final_registers[3], 0x00)

    def test_step_limit_reached(self) -> None:
        res = run_program_file(str(TESTS_PROGRAMS_DIR / "test_err_step_limit.txt"))
        self.assertEqual(res.status, "STEP LIMIT REACHED")
        self.assertEqual(res.steps, DEFAULT_STEP_LIMIT)
        self.assertEqual(res.stop_pc, 0x00)

    def test_invalid_instruction(self) -> None:
        res = run_program_file(str(TESTS_PROGRAMS_DIR / "test_err_invalid_op.txt"))
        self.assertEqual(res.status, "INVALID INSTRUCTION")
        self.assertEqual(res.stop_pc, 0x02)
        self.assertEqual(res.final_registers[1], 0x05)

    def test_start_offset_cli(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                str(ROOT_DIR / "vole.py"),
                str(TESTS_PROGRAMS_DIR / "test_start_offset.txt"),
                "--start",
                "20",
                "--trace",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("OUTPUT:", proc.stdout)
        self.assertIn("42", proc.stdout)
        self.assertIn("TRACE:", proc.stdout)
        self.assertIn("FINAL STATE:", proc.stdout)
        self.assertIn("HALT at PC=24", proc.stdout)

    def test_trace_omitted_without_flag(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT_DIR / "vole.py"), str(TESTS_PROGRAMS_DIR / "sample_pdf_add.txt")],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("OUTPUT:", proc.stdout)
        self.assertNotIn("TRACE:", proc.stdout)
        self.assertIn("FINAL STATE:", proc.stdout)
        self.assertIn("HALT at PC=0A", proc.stdout)
        self.assertIn("Changed memory: [80]=0C", proc.stdout)

    def test_disassembler_all_opcodes(self) -> None:
        self.assertEqual(disassemble(0x5201), "ADD R2 <- R0 + R1")
        self.assertEqual(disassemble(0xD301), "LOAD R3 <- [R1]")
        self.assertEqual(disassemble(0xE302), "STORE [R2] <- R3")
        self.assertEqual(disassemble(0xF201), "OUT R2 as signed")
        self.assertEqual(disassemble(0xC123), "HALT")
        self.assertEqual(disassemble(0x0000), "INVALID")


if __name__ == "__main__":
    unittest.main()
