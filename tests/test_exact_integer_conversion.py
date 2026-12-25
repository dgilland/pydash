from decimal import Decimal
from fractions import Fraction

import pytest

import pydash as pyd


@pytest.mark.parametrize(
    "value, expected",
    [
        (Decimal("9007199254740993"), 9007199254740993),
        (Decimal("9007199254740993.9"), 9007199254740993),
        (Decimal("-9007199254740993.9"), -9007199254740993),
        (Decimal("0.99999999999999999"), 0),
        (Decimal("1e400"), 10**400),
        (Fraction(2**60 + 1, 1), 2**60 + 1),
        (Fraction(2**61 + 3, 2), 2**60 + 1),
        (Fraction(-(2**61 + 3), 2), -(2**60 + 1)),
        (Decimal("Infinity"), 0),
        (Decimal("NaN"), 0),
    ],
)
def test_exact_numeric_integer_conversion(value, expected):
    assert pyd.to_integer(value) == expected
    assert pyd.chain(value).to_integer().value() == expected


@pytest.mark.parametrize("number_type", [Decimal, Fraction])
def test_numeric_subclass_retains_float_conversion(number_type):
    class FloatConvertible(number_type):
        def __float__(self):
            return 7.9

    value = FloatConvertible(10)
    assert pyd.to_integer(value) == 7
    assert pyd.chain(value).to_integer().value() == 7
