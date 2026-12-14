"""Brookshear (Section 1.7 / Appendix C) 8-bit floating-point arithmetic.

Bit layout of 1 byte (0x00..0xFF):
- Bit 7 (MSB): sign s (0 = positive, 1 = negative)
- Bits 6..4:   3-bit exponent e in excess-4 notation (exp = e - 4, range -4..+3)
- Bits 3..0:   4-bit mantissa m with radix point to the left (0.m3 m2 m1 m0)

Zero is represented by 0x00 (and any byte with mantissa m == 0 represents 0).
All arithmetic (decode, align, add, normalize, truncate) uses pure integer and
bit operations only — never Python ``float``, ``fractions.Fraction``, or
``decimal.Decimal``. Python ``float`` is used solely in ``float8_to_float``
(and ``format_float8_value``) for display output (op-code F, X=3).
"""

from __future__ import annotations

__all__ = [
    "FloatOverflowError",
    "decode_float8",
    "encode_float8",
    "float8_add",
    "float8_to_float",
    "format_float8_value",
]


class FloatOverflowError(Exception):
    """Raised when a Brookshear 8-bit floating-point result overflows (exp > 3)."""


def decode_float8(byte: int) -> tuple[int, int, int]:
    """Decode an 8-bit Brookshear float byte into ``(sign, exp, mant)``.

    Uses pure bit operations:
    - ``sign``: 0 (positive) or 1 (negative)
    - ``exp``:  unbiased exponent in range ``-4..+3`` (excess-4)
    - ``mant``: 4-bit integer mantissa in range ``0..15``
    """
    b = byte & 0xFF
    sign = (b >> 7) & 1
    exp = ((b >> 4) & 0x07) - 4
    mant = b & 0x0F
    return sign, exp, mant


def encode_float8(sign: int, exp: int, mant: int) -> int:
    """Normalize, truncate, and encode ``(sign, exp, mant)`` into an 8-bit float byte.

    ``mant`` is a non-negative integer representing ``mant * 2^(exp - 4)``.
    Normalization uses pure bit shifts (truncating extra low bits, never rounding).

    - If ``mant == 0``: returns ``0x00``.
    - If normalized ``exp > 3``: raises ``FloatOverflowError("FLOAT OVERFLOW")``.
    - If normalized ``exp < -4``: underflows to ``0x00``.
    """
    if mant < 0:
        raise ValueError("mantissa must be non-negative")
    if mant == 0:
        return 0x00

    bits = mant.bit_length()
    if bits > 4:
        shift = bits - 4
        mant >>= shift
        exp += shift
    elif bits < 4:
        shift = 4 - bits
        mant <<= shift
        exp -= shift

    if exp > 3:
        raise FloatOverflowError("FLOAT OVERFLOW")
    if exp < -4:
        return 0x00

    exp_bits = (exp + 4) & 0x07
    return ((sign & 1) << 7) | (exp_bits << 4) | (mant & 0x0F)


def float8_add(a: int, b: int) -> int:
    """Add two 8-bit Brookshear floating-point bytes using pure integer/bit ops.

    Decodes both operands, aligns mantissas to the smaller exponent via left
    shifts, performs signed integer addition, and normalizes/truncates the
    result with ``encode_float8``.
    """
    sign_a, exp_a, mant_a = decode_float8(a)
    sign_b, exp_b, mant_b = decode_float8(b)

    if mant_a == 0 and mant_b == 0:
        return 0x00
    if mant_a == 0:
        return encode_float8(sign_b, exp_b, mant_b)
    if mant_b == 0:
        return encode_float8(sign_a, exp_a, mant_a)

    common_exp = exp_a if exp_a < exp_b else exp_b
    aligned_a = mant_a << (exp_a - common_exp)
    aligned_b = mant_b << (exp_b - common_exp)

    total = (-aligned_a if sign_a else aligned_a) + (-aligned_b if sign_b else aligned_b)
    if total == 0:
        return 0x00

    if total < 0:
        res_sign = 1
        res_mag = -total
    else:
        res_sign = 0
        res_mag = total

    return encode_float8(res_sign, common_exp, res_mag)


def float8_to_float(byte: int) -> float:
    """Convert an 8-bit Brookshear float byte to a Python ``float`` for display."""
    sign, exp, mant = decode_float8(byte)
    if mant == 0:
        return 0.0
    return (-1.0 if sign else 1.0) * (mant / 16.0) * (2.0 ** exp)


def format_float8_value(byte: int) -> str:
    """Format an 8-bit Brookshear float byte cleanly for display output."""
    val = float8_to_float(byte)
    return f"{val:.10g}"
