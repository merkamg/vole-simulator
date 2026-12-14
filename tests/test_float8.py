"""Unit tests for Brookshear 8-bit floating-point arithmetic (float8.py)."""

from fractions import Fraction
import unittest

from float8 import (
    byte_to_float,
    byte_to_fraction,
    float8_add,
    float_to_byte,
    format_float8,
    fraction_to_byte,
)


class TestFloat8Conversion(unittest.TestCase):
    """Test Brookshear textbook examples and edge cases for float8 encoding/decoding."""

    def test_textbook_examples_decode(self) -> None:
        # 0x6B = 0110 1011 -> +1 * (11/16) * 2^(6-4) = 2.75
        self.assertEqual(byte_to_fraction(0x6B), Fraction(11, 4))
        self.assertEqual(byte_to_float(0x6B), 2.75)

        # 0xBC = 1011 1100 -> -1 * (12/16) * 2^(3-4) = -0.375
        self.assertEqual(byte_to_fraction(0xBC), Fraction(-3, 8))
        self.assertEqual(byte_to_float(0xBC), -0.375)

        # 0x59 = 0101 1001 -> +1 * (9/16) * 2^(5-4) = 1.125 (1 1/8)
        self.assertEqual(byte_to_fraction(0x59), Fraction(9, 8))
        self.assertEqual(byte_to_float(0x59), 1.125)

    def test_textbook_examples_encode_and_truncation(self) -> None:
        # 2.75 -> 0x6B
        self.assertEqual(fraction_to_byte(Fraction(11, 4)), 0x6B)
        self.assertEqual(float_to_byte(2.75), 0x6B)

        # -0.375 -> 0xBC
        self.assertEqual(fraction_to_byte(Fraction(-3, 8)), 0xBC)
        self.assertEqual(float_to_byte(-0.375), 0xBC)

        # 1.125 (1 1/8) -> 0x59 (01011001)
        self.assertEqual(fraction_to_byte(Fraction(9, 8)), 0x59)
        self.assertEqual(float_to_byte(1.125), 0x59)

        # 2.625 (2 5/8) truncates to 2.5 -> 0x6A
        self.assertEqual(fraction_to_byte(Fraction(21, 8)), 0x6A)
        self.assertEqual(float_to_byte(2.625), 0x6A)
        self.assertEqual(byte_to_float(0x6A), 2.5)

        # Negative truncation toward zero: -2.625 -> -2.5 (0xEA)
        self.assertEqual(float_to_byte(-2.625), 0xEA)
        self.assertEqual(byte_to_float(0xEA), -2.5)

    def test_zeros_extremes_and_min_normalized(self) -> None:
        # Positive and negative zero
        self.assertEqual(byte_to_fraction(0x00), Fraction(0))
        self.assertEqual(byte_to_float(0x00), 0.0)
        self.assertEqual(byte_to_fraction(0x80), Fraction(0))
        self.assertEqual(byte_to_float(0x80), 0.0)
        self.assertEqual(fraction_to_byte(Fraction(0)), 0x00)
        self.assertEqual(float_to_byte(0.0), 0x00)
        self.assertEqual(float_to_byte(-0.0), 0x00)

        # Max positive and max negative
        self.assertEqual(byte_to_fraction(0x7F), Fraction(15, 2))
        self.assertEqual(byte_to_float(0x7F), 7.5)
        self.assertEqual(float_to_byte(7.5), 0x7F)

        self.assertEqual(byte_to_fraction(0xFF), Fraction(-15, 2))
        self.assertEqual(byte_to_float(0xFF), -7.5)
        self.assertEqual(float_to_byte(-7.5), 0xFF)

        # Min positive normalized: 0x08 = 1/32 = 0.03125
        self.assertEqual(byte_to_fraction(0x08), Fraction(1, 32))
        self.assertEqual(byte_to_float(0x08), 0.03125)
        self.assertEqual(fraction_to_byte(Fraction(1, 32)), 0x08)

    def test_subnormal_underflow_and_overflow(self) -> None:
        # Subnormal values (e == 0, 1 <= m <= 7): m / 256
        for m in range(1, 8):
            pos = m
            neg = 0x80 | m
            self.assertEqual(byte_to_fraction(pos), Fraction(m, 256))
            self.assertEqual(fraction_to_byte(Fraction(m, 256)), pos)
            self.assertEqual(byte_to_fraction(neg), Fraction(-m, 256))
            self.assertEqual(fraction_to_byte(Fraction(-m, 256)), neg)

        # Subnormal truncation toward zero
        self.assertEqual(fraction_to_byte(Fraction(3, 512)), 0x01)
        self.assertEqual(fraction_to_byte(Fraction(-3, 512)), 0x81)

        # Underflow to zero (magnitude < 1/256)
        self.assertEqual(fraction_to_byte(Fraction(1, 512)), 0x00)
        self.assertEqual(fraction_to_byte(Fraction(-1, 512)), 0x00)

        # Overflow clamping (e > 7)
        self.assertEqual(fraction_to_byte(Fraction(8, 1)), 0x7F)
        self.assertEqual(fraction_to_byte(Fraction(100, 1)), 0x7F)
        self.assertEqual(fraction_to_byte(Fraction(-8, 1)), 0xFF)
        self.assertEqual(fraction_to_byte(Fraction(-100, 1)), 0xFF)

    def test_byte_masking(self) -> None:
        # Upper bits beyond 8 bits should be masked out
        self.assertEqual(byte_to_fraction(0x16B), Fraction(11, 4))
        self.assertEqual(byte_to_fraction(-1), Fraction(-15, 2))  # -1 & 0xFF == 0xFF

    def test_roundtrip_all_normalized_and_subnormal_bytes(self) -> None:
        # Every canonical byte (mantissa MSB=1 for e>0, or e==0 with m>0, plus 0x00) roundtrips
        for b in range(256):
            e = (b >> 4) & 0x07
            m = b & 0x0F
            is_canonical = (b == 0x00) or (e == 0 and m > 0) or (e > 0 and m >= 8)
            if is_canonical:
                self.assertEqual(
                    fraction_to_byte(byte_to_fraction(b)),
                    b,
                    f"Canonical byte 0x{b:02X} failed roundtrip",
                )

    def test_format_float8(self) -> None:
        formatted = format_float8(0x6B)
        self.assertIn("0 110 1011", formatted)
        self.assertIn("+2", formatted)
        self.assertIn("6", formatted)
        self.assertIn("2.75", formatted)

        formatted_neg = format_float8(0xBC)
        self.assertIn("1 011 1100", formatted_neg)
        self.assertIn("-1", formatted_neg)
        self.assertIn("-0.375", formatted_neg)


class TestFloat8Add(unittest.TestCase):
    """Test Brookshear 8-bit floating-point addition."""

    def test_positive_plus_positive(self) -> None:
        # 1.5 (0x5C) + 1.25 (0x5A) = 2.75 (0x6B)
        a = float_to_byte(1.5)
        b = float_to_byte(1.25)
        self.assertEqual(a, 0x5C)
        self.assertEqual(b, 0x5A)
        result = float8_add(a, b)
        self.assertEqual(result, 0x6B)
        self.assertEqual(byte_to_float(result), 2.75)

    def test_positive_plus_negative_cancellation(self) -> None:
        # 2.5 (0x6A) + (-2.5) (0xEA) = 0.0 (0x00)
        a = float_to_byte(2.5)
        b = float_to_byte(-2.5)
        self.assertEqual(a, 0x6A)
        self.assertEqual(b, 0xEA)
        self.assertEqual(float8_add(a, b), 0x00)

    def test_negative_plus_negative(self) -> None:
        # -1.5 + (-1.25) = -2.75 (0xEB)
        a = float_to_byte(-1.5)
        b = float_to_byte(-1.25)
        result = float8_add(a, b)
        self.assertEqual(result, 0xEB)
        self.assertEqual(byte_to_float(result), -2.75)

    def test_truncation_during_addition(self) -> None:
        # 2.5 + 0.125 = 2.625 -> truncates to 2.5 (0x6A)
        a = float_to_byte(2.5)
        b = float_to_byte(0.125)
        result = float8_add(a, b)
        self.assertEqual(result, 0x6A)
        self.assertEqual(byte_to_float(result), 2.5)

    def test_underflow_to_subnormal_and_zero(self) -> None:
        # 1/32 (0x08) + (-3/128) (-0x06) = 1/128 = 2/256 -> subnormal 0x02
        pos = fraction_to_byte(Fraction(1, 32))
        neg = fraction_to_byte(Fraction(-3, 128))
        res_sub = float8_add(pos, neg)
        self.assertEqual(res_sub, 0x02)
        self.assertEqual(byte_to_fraction(res_sub), Fraction(1, 128))

        # 1/256 + (-1/256) = 0 -> 0x00
        self.assertEqual(float8_add(0x01, 0x81), 0x00)

        # Adding smallest subnormals: 1/256 + 1/256 = 2/256 -> 0x02
        self.assertEqual(float8_add(0x01, 0x01), 0x02)

    def test_overflow_clamping(self) -> None:
        # 7.5 + 1.0 -> clamps to 7.5 (0x7F)
        self.assertEqual(float8_add(0x7F, float_to_byte(1.0)), 0x7F)
        # 5.0 + 5.0 = 10.0 -> clamps to 7.5 (0x7F)
        self.assertEqual(float8_add(float_to_byte(5.0), float_to_byte(5.0)), 0x7F)
        # -7.5 + (-1.0) -> clamps to -7.5 (0xFF)
        self.assertEqual(float8_add(0xFF, float_to_byte(-1.0)), 0xFF)
        # -5.0 + (-5.0) = -10.0 -> clamps to -7.5 (0xFF)
        self.assertEqual(float8_add(float_to_byte(-5.0), float_to_byte(-5.0)), 0xFF)


if __name__ == "__main__":
    unittest.main()
