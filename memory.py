"""256-byte byte-addressable main memory for the Brookshear Vole machine."""

from __future__ import annotations

from pathlib import Path
import re

MEMORY_SIZE = 256
_HEX_RE = re.compile(r"^[0-9a-fA-F]+$")
_COMMENT_MARKERS = ("#", ";", "//")


def _strip_comment(line: str) -> str:
    """Remove any trailing comment starting with '#', ';', or '//'."""
    earliest: int | None = None
    for marker in _COMMENT_MARKERS:
        idx = line.find(marker)
        if idx != -1 and (earliest is None or idx < earliest):
            earliest = idx
    return line if earliest is None else line[:earliest]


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

    def load_program_text(self, text: str, start_address: int = 0) -> None:
        """Parse hex program text and load the resulting bytes into memory.

        Supports:
        - Comments starting with ``#``, ``;``, or ``//``.
        - Optional per-line hex address prefixes such as ``00: 2005`` or ``10: 20 05``.
        - Whitespace-separated tokens of 2 hex digits (1 byte), 4 hex digits
          (2 bytes, big-endian), or any even-length hex string.

        Raises:
            ValueError: On invalid hex digits, odd-length tokens, or invalid address prefixes.
        """
        cursor = start_address & 0xFF
        writes: list[tuple[int, int]] = []

        for line_number, raw_line in enumerate(text.splitlines(), start=1):
            cleaned = _strip_comment(raw_line).strip()
            if not cleaned:
                continue

            if ":" in cleaned:
                addr_part, data_part = cleaned.split(":", 1)
                addr_str = addr_part.strip()
                if not addr_str or not _HEX_RE.match(addr_str):
                    raise ValueError(
                        f"Line {line_number}: invalid address prefix {addr_part.strip()!r}"
                    )
                addr_val = int(addr_str, 16)
                if addr_val >= MEMORY_SIZE:
                    raise ValueError(
                        f"Line {line_number}: address 0x{addr_val:X} out of range (0x00..0xFF)"
                    )
                cursor = addr_val
                cleaned = data_part.strip()

            if not cleaned:
                continue

            for token in cleaned.split():
                if len(token) % 2 != 0 or not _HEX_RE.match(token):
                    raise ValueError(
                        f"Line {line_number}: invalid hex token {token!r}"
                    )
                for idx in range(0, len(token), 2):
                    byte_val = int(token[idx : idx + 2], 16)
                    writes.append((cursor, byte_val))
                    cursor = (cursor + 1) & 0xFF

        for addr, byte_val in writes:
            self.write(addr, byte_val)

    def load_program_file(self, path: str, start_address: int = 0) -> None:
        """Read a hex program file from ``path`` and load it into memory."""
        text = Path(path).read_text(encoding="utf-8")
        self.load_program_text(text, start_address=start_address)

    def snapshot(self) -> list[int]:
        """Return a copy of all 256 memory bytes as a list of ints."""
        return list(self._cells)

    def dump(self, only_nonzero: bool = False) -> str:
        """Format memory contents as human-readable hex.

        Args:
            only_nonzero: When True, emit ``ADDR: VAL`` lines for nonzero cells only
                (or ``(empty)`` if all cells are zero). When False, emit a 16x16 hex
                table with row headers ``00:`` .. ``F0:``.
        """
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
