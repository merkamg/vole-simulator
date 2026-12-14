"""Unit tests for Brookshear Section 1.7 8-bit floating-point arithmetic (float8.py)."""

from __future__ import annotations

import ast
import inspect
import unittest
from unittest.mock import patch

import float8
from float8 import (
    FloatOverflowError,
    decode_float8,
    encode_float8,
    float8_add,
    float8_to_float,
    format_float8_value,
)


class TestFloat8DecodeEncode(unittest.TestCase):
    """Test bit-level decode, normalize/truncate encode, and display helpers."""

    def test_textbook_examples(self) -> None:
        # 0x6B = 0 110 1011 -> +1 * (11/16) * 2^(6-4) = 2.75
        self.assertEqual(decode_float8(0x6B), (0, 2, 0b1011))
        self.assertEqual(encode_float8(0, 2, 0b1011), 0x6B)
        self.assertEqual(float8_to_float(0x6B), 2.75)
        self.assertEqual(format_float8_value(0x6B), "2.75")

        # 0xBC = 1 011 1100 -> -1 * (12/16) * 2^(3-4) = -0.375
        self.assertEqual(decode_float8(0xBC), (1, -1, 0b1100))
        self.assertEqual(encode_float8(1, -1, 0b1100), 0xBC)
        self.assertEqual(float8_to_float(0xBC), -0.375)
        self.assertEqual(format_float8_value(0xBC), "-0.375")

        # 0x59 = 0 101 1001 -> +1 * (9/16) * 2^(5-4) = 1.125
        self.assertEqual(decode_float8(0x59), (0, 1, 0b1001))
        self.assertEqual(encode_float8(0, 1, 0b1001), 0x59)
        self.assertEqual(float8_to_float(0x59), 1.125)
        self.assertEqual(format_float8_value(0x59), "1.125")

        # 0x6A = 0 110 1010 -> 2.5
        self.assertEqual(decode_float8(0x6A), (0, 2, 0b1010))
        self.assertEqual(float8_to_float(0x6A), 2.5)
        self.assertEqual(format_float8_value(0x6A), "2.5")

    def test_zero_representations(self) -> None:
        for zero_byte in (0x00, 0x10, 0x40, 0x70, 0x80, 0xC0, 0xF0):
            _, _, mant = decode_float8(zero_byte)
            self.assertEqual(mant, 0)
            self.assertEqual(float8_to_float(zero_byte), 0.0)
            self.assertEqual(format_float8_value(zero_byte), "0")

        self.assertEqual(encode_float8(0, 0, 0), 0x00)
        self.assertEqual(encode_float8(1, 3, 0), 0x00)
        self.assertEqual(encode_float8(1, -4, 0), 0x00)

    def test_extremes_and_byte_masking(self) -> None:
        # Max positive and negative: +/- 7.5
        self.assertEqual(decode_float8(0x7F), (0, 3, 0x0F))
        self.assertEqual(float8_to_float(0x7F), 7.5)
        self.assertEqual(format_float8_value(0x7F), "7.5")

        self.assertEqual(decode_float8(0xFF), (1, 3, 0x0F))
        self.assertEqual(float8_to_float(0xFF), -7.5)
        self.assertEqual(format_float8_value(0xFF), "-7.5")

        # Minimum normalized magnitude: 0x08 = 0.03125, 0x88 = -0.03125
        self.assertEqual(decode_float8(0x08), (0, -4, 0x08))
        self.assertEqual(float8_to_float(0x08), 0.03125)
        self.assertEqual(format_float8_value(0x08), "0.03125")

        self.assertEqual(decode_float8(0x88), (1, -4, 0x08))
        self.assertEqual(float8_to_float(0x88), -0.03125)
        self.assertEqual(format_float8_value(0x88), "-0.03125")

        # Exact formatting for 7-sig-fig normalized byte 0x09 = 9/256 = 0.03515625
        self.assertEqual(format_float8_value(0x09), "0.03515625")

        # Masking values outside 0..255
        self.assertEqual(decode_float8(0x16B), (0, 2, 0b1011))
        self.assertEqual(decode_float8(-1), (1, 3, 0x0F))

    def test_encode_normalization_truncation_overflow_underflow(self) -> None:
        # Right shift + truncation (never rounds): 0b10101 (21) with exp=1 -> mant=0b1010, exp=2 -> 0x6A
        self.assertEqual(encode_float8(0, 1, 0b10101), 0x6A)
        # All 1s truncated, not rounded up: 0b11111 (31) with exp=2 -> mant=0b1111, exp=3 -> 0x7F
        self.assertEqual(encode_float8(0, 2, 0b11111), 0x7F)
        # Negative truncation toward zero: -2.625 -> -2.5 (0xEA)
        self.assertEqual(encode_float8(1, 1, 0b10101), 0xEA)

        # Left shift normalization: 0b0010 with exp=0 -> mant=0b1000, exp=-2 -> 0x28 (0.125)
        self.assertEqual(encode_float8(0, 0, 0b0010), 0x28)
        self.assertEqual(float8_to_float(0x28), 0.125)

        # Underflow below exp = -4 returns 0x00
        self.assertEqual(encode_float8(0, -4, 0b0111), 0x00)
        self.assertEqual(encode_float8(1, -4, 0b0001), 0x00)
        self.assertEqual(encode_float8(0, -5, 0b1000), 0x00)

        # Overflow above exp = 3 raises FloatOverflowError("FLOAT OVERFLOW")
        with self.assertRaises(FloatOverflowError) as ctx_pos:
            encode_float8(0, 4, 0b1000)
        self.assertEqual(str(ctx_pos.exception), "FLOAT OVERFLOW")

        with self.assertRaises(FloatOverflowError) as ctx_neg:
            encode_float8(1, 3, 0b10000)
        self.assertEqual(str(ctx_neg.exception), "FLOAT OVERFLOW")

        # Negative mantissa rejected
        with self.assertRaises(ValueError):
            encode_float8(0, 0, -1)

    def test_roundtrip_all_normalized_bytes(self) -> None:
        for byte in range(256):
            sign, exp, mant = decode_float8(byte)
            if byte == 0x00 or mant >= 8:
                self.assertEqual(encode_float8(sign, exp, mant), byte)


class TestFloat8Add(unittest.TestCase):
    """Test Brookshear 8-bit floating-point addition (op-code 6)."""

    def test_textbook_positive_addition(self) -> None:
        # 1.5 (0x5C) + 1.25 (0x5A) = 2.75 (0x6B)
        self.assertEqual(float8_to_float(0x5C), 1.5)
        self.assertEqual(float8_to_float(0x5A), 1.25)
        res = float8_add(0x5C, 0x5A)
        self.assertEqual(res, 0x6B)
        self.assertEqual(float8_to_float(res), 2.75)

    def test_truncation_not_rounding(self) -> None:
        # 2.5 (0x6A) + 0.125 (0x28) = 2.625 -> truncates to 2.5 (0x6A)
        self.assertEqual(float8_to_float(0x6A), 2.5)
        self.assertEqual(float8_to_float(0x28), 0.125)
        self.assertEqual(float8_add(0x6A, 0x28), 0x6A)
        self.assertEqual(float8_add(0x28, 0x6A), 0x6A)

        # -2.5 (0xEA) + (-0.125) (0xA8) = -2.625 -> truncates to -2.5 (0xEA)
        self.assertEqual(float8_add(0xEA, 0xA8), 0xEA)

    def test_cancellation_to_zero(self) -> None:
        # 2.5 + (-2.5) = 0x00
        self.assertEqual(float8_add(0x6A, 0xEA), 0x00)
        # 7.5 + (-7.5) = 0x00
        self.assertEqual(float8_add(0x7F, 0xFF), 0x00)
        # 0.03125 + (-0.03125) = 0x00
        self.assertEqual(float8_add(0x08, 0x88), 0x00)
        # 0 + 0 = 0x00 (including alternate zero encodings)
        self.assertEqual(float8_add(0x00, 0x00), 0x00)
        self.assertEqual(float8_add(0x80, 0x70), 0x00)

    def test_zero_identity(self) -> None:
        self.assertEqual(float8_add(0x00, 0x6B), 0x6B)
        self.assertEqual(float8_add(0x6B, 0x00), 0x6B)
        self.assertEqual(float8_add(0x80, 0xBC), 0xBC)
        self.assertEqual(float8_add(0xBC, 0x50), 0xBC)

    def test_negative_and_positive_subtraction(self) -> None:
        # 1.5 (0x5C) + (-0.5) (0xC8) = 1.0 (0x58)
        self.assertEqual(float8_to_float(0xC8), -0.5)
        self.assertEqual(float8_add(0x5C, 0xC8), 0x58)
        self.assertEqual(float8_to_float(0x58), 1.0)

        # 0.5 (0x48) + (-1.5) (0xDC) = -1.0 (0xD8)
        self.assertEqual(float8_add(0x48, 0xDC), 0xD8)
        self.assertEqual(float8_to_float(0xD8), -1.0)

        # 2.75 (0x6B) + (-0.375) (0xBC) = 2.375 -> truncates to 2.25 (0x69)
        res = float8_add(0x6B, 0xBC)
        self.assertEqual(res, 0x69)
        self.assertEqual(float8_to_float(res), 2.25)

        # -2.75 (0xEB) + 0.375 (0x3C) = -2.375 -> truncates to -2.25 (0xE9)
        res_neg = float8_add(0xEB, 0x3C)
        self.assertEqual(res_neg, 0xE9)
        self.assertEqual(float8_to_float(res_neg), -2.25)

        # -1.5 (0xDC) + (-1.25) (0xDA) = -2.75 (0xEB)
        self.assertEqual(float8_add(0xDC, 0xDA), 0xEB)

    def test_overflow_raises_float_overflow_error(self) -> None:
        # 4.0 (0x78) + 4.0 (0x78) = 8.0 -> exp=4 > 3 -> FLOAT OVERFLOW
        self.assertEqual(float8_to_float(0x78), 4.0)
        with self.assertRaises(FloatOverflowError) as ctx_pos:
            float8_add(0x78, 0x78)
        self.assertEqual(str(ctx_pos.exception), "FLOAT OVERFLOW")

        # -4.0 (0xF8) + (-4.0) (0xF8) = -8.0 -> exp=4 > 3 -> FLOAT OVERFLOW
        self.assertEqual(float8_to_float(0xF8), -4.0)
        with self.assertRaises(FloatOverflowError) as ctx_neg:
            float8_add(0xF8, 0xF8)
        self.assertEqual(str(ctx_neg.exception), "FLOAT OVERFLOW")

        # 7.5 (0x7F) + 0.5 (0x48) = 8.0 -> FLOAT OVERFLOW
        with self.assertRaises(FloatOverflowError):
            float8_add(0x7F, 0x48)

        # -7.5 (0xFF) + (-0.5) (0xC8) = -8.0 -> FLOAT OVERFLOW
        with self.assertRaises(FloatOverflowError):
            float8_add(0xFF, 0xC8)

        # Non-overflow boundary: 7.5 (0x7F) + 0.25 (0x38) = 7.75 -> truncates to 7.5 (0x7F)
        self.assertEqual(float8_add(0x7F, 0x38), 0x7F)

    def test_underflow_below_min_exponent_returns_zero(self) -> None:
        # 9/256 (0x09) + (-8/256) (0x88) = 1/256 -> normalized exp = -7 < -4 -> 0x00
        self.assertEqual(float8_add(0x09, 0x88), 0x00)
        # 15/256 (0x0F) + (-8/256) (0x88) = 7/256 -> normalized exp = -5 < -4 -> 0x00
        self.assertEqual(float8_add(0x0F, 0x88), 0x00)
        # Negative underflow: -9/256 (0x89) + 8/256 (0x08) = -1/256 -> 0x00
        self.assertEqual(float8_add(0x89, 0x08), 0x00)
        # Unnormalized value smaller than 1/32 added to zero underflows to 0x00
        self.assertEqual(float8_add(0x04, 0x00), 0x00)

        # Exact minimum normalized boundary does NOT underflow:
        # 1/16 (0x18) + (-1/32) (0x88) = 1/32 -> 0x08
        self.assertEqual(float8_add(0x18, 0x88), 0x08)
        self.assertEqual(float8_to_float(0x08), 0.03125)

    def test_commutativity_across_sample_pairs(self) -> None:
        sample = [0x00, 0x08, 0x0F, 0x28, 0x48, 0x5A, 0x5C, 0x6A, 0x6B, 0x78, 0x7F,
                  0x80, 0x88, 0xBC, 0xC8, 0xEA, 0xF8, 0xFF]
        for a in sample:
            for b in sample:
                try:
                    ab = float8_add(a, b)
                except FloatOverflowError:
                    with self.assertRaises(FloatOverflowError):
                        float8_add(b, a)
                else:
                    self.assertEqual(ab, float8_add(b, a))


class TestFloat8PureBitConstraints(unittest.TestCase):
    """Verify float8 arithmetic strictly avoids Fraction, Decimal, and Python float."""

    def test_no_forbidden_imports_in_module(self) -> None:
        source = inspect.getsource(float8)
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertNotIn(alias.name, {"fractions", "decimal"})
            elif isinstance(node, ast.ImportFrom):
                self.assertNotIn(node.module, {"fractions", "decimal"})

    def test_no_float_or_true_division_in_arithmetic_functions(self) -> None:
        for fn in (decode_float8, encode_float8, float8_add):
            tree = ast.parse(inspect.getsource(fn))
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant):
                    self.assertNotIsInstance(
                        node.value,
                        float,
                        f"Float literal found in {fn.__name__}",
                    )
                if isinstance(node, ast.Name):
                    self.assertNotEqual(
                        node.id,
                        "float",
                        f"Reference to float found in {fn.__name__}",
                    )
                if isinstance(node, ast.BinOp):
                    self.assertNotIsInstance(
                        node.op,
                        ast.Div,
                        f"True division (/) found in {fn.__name__}",
                    )

    def test_float8_add_runtime_does_not_call_float_conversion(self) -> None:
        with patch.object(float8, "float8_to_float", side_effect=AssertionError("must not call float8_to_float")):
            res = float8_add(0x5C, 0x5A)
            self.assertIs(type(res), int)
            self.assertEqual(res, 0x6B)


if __name__ == "__main__":
    unittest.main()
