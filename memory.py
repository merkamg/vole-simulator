"""256-byte byte-addressable main memory and strict program loader for Brookshear Vole."""

from __future__ import annotations

from pathlib import Path
import re

MEMORY_SIZE = 256
_ADDR_RE = re.compile(r"[0-9a-fA-F]{1,2}")
_VALUE_RE = re.compile(r"[0-9a-fA-F]{2}|[0-9a-fA-F]{4}")


class ProgramLoadError(Exception):
    """Raised when a Vole program contains one or more invalid lines."""

    def __init__(self, errors: list[tuple[int, str]]) -> None:
        self.errors: list[tuple[int, str]] = list(errors)
        super().__init__(self._format_errors())

    def _format_errors(self) -> str:
        return "\n".join(f"Line {line_no}: {msg}" for line_no, msg in self.errors)

    def __str__(self) -> str:
        return self._format_errors()


def changed_cells(initial: list[int], final: list[int]) -> list[tuple[int, int]]:
    """Return ``[(addr, val), ...]`` for every address where ``final[addr] != initial[addr]``."""
    if len(initial) != len(final):
        raise ValueError(
            f"Memory snapshots must have equal length ({len(initial)} != {len(final)})"
        )
    return [
        (addr, final_val & 0xFF)
        for addr, (init_val, final_val) in enumerate(zip(initial, final))
        if (final_val & 0xFF) != (init_val & 0xFF)
    ]


class Memory:
    """256-byte main memory addressed by 8-bit unsigned addresses (0x00..0xFF)."""

    def __init__(self) -> None:
        """Initialize 256 zeroed memory cells."""
        self._cells: bytearray = bytearray(MEMORY_SIZE)

    def reset(self) -> None:
        """Zero all 256 bytes of memory."""
        self._cells = bytearray(MEMORY_SIZE)

    def read(self, address: int) -> int:
        """Return the unsigned byte at ``address & 0xFF``."""
        return self._cells[address & 0xFF]

    def write(self, address: int, value: int) -> None:
        """Write ``value & 0xFF`` to ``address & 0xFF``."""
        self._cells[address & 0xFF] = value & 0xFF

    def read_word(self, address: int) -> tuple[int, int]:
        """Return the two consecutive bytes at ``address`` and ``(address + 1) & 0xFF``."""
        return (self.read(address), self.read((address + 1) & 0xFF))

    def load_bytes(
        self,
        data: list[int] | bytes | bytearray,
        start_address: int = 0,
    ) -> None:
        """Load bytes sequentially starting at ``start_address``, wrapping mod 256."""
        for offset, byte in enumerate(data):
            self.write((start_address + offset) & 0xFF, byte)

    def snapshot(self) -> list[int]:
        """Return a copy of all 256 memory bytes as a list of ints."""
        return list(self._cells)

    @staticmethod
    def changed_cells(initial: list[int], final: list[int]) -> list[tuple[int, int]]:
        """Return ``[(addr, val), ...]`` for every address where ``final[addr] != initial[addr]``."""
        return changed_cells(initial, final)

    def load_program_text(self, text: str) -> None:
        """Parse strict ``ADDRESS: VALUE`` hex program text and load bytes into memory.

        Input rules (COE101 Vole specification):
        - One entry per line: ``ADDRESS: VALUE`` with optional comments after ``;``.
        - Blank lines and comment-only lines are ignored.
        - Every non-empty line must contain ``:`` separating ``ADDRESS`` and ``VALUE``.
        - ``ADDRESS`` must be 1 or 2 valid hex digits (``00``..``FF``, case-insensitive).
        - ``VALUE`` must be a single token of either 4 hex digits (2 bytes written to
          ``addr`` and ``(addr + 1) & 0xFF``) or 2 hex digits (1 byte written to ``addr``).

        Scans all lines and collects every invalid line into ``ProgramLoadError``.
        If any line is invalid, memory is not modified.
        """
        errors: list[tuple[int, str]] = []
        writes: list[tuple[int, int]] = []

        for line_no, raw_line in enumerate(text.splitlines(), start=1):
            cleaned = raw_line.split(";", 1)[0].strip()
            if not cleaned:
                continue

            if ":" not in cleaned:
                errors.append(
                    (line_no, f"missing ':' separator in {cleaned!r}")
                )
                continue

            addr_part, value_part = cleaned.split(":", 1)
            addr_str = addr_part.strip()
            value_str = value_part.strip()

            line_problems: list[str] = []
            addr_val: int | None = None

            if not addr_str:
                line_problems.append("missing address before ':'")
            elif not _ADDR_RE.fullmatch(addr_str):
                line_problems.append(
                    f"invalid address {addr_str!r} (expected 1 or 2 hex digits in 00..FF)"
                )
            else:
                addr_val = int(addr_str, 16)

            if not value_str:
                line_problems.append("missing value after ':'")
            elif not _VALUE_RE.fullmatch(value_str):
                line_problems.append(
                    f"invalid value {value_str!r} (expected a single 2- or 4-digit hex token)"
                )

            if line_problems:
                errors.append((line_no, "; ".join(line_problems)))
                continue

            assert addr_val is not None
            if len(value_str) == 2:
                writes.append((addr_val, int(value_str, 16)))
            else:
                hi = int(value_str[0:2], 16)
                lo = int(value_str[2:4], 16)
                writes.append((addr_val, hi))
                writes.append(((addr_val + 1) & 0xFF, lo))

        if errors:
            raise ProgramLoadError(errors)

        for addr, byte_val in writes:
            self.write(addr, byte_val)

    def load_program_file(self, path: str) -> None:
        """Read a UTF-8 hex program file from ``path`` and load it into memory."""
        try:
            text = Path(path).read_text(encoding="utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ProgramLoadError(
                [(1, f"file is not valid UTF-8 text ({exc.reason})")]
            ) from exc
        self.load_program_text(text)

    def dump(self, only_nonzero: bool = False) -> str:
        """Format memory contents as human-readable hex."""
        if only_nonzero:
            lines = [
                f"{addr:02X}: {val:02X}"
                for addr, val in enumerate(self._cells)
                if val != 0
            ]
            return "\n".join(lines) if lines else "(empty)"

        header = "    " + " ".join(f"{col:02X}" for col in range(16))
        rows = [header]
        for row_start in range(0, MEMORY_SIZE, 16):
            cells = " ".join(
                f"{self._cells[row_start + col]:02X}" for col in range(16)
            )
            rows.append(f"{row_start:02X}: {cells}")
        return "\n".join(rows)
