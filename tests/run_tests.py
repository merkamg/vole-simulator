"""Automatic test runner for COE101 Vole simulator test programs + expected outputs."""

from __future__ import annotations

import sys
import unittest
from dataclasses import dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from memory import Memory, ProgramLoadError
from vole import run_program_file

PROGRAMS_DIR = Path(__file__).resolve().parent / "programs"
SAMPLES_DIR = ROOT_DIR / "samples"


@dataclass(frozen=True)
class ExpectedCase:
    name: str
    role: str
    filename: str
    start_pc: int = 0x00
    expected_status: str = "HALT"
    expected_stop_pc: int | None = None
    expected_outputs: tuple[str, ...] = ()
    expected_registers: tuple[tuple[int, int], ...] = ()
    expected_changed_memory: tuple[tuple[int, int], ...] | None = None
    expect_load_error_lines: tuple[int, ...] | None = None
    folder: str = "programs"


CASES: list[ExpectedCase] = [
    # Course public samples (expected results taken from Vole_Expected_Output.mp4)
    ExpectedCase(
        name="Public Sample 1 (add, --trace)",
        role="Public",
        filename="sample1_add.txt",
        folder="samples",
        expected_stop_pc=0x0A,
        expected_outputs=("12",),
        expected_registers=((0, 0x05), (1, 0x07), (2, 0x0C)),
        expected_changed_memory=((0x80, 0x0C),),
    ),
    ExpectedCase(
        name="Public Sample 2 (float + 4 output modes)",
        role="Public",
        filename="sample2_output.txt",
        folder="samples",
        expected_stop_pc=0x16,
        expected_outputs=("1.5", "5C", "H", "i", "-10"),
        expected_registers=((1, 0x48), (2, 0x58), (3, 0x5C), (4, 0x48), (5, 0x69), (6, 0xF6)),
        expected_changed_memory=(),
    ),
    ExpectedCase(
        name="Public Sample 3 (two bad lines)",
        role="Public",
        filename="sample3_errors.txt",
        folder="samples",
        expect_load_error_lines=(4, 5),
    ),
    ExpectedCase(
        name="PDF Sample (5 + 7 -> 12)",
        role="Sample",
        filename="sample_pdf_add.txt",
        expected_status="HALT",
        expected_stop_pc=0x0A,
        expected_outputs=("12",),
        expected_registers=((0, 0x05), (1, 0x07), (2, 0x0C)),
        expected_changed_memory=((0x80, 0x0C),),
    ),
    ExpectedCase(
        name="Indirect LOAD/STORE (D/E) & OUTPUT (F modes 0/1/2)",
        role="Role A",
        filename="test_a1_indirect_def.txt",
        expected_status="HALT",
        expected_stop_pc=0x12,
        expected_outputs=("41", "65", "A", "-2"),
        expected_registers=((3, 0x41), (4, 0xFE)),
        expected_changed_memory=((0x91, 0x41),),
    ),
    ExpectedCase(
        name="Self-Modifying Code & HALT Any Operand",
        role="Role A",
        filename="test_a2_self_modify.txt",
        expected_status="HALT",
        expected_stop_pc=0x06,
        expected_outputs=(),
        expected_registers=((0, 0xC0), (1, 0x01)),
        expected_changed_memory=((0x06, 0xC0),),
    ),
    ExpectedCase(
        name="Loop Sum 1..5 & Two's Complement Overflow",
        role="Role B",
        filename="test_b1_loop_twos_comp.txt",
        expected_status="HALT",
        expected_stop_pc=0x1A,
        expected_outputs=("15", "-128"),
        expected_registers=((2, 0x0F), (5, 0x80)),
        expected_changed_memory=((0xF0, 0x0F),),
    ),
    ExpectedCase(
        name="Bitwise OR/AND/XOR, MOVE, ROTATE & PC Wrap",
        role="Role B",
        filename="test_b2_bitwise_rot_wrap.txt",
        expected_status="HALT",
        expected_stop_pc=0x1A,
        expected_outputs=("B4",),
        expected_registers=((1, 0xA5), (2, 0x3C), (3, 0xBD), (4, 0x24), (5, 0x99), (6, 0xB4)),
        expected_changed_memory=(),
    ),
    ExpectedCase(
        name="Float8 Add, Truncation, Cancellation, Underflow, Mode 3",
        role="Role C",
        filename="test_c1_float8_ops.txt",
        expected_status="HALT",
        expected_stop_pc=0x1E,
        expected_outputs=("2.75", "2.5", "0", "0"),
        expected_registers=((3, 0x6B), (6, 0x6A), (8, 0x00), (0xB, 0x00)),
        expected_changed_memory=(),
    ),
    ExpectedCase(
        name="Float8 Exponent > 3 -> FLOAT OVERFLOW",
        role="Role C",
        filename="test_c2_float_overflow.txt",
        expected_status="FLOAT OVERFLOW",
        expected_stop_pc=0x04,
        expected_outputs=(),
        expected_registers=((1, 0x78), (2, 0x78), (3, 0x00)),
    ),
    ExpectedCase(
        name="Infinite Loop -> STEP LIMIT REACHED",
        role="Edge",
        filename="test_err_step_limit.txt",
        expected_status="STEP LIMIT REACHED",
        expected_stop_pc=0x00,
    ),
    ExpectedCase(
        name="Op-code 0 -> INVALID INSTRUCTION",
        role="Edge",
        filename="test_err_invalid_op.txt",
        expected_status="INVALID INSTRUCTION",
        expected_stop_pc=0x02,
        expected_registers=((1, 0x05),),
    ),
    ExpectedCase(
        name="Custom --start 20 Entry Point",
        role="Edge",
        filename="test_start_offset.txt",
        start_pc=0x20,
        expected_status="HALT",
        expected_stop_pc=0x24,
        expected_outputs=("42",),
        expected_registers=((1, 0x2A),),
    ),
    ExpectedCase(
        name="Multi-Line Invalid File Error Aggregation",
        role="Edge",
        filename="test_err_bad_file.txt",
        expect_load_error_lines=(3, 4, 5, 6, 7),
    ),
]


def run_expected_cases() -> tuple[int, int]:
    passed = 0
    failed = 0
    print("=" * 72)
    print("VOLE SIMULATOR AUTOMATIC TEST RUNNER")
    print("=" * 72)
    for idx, case in enumerate(CASES, start=1):
        path = (SAMPLES_DIR if case.folder == "samples" else PROGRAMS_DIR) / case.filename
        errors: list[str] = []
        if case.expect_load_error_lines is not None:
            mem = Memory()
            try:
                mem.load_program_file(str(path))
                errors.append("Expected ProgramLoadError, but file loaded cleanly")
            except ProgramLoadError as exc:
                got_lines = tuple(ln for ln, _ in exc.errors)
                if got_lines != case.expect_load_error_lines:
                    errors.append(f"bad lines={got_lines}, expected={case.expect_load_error_lines}")
        else:
            res = run_program_file(str(path), start_pc=case.start_pc)
            if res.status != case.expected_status:
                errors.append(f"status={res.status!r}, expected={case.expected_status!r}")
            if case.expected_stop_pc is not None and res.stop_pc != case.expected_stop_pc:
                errors.append(f"stop_pc={res.stop_pc:02X}, expected={case.expected_stop_pc:02X}")
            if tuple(res.outputs) != case.expected_outputs:
                errors.append(f"outputs={res.outputs!r}, expected={list(case.expected_outputs)!r}")
            for reg, exp_val in case.expected_registers:
                got_val = res.final_registers[reg]
                if got_val != exp_val:
                    errors.append(f"R{reg:X}={got_val:02X}, expected={exp_val:02X}")
            if case.expected_changed_memory is not None and tuple(res.changed_memory) != case.expected_changed_memory:
                errors.append(f"changed_mem={res.changed_memory}, expected={list(case.expected_changed_memory)}")

        tag = "PASS" if not errors else "FAIL"
        print(f"[{tag}] #{idx:02d} ({case.role:6s}) {case.name}")
        if errors:
            failed += 1
            for err in errors:
                print(f"       -> {err}")
        else:
            passed += 1
    print("-" * 72)
    print(f"Program suite: {passed}/{len(CASES)} passed, {failed} failed")
    return passed, failed


def main() -> int:
    _, failed = run_expected_cases()
    print("\nRunning unittest suite...")
    suite = unittest.defaultTestLoader.discover(str(Path(__file__).resolve().parent), pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=1)
    result = runner.run(suite)
    return 0 if (failed == 0 and result.wasSuccessful()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
