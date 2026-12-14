"""Exact Brookshear (Appendix C / Chapter 1.7) 8-bit floating-point arithmetic.

Bit layout of 1 byte (0x00..0xFF):
- Bit 7 (MSB): sign s (0 = positive, 1 = negative)
- Bits 6..4:   3-bit exponent e in excess-4 notation (exp = e - 4, range -4..+3)
- Bits 3..0:   4-bit mantissa m representing binary fraction 0.m3 m2 m1 m0 (m / 16)

Exact mathematical value:
    (-1)^s * Fraction(m, 16) * (Fraction(2) ** (e - 4))
"""

from __future__ import annotations

from fractions import Fraction


def byte_to_fraction(byte: int) -> Fraction:
    """Convert an 8-bit Brookshear floating-point byte to an exact Fraction."""
    b = byte & 0xFF
    sign = (b >> 7) & 0x01
    e = (b >> 4) & 0x07
    m = b & 0x0F

    if m == 0:
        return Fraction(0)

    exp = e - 4
    magnitude = Fraction(m, 16) * (Fraction(2) ** exp)
    return -magnitude if sign else magnitude


def byte_to_float(byte: int) -> float:
    """Convert an 8-bit Brookshear floating-point byte to a Python float."""
    return float(byte_to_fraction(byte))


def fraction_to_byte(value: Fraction) -> int:
    """Encode an exact Fraction into an 8-bit Brookshear floating-point byte.

    Uses truncation toward zero when the mantissa exceeds 4 bits, subnormal
    representation for exp < -4 (e == 0), 0x00 on underflow to zero, and
    clamping to 0x7F / 0xFF on overflow (e > 7).
    """
    if not isinstance(value, Fraction):
        value = Fraction(value)

    if value == 0:
        return 0x00

    sign = 1 if value < 0 else 0
    mag = abs(value)

    # Normalize mag into [0.5, 1.0)
    exp = 0
    shifted = mag
    half = Fraction(1, 2)
    while shifted >= 1:
        shifted /= 2
        exp += 1
    while shifted < half:
        shifted *= 2
        exp -= 1

    e = exp + 4

    # Overflow: clamp to maximum representable magnitude (+/- 7.5)
    if e > 7:
        return (sign << 7) | 0x7F

    # Subnormal / underflow: shift down to exp = -4 (e = 0)
    if e < 0:
        m = int(mag * 256)
        if m == 0:
            return 0x00
        return (sign << 7) | (0 << 4) | (m & 0x0F)

    # Normal case (0 <= e <= 7): truncate mantissa to 4 bits (8 <= m <= 15)
    m = int(shifted * 16)
    return (sign << 7) | (e << 4) | m


def float_to_byte(value: float) -> int:
    """Encode a Python float into an 8-bit Brookshear floating-point byte."""
    return fraction_to_byte(Fraction(value))


def float8_add(a: int, b: int) -> int:
    """Add two 8-bit Brookshear floating-point bytes with exact intermediate math."""
    return fraction_to_byte(byte_to_fraction(a) + byte_to_fraction(b))


def format_float8(byte: int) -> str:
    """Return a human-readable debug string for an 8-bit floating-point byte."""
    b = byte & 0xFF
    s = (b >> 7) & 0x01
    e = (b >> 4) & 0x07
    m = b & 0x0F
    exp = e - 4
    val = byte_to_float(b)
    return f"0x{b:02X} ({s} {e:03b} {m:04b}) exp={exp:+d} (biased {e}) = {val}"
