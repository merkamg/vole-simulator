"""CLI and runner for the COE101 Brookshear Vole machine simulator."""

from __future__ import annotations

import argparse
import re
import sys

from cpu import CPU, DEFAULT_STEP_LIMIT, ExecutionResult
from memory import Memory, ProgramLoadError, changed_cells

_START_PC_RE = re.compile(r"[0-9a-fA-F]{1,2}")

__all__ = [
    "Memory",
    "ProgramLoadError",
    "changed_cells",
    "CPU",
    "DEFAULT_STEP_LIMIT",
    "ExecutionResult",
    "parse_start_pc",
    "format_result",
    "run_program_text",
    "run_program_file",
    "main",
]


def parse_start_pc(value: str) -> int:
    """Parse and validate a hex starting PC address in ``00``..``FF``."""
    cleaned = value.strip()
    if not _START_PC_RE.fullmatch(cleaned):
        raise ValueError(
            f"invalid --start address {value!r} (expected 1 or 2 hex digits in 00..FF)"
        )
    return int(cleaned, 16)


def format_result(
    result: ExecutionResult,
    include_trace: bool = False,
) -> str:
    """Format an ``ExecutionResult`` into OUTPUT, optional TRACE, and FINAL STATE sections."""
    sections: list[str] = []

    # 1. OUTPUT section
    output_lines: list[str] = ["OUTPUT:"]
    if result.outputs:
        output_lines.extend(str(line) for line in result.outputs)
    else:
        output_lines.append("(none)")
    sections.append("\n".join(output_lines))

    # 2. TRACE section (only when requested via --trace)
    if include_trace:
        trace_lines: list[str] = ["TRACE:"]
        if result.trace:
            for entry in result.trace:
                trace_lines.append(
                    f"Step {entry.step:4d} | PC={entry.pc_before:02X} | "
                    f"IR={entry.ir:04X} | {entry.disasm:<22s} | {entry.changes}"
                )
        else:
            trace_lines.append("(none)")
        sections.append("\n".join(trace_lines))

    # 3. FINAL STATE section
    state_lines: list[str] = [
        "FINAL STATE:",
        f"Status: {result.status} at PC={result.stop_pc:02X}",
        "Registers:",
    ]
    regs = result.final_registers
    for row_start in range(0, 16, 4):
        row = "  ".join(
            f"R{reg_idx:X}={regs[reg_idx] & 0xFF:02X}"
            for reg_idx in range(row_start, row_start + 4)
        )
        state_lines.append(f"  {row}")

    state_lines.append("Changed Memory:")
    if result.changed_memory:
        for addr, val in result.changed_memory:
            state_lines.append(f"  [{addr:02X}] = {val:02X}")
    else:
        state_lines.append("  (none)")

    sections.append("\n".join(state_lines))

    return "\n\n".join(sections)


def run_program_text(
    text: str,
    start_pc: int = 0,
    step_limit: int = DEFAULT_STEP_LIMIT,
) -> ExecutionResult:
    """Load program text into fresh memory and execute it on a Vole CPU."""
    memory = Memory()
    memory.load_program_text(text)
    cpu = CPU(memory, start_pc=start_pc, step_limit=step_limit)
    return cpu.run()


def run_program_file(
    path: str,
    start_pc: int = 0,
    step_limit: int = DEFAULT_STEP_LIMIT,
) -> ExecutionResult:
    """Load a program file into fresh memory and execute it on a Vole CPU."""
    memory = Memory()
    memory.load_program_file(path)
    cpu = CPU(memory, start_pc=start_pc, step_limit=step_limit)
    return cpu.run()


def _build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="vole.py",
        description="Run a COE101 Brookshear Vole machine program.",
    )
    parser.add_argument(
        "program",
        help="Path to a Vole program file (ADDRESS: VALUE per line).",
    )
    parser.add_argument(
        "--trace",
        action="store_true",
        default=False,
        help="Include step-by-step execution trace in output.",
    )
    parser.add_argument(
        "--start",
        default="00",
        metavar="XY",
        help="Starting PC address in hex (00..FF, default: 00).",
    )
    parser.add_argument(
        "--step-limit",
        type=int,
        default=DEFAULT_STEP_LIMIT,
        help=f"Maximum instruction steps before stopping (default: {DEFAULT_STEP_LIMIT}).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for running Vole programs."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        start_pc = parse_start_pc(args.start)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.step_limit <= 0:
        print("Error: --step-limit must be a positive integer", file=sys.stderr)
        return 1

    try:
        result = run_program_file(
            args.program,
            start_pc=start_pc,
            step_limit=args.step_limit,
        )
    except ProgramLoadError as exc:
        print(f"Error loading program:\n{exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"Error reading file {args.program!r}: {exc}", file=sys.stderr)
        return 1

    print(format_result(result, include_trace=args.trace))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
