"""CLI and runner for the Brookshear Vole machine simulator."""

from __future__ import annotations

import argparse
import sys

from cpu import CPU, DEFAULT_STEP_LIMIT, ExecutionResult, TraceEntry
from memory import Memory


def _format_trace_entry(entry: TraceEntry) -> str:
    """Format a single execution trace entry."""
    return (
        f"Step {entry.step} | PC={entry.pc_before:02X} | "
        f"IR={entry.ir:04X} | {entry.description} | PC->{entry.pc_after:02X}"
    )


def _format_memory_dump(memory_cells: list[int], full_memory: bool) -> str:
    """Render a 256-byte memory snapshot using ``Memory.dump``."""
    mem = Memory()
    mem.load_bytes(memory_cells)
    return mem.dump(only_nonzero=not full_memory)


def format_result(
    result: ExecutionResult,
    include_trace: bool = True,
    full_memory: bool = False,
) -> str:
    """Format an ``ExecutionResult`` into structured OUTPUT, TRACE, and FINAL STATE sections."""
    sections: list[str] = []

    # OUTPUT section
    output_lines: list[str] = ["=== OUTPUT ==="]
    if result.status != "HALT":
        output_lines.append(f"[STATUS: {result.status}]")
    if result.outputs:
        output_lines.extend(str(line) for line in result.outputs)
    else:
        output_lines.append("(none)")
    sections.append("\n".join(output_lines))

    # TRACE section
    if include_trace:
        trace_lines: list[str] = ["=== TRACE ==="]
        if result.trace:
            for entry in result.trace:
                trace_lines.append(_format_trace_entry(entry))
        else:
            trace_lines.append("(none)")
        if result.status != "HALT":
            trace_lines.append(f"Status: {result.status}")
        sections.append("\n".join(trace_lines))

    # FINAL STATE section
    state_lines: list[str] = [
        "=== FINAL STATE ===",
        f"Status: {result.status}",
        f"Steps:  {result.steps}",
        f"PC:     {result.final_pc:02X}",
        f"IR:     {result.final_ir:04X}",
        "Registers:",
    ]
    regs = result.final_registers
    for row_start in range(0, 16, 4):
        row = "  ".join(
            f"R{reg_idx:X}={regs[reg_idx] & 0xFF:02X}"
            for reg_idx in range(row_start, row_start + 4)
        )
        state_lines.append(f"  {row}")

    mem_label = "Memory (full):" if full_memory else "Memory (non-zero):"
    state_lines.append(mem_label)
    state_lines.append(_format_memory_dump(result.final_memory, full_memory=full_memory))
    sections.append("\n".join(state_lines))

    return "\n\n".join(sections)


def run_program_text(
    text: str,
    step_limit: int = DEFAULT_STEP_LIMIT,
) -> ExecutionResult:
    """Load hex program text into fresh memory and execute it on a Vole CPU."""
    memory = Memory()
    memory.load_program_text(text)
    cpu = CPU(memory, step_limit=step_limit)
    return cpu.run()


def run_program_file(
    path: str,
    step_limit: int = DEFAULT_STEP_LIMIT,
) -> ExecutionResult:
    """Load a hex program file into fresh memory and execute it on a Vole CPU."""
    memory = Memory()
    memory.load_program_file(path)
    cpu = CPU(memory, step_limit=step_limit)
    return cpu.run()


def _build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="vole",
        description="Run a Brookshear Vole machine hex program.",
    )
    parser.add_argument(
        "program",
        nargs="?",
        help="Path to a Vole hex program file, or '-' to read from stdin.",
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read the Vole hex program from standard input.",
    )
    parser.add_argument(
        "--step-limit",
        type=int,
        default=DEFAULT_STEP_LIMIT,
        help=f"Maximum instruction steps before aborting (default: {DEFAULT_STEP_LIMIT}).",
    )
    parser.add_argument(
        "--no-trace",
        action="store_true",
        help="Omit the step-by-step execution trace from output.",
    )
    parser.add_argument(
        "--full-memory",
        action="store_true",
        help="Display the full 16x16 memory dump instead of only non-zero cells.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for running Vole programs."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.step_limit <= 0:
        parser.error("--step-limit must be a positive integer")

    read_stdin = args.stdin or args.program == "-"
    if args.stdin and args.program not in (None, "-"):
        parser.error("cannot specify both a program file and --stdin")
    if not read_stdin and args.program is None:
        parser.error("provide a program file, '-', or --stdin")

    try:
        if read_stdin:
            program_text = sys.stdin.read()
            result = run_program_text(program_text, step_limit=args.step_limit)
        else:
            result = run_program_file(args.program, step_limit=args.step_limit)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(
        format_result(
            result,
            include_trace=not args.no_trace,
            full_memory=args.full_memory,
        )
    )
    return 0 if result.status == "HALT" else 1


if __name__ == "__main__":
    raise SystemExit(main())
