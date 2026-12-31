from collections import UserDict
from decimal import Decimal, Inexact, localcontext
from fractions import Fraction
import math
from types import MappingProxyType

import pytest

import pydash as _


parametrize = pytest.mark.parametrize


@parametrize(
    "case,expected",
    [
        ((5, 3), 8),
        # None is replaced by the identity default, as in subtract,
        # multiply and divide, instead of raising TypeError.
        ((None, 1), 1),
        ((1, None), 1),
        ((None, None), 0),
        # Numeric strings are converted, as in the other math operators,
        # instead of being concatenated.
        (("10", "5"), 15.0),
        (("10", 5), 15.0),
        # Non-numeric operands keep their native addition behavior.
        (([1], [2]), [1, 2]),
        (("a", "b"), "ab"),
    ],
)
def test_add(case, expected):
    assert _.add(*case) == expected


@parametrize(
    "case,expected",
    [
        ((4.006,), 5),
        ((6.004, 2), 6.01),
        ((6040, -2), 6100),
        (([4.006, 6.004], 2), [4.01, 6.01]),
        ((1.1, 2), 1.1),
        ((0.07, 2), 0.07),
        ((0.55, 2), 0.55),
        ((-0.29, 2), -0.29),
        ((1234.5678, -2), 1300),
    ],
)
def test_ceil(case, expected):
    assert _.ceil(*case) == expected


@parametrize(
    "case,expected",
    [
        ((0, -1, 1), 0),
        ((1, -1, 1), 1),
        ((-1, -1, 1), -1),
        ((1, 1), 1),
        ((5, -1, 1), 1),
        ((-5, -1, 1), -1),
        ((5, 3, 1), 3),
        ((3, 3, 1), 3),
        ((2, 3, 1), 3),
        ((0, 3, 1), 3),
        ((10, 5), 5),
        ((-10, 5), -10),
    ],
)
def test_clamp(case, expected):
    assert _.clamp(*case) == expected


@parametrize(
    "dividend,divisor,expected",
    [(10, 5, 2.0), (None, 1, 1.0), (None, None, 1.0), (1.5, 3, 0.5), (-10, 2, -5.0)],
)
def test_divide(dividend, divisor, expected):
    assert _.divide(dividend, divisor) == expected


@parametrize(
    "case,expected",
    [
        ((4.006,), 4),
        ((0.046, 2), 0.04),
        ((4060, -2), 4000),
        (([4.006, 0.046], 2), [4.0, 0.04]),
        ((0.29, 2), 0.29),
        ((0.57, 2), 0.57),
        ((1.13, 2), 1.13),
        ((-1.1, 2), -1.1),
        (([0.29, 0.58], 2), [0.29, 0.58]),
        ((1234.5678, -2), 1200),
    ],
)
def test_floor(case, expected):
    assert _.floor(*case) == expected


@parametrize("func", [_.ceil, _.floor])
@parametrize("value,exception", [(float("inf"), OverflowError), (float("nan"), ValueError)])
def test_ceil_floor_non_finite(func, value, exception):
    with pytest.raises(exception):
        func(value, 2)


@parametrize(
    "function,expected",
    [
        (_.ceil, [10100.0, -10000.0]),
        (_.floor, [10000.0, -10100.0]),
        (_.round_, [10000.0, -10000.0]),
    ],
)
def test_rounding_decimal_at_negative_precision(function, expected):
    values = [Decimal("10001"), Decimal("-10001")]
    with localcontext() as context:
        context.prec = 3
        context.traps[Inexact] = True
        for value, rounded in zip(values, expected, strict=True):
            result = function(value, -2)
            assert isinstance(result, float)
            assert result == rounded
        assert function([*values, 20000], -2) == [*expected, 20000.0]


@parametrize(
    "function,value,precision,expected",
    [
        (_.ceil, 600000, -5, 600000),
        (_.ceil, 600001, -5, 700000),
        (_.ceil, -600000, -5, -600000),
        (_.ceil, [600000, 600001], -5, [600000, 700000]),
        (_.floor, 10**11, -11, 10**11),
        (_.floor, 2 * 10**11, -11, 2 * 10**11),
        (_.floor, 699999, -5, 600000),
        (_.floor, -(10**11), -11, -(10**11)),
        (_.round_, 100000, -5, 100000),
        (_.round_, -100000, -5, -100000),
        (_.round_, 100000.0, -5, 100000),
        (_.round_, 250000, -5, 200000),
    ],
)
def test_rounding_at_negative_precision(function, value, precision, expected):
    result = function(value, precision)
    assert result == expected
    items = result if isinstance(value, list) else [result]
    assert all(isinstance(item, float) for item in items)


@parametrize("function", [_.ceil, _.floor, _.round_])
@parametrize(
    "value,exception", [(Decimal("Infinity"), OverflowError), (Decimal("NaN"), ValueError)]
)
def test_rounding_non_finite_decimal_at_negative_precision(function, value, exception):
    with pytest.raises(exception):
        function(value, -2)


@parametrize(
    "function,expected",
    [(_.ceil, (124.0, 123.5)), (_.floor, (123.0, 123.4)), (_.round_, (123.0, 123.5))],
)
def test_rounding_decimal_at_nonnegative_precision_ignores_context(function, expected):
    value = Decimal("123.46")
    with localcontext() as context:
        context.prec = 3
        context.traps[Inexact] = True
        assert (function(value, 0), function(value, 1)) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3],), 3),
        (({"a": 3, "b": 2, "c": 1},), 3),
    ],
)
def test_max_(case, expected):
    assert _.max_(*case) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3],), 3),
        (({"a": 3, "b": 2, "c": 1},), 3),
        ((["anaconda", "bison", "camel"], len), "anaconda"),
        (
            (
                [{"name": "barney", "age": 36}, {"name": "fred", "age": 40}],
                "age",
            ),
            {"name": "fred", "age": 40},
        ),
        (
            ([{"name": "barney", "age": 36}, {"name": "fred", "age": 40}], lambda c: c["age"]),
            {"name": "fred", "age": 40},
        ),
    ],
)
def test_max_by(case, expected):
    assert _.max_by(*case) == expected


@parametrize("function", [_.max_by, _.min_by])
@parametrize("collection_factory", [list, dict, lambda: iter(())])
@parametrize("default", [None, object()])
def test_extrema_by_empty_default_skips_iteratee(function, collection_factory, default):
    def iteratee(value):
        pytest.fail("The iteratee should not be called for an empty collection")

    assert function(collection_factory(), iteratee, default=default) is default


@parametrize("function", [_.max_by, _.min_by])
@parametrize("collection_factory", [list, dict, lambda: iter(())])
def test_extrema_by_empty_without_default(function, collection_factory):
    with pytest.raises(ValueError):
        function(collection_factory(), lambda value: value["score"])


@parametrize("function,expected", [(_.max_by, 2), (_.min_by, 1)])
@parametrize("as_mapping", [False, True])
def test_extrema_by_nonempty_with_default(function, expected, as_mapping):
    values = [{"score": 1}, {"score": 2}]
    collection = dict(enumerate(values)) if as_mapping else iter(values)
    assert function(collection, lambda value: value["score"], default=None) == {"score": expected}


@parametrize(
    "collection,default,expected",
    [([], -1, -1), ([1, 2, 3], -1, 3), ({}, -1, -1), ([], None, None), ({}, None, None)],
)
def test_max_default(collection, default, expected):
    assert _.max_(collection, default=default) == expected


@parametrize(
    "case,expected",
    [
        ([1, 2, 3, 4, 5], 3),
        ([0, 0.5, 1], 0.5),
        (iter([1, 2, 3, 4, 5]), 3),
        ((value for value in [0, 0.5, 1]), 0.5),
    ],
)
def test_mean(case, expected):
    assert _.mean(case) == expected


def test_mean_empty():
    assert math.isnan(_.mean([]))
    assert math.isnan(_.mean({}))


@parametrize(
    "case,expected",
    [
        (([1, 2, 3, 4, 5],), 3),
        (([{"b": 4}, {"b": 5}, {"b": 6}], "b"), 5),
        ((({"b": value} for value in [4, 5, 6]), "b"), 5),
        (([0, 0.5, 1],), 0.5),
        (({"one": {"a": 1}, "two": {"a": 2}, "three": {"a": 3}}, "a"), 2),
    ],
)
def test_mean_by(case, expected):
    assert _.mean_by(*case) == expected


def test_mean_by_empty():
    assert math.isnan(_.mean_by([]))
    assert math.isnan(_.mean_by([], lambda x: x * 2))


def test_mean_empty_iterators():
    assert math.isnan(_.mean(iter([])))
    assert math.isnan(_.mean_by((value for value in []), "b"))


@parametrize(
    "case,expected",
    [
        (([0, 0, 0, 0, 5],), 0),
        (([0, 0, 1, 2, 5],), 1),
        (([0, 0, 1, 2],), 0.5),
        (([0, 0, 1, 2, 3, 4],), 1.5),
    ],
)
def test_median(case, expected):
    assert _.median(*case) == expected


@parametrize("values", [[1e308, 1e308], [-1e308, -1e308], [1e308, 1.6e308]])
def test_median_does_not_overflow_finite_middle_values(values):
    expected = float(sum(Fraction(value) for value in values) / 2)
    assert _.median(iter(values)) == expected


@parametrize("values", [[5e-324, 5e-324], [-1e308, 1e308]])
def test_median_preserves_small_and_opposite_sign_values(values):
    assert _.median(values) == (values[0] + values[1]) / 2


@parametrize("values,expected", [([3, 1, 2], 2), ([4, 1, 3, 2], 2.5)])
def test_median_iterator(values, expected):
    assert _.median(iter(values)) == expected


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ((-1.7e308, 1 << 1024), 4.8846567431157984e306),
        ((-(1 << 1024), 1.7e308), -4.8846567431157984e306),
        ((0.0, 1 << 1024), float(1 << 1023)),
    ],
)
def test_median_only_converts_a_large_mixed_mean_at_the_end(values, expected):
    assert _.median(values) == expected


def test_median_preserves_an_overflow_from_custom_arithmetic():
    class FailingFloat(float):
        def __add__(self, other):
            raise OverflowError("custom arithmetic")

    with pytest.raises(OverflowError, match="custom arithmetic"):
        _.median([FailingFloat(-1.0), 1])


def test_median_iterator_with_iteratee():
    values = ({"value": value} for value in [3, 1, 2])
    assert _.median(values, "value") == 2


def test_median_empty_iterator():
    assert math.isnan(_.median(iter([])))


def test_median_empty():
    assert math.isnan(_.median([]))
    assert math.isnan(_.median({}))


@parametrize(
    "case,expected",
    [
        (([1, 2, 3],), 1),
        (({"a": 3, "b": 2, "c": 1},), 1),
    ],
)
def test_min_(case, expected):
    assert _.min_(*case) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3],), 1),
        (({"a": 3, "b": 2, "c": 1},), 1),
        ((["anaconda", "bison", "cat"], len), "cat"),
        (
            (
                [{"name": "barney", "age": 36}, {"name": "fred", "age": 40}],
                "age",
            ),
            {"name": "barney", "age": 36},
        ),
        (
            ([{"name": "barney", "age": 36}, {"name": "fred", "age": 40}], lambda c: c["age"]),
            {"name": "barney", "age": 36},
        ),
    ],
)
def test_min_by(case, expected):
    assert _.min_by(*case) == expected


@parametrize(
    "collection,default,expected",
    [([], -1, -1), ([1, 2, 3], -1, 1), ({}, -1, -1), ([], None, None), ({}, None, None)],
)
def test_min_default(collection, default, expected):
    assert _.min_(collection, default=default) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3, 4, 5], 3), [2, 3, 4]),
        (([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 3), [2, 3, 4, 5, 6, 7, 8, 9]),
        (([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 4), [2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5]),
    ],
)
def test_moving_mean(case, expected):
    assert _.moving_mean(*case) == expected


@parametrize("array", [[], [1, 2, 3]])
@parametrize("size", [0, -1, "0"])
def test_moving_mean_rejects_nonpositive_windows(array, size):
    with pytest.raises(ValueError, match="size must be positive"):
        _.moving_mean(array, size)


def test_moving_mean_window_boundaries():
    assert _.moving_mean([], 1) == []
    assert _.moving_mean([1, 2, 3], 1) == [1, 2, 3]
    assert _.moving_mean([1, 2, 3], 3) == [2]
    assert _.moving_mean([1, 2, 3], 4) == []


@parametrize(
    "multiplier,multiplicand,expected",
    [
        (10, 5, 50),
        (None, 1, 1),
        (None, None, 1),
        (1.5, 3, 4.5),
        (-10, 2, -20),
        (0, 1, 0),
        (1, 0, 0),
    ],
)
def test_multiply(multiplier, multiplicand, expected):
    assert _.multiply(multiplier, multiplicand) == expected


@parametrize(
    "case,expected",
    [
        ((2, 3), 8),
        ((3, 4), 81),
        (([1, 2, 3, 4, 5], 2), [1, 4, 9, 16, 25]),
        (("junk", 2), None),
    ],
)
def test_power(case, expected):
    assert _.power(*case) == expected


@parametrize(
    "case,expected",
    [
        ((2.51,), 3),
        ((2.499,), 2),
        ((2.499, 2), 2.50),
        (([2.5, 2.499, 2.555], 2), [2.50, 2.50, 2.56]),
        (("junk",), None),
    ],
)
def test_round_(case, expected):
    assert _.round_(*case) == expected


@parametrize(
    "func,value,precision,expected",
    [
        (_.round_, 1.2345, 2.5, 1.23),
        (_.floor, 1.2345, 2.5, 1.23),
        (_.ceil, 1.2345, 2.5, 1.24),
        (_.round_, 1234.5, -1.5, 1230),
        (_.floor, 1234.5, -1.5, 1230),
        (_.ceil, 1234.5, -1.5, 1240),
        (_.round_, 1.5, -0.5, 2),
        (_.round_, [1.234, 5.678], 1.9, [1.2, 5.7]),
    ],
)
def test_rounding_truncates_a_fractional_precision(func, value, precision, expected):
    # lodash converts the precision with toInteger: _.round(1.2345, 2.5) is 1.23
    assert func(value, precision) == expected


@parametrize("value", [1e308, -1e308, 1e200, -1e200])
def test_round_large_finite_float_does_not_overflow(value):
    assert _.round_(value, 200) == round(value, 200)


@parametrize(
    "value,precision",
    [
        (1e21, 2),
        (-1e21, 2),
        (5e20, 2),
        (2.5e20, 2),
        (9.971535733651209e17, 1),
        (-8.777210034412442e17, 2),
        (3373846273995793.5, 2),
        (-1751167339904487.25, 6),
    ],
)
def test_round_keeps_a_float_that_the_scaled_value_cannot_hold(value, precision):
    assert _.round_(value, precision) == value


def test_round_large_finite_floats_in_a_collection():
    values = [1e308, 2.675, -1e308]
    assert _.round_(values, 2) == [1e308, 2.68, -1e308]


@parametrize(
    "case,expected",
    [
        (([2, 5, 10], 1), [0.2, 0.5, 1]),
        (([1, 2, 5], 1), [0.2, 0.4, 1]),
        (([1, 2, 5], 5), [1, 2, 5]),
        (([1, 2, 5],), [0.2, 0.4, 1]),
    ],
)
def test_scale(case, expected):
    assert _.scale(*case) == expected


@parametrize(
    "values,maximum,expected",
    [
        ([-1, -2], 1, [1.0, 2.0]),
        ([-1, -2], -1, [-1.0, -2.0]),
        ([-2, 0, 4], 2, [-1.0, 0.0, 2.0]),
        ([-2, 0, 4], -2, [1.0, 0.0, -2.0]),
        ([-1, -2], 0, [0.0, 0.0]),
    ],
)
def test_scale_signed_proportional_contract(values, maximum, expected):
    assert _.scale(iter(values), maximum) == expected
    assert _.chain(values).scale(maximum).value() == expected


@parametrize(
    "values,maximum,expected",
    [
        ([10**400, 2 * 10**400], 1, [0.5, 1.0]),
        ([1e308, 5e307], 1e-308, [1e-308, 5e-309]),
        ([1e-308, 5e-309], 1e308, [1e308, 5e307]),
        ([5e-324, 5e-324], 1, [1.0, 1.0]),
    ],
)
def test_scale_preserves_finite_results_for_extreme_values(values, maximum, expected):
    assert _.scale(iter(values), maximum) == expected


@parametrize(
    "values,maximum,expected",
    [
        ([1e-200, 1e200], 1e200, [1e-200, 1e200]),
        ([-1e300, 1e-100], 1e-200, [-1e200, 1e-200]),
        ([1.5e-323, 2.0], 2.0, [1.5e-323, 2.0]),
        ([-1e308, 0.5], 2.0, [-math.inf, 2.0]),
    ],
)
def test_scale_recovers_from_extreme_intermediate_ratios(values, maximum, expected):
    assert _.scale(iter(values), maximum) == expected


@parametrize(
    "values,maximum,expected",
    [
        ([-(10**400), 1.0], 1e-100, [-1e300, 1e-100]),
        ([0.5, 10**400], 10**300, [5e-101, 1e300]),
    ],
)
def test_scale_recovers_from_integer_float_conversion_overflow(values, maximum, expected):
    assert _.scale(values, maximum) == pytest.approx(expected, abs=0)


@parametrize("values", [[-(10**400), math.inf], [-(10**400), 1.0]])
def test_scale_preserves_unrecoverable_integer_overflow(values):
    with pytest.raises(OverflowError):
        _.scale(values)


@parametrize("iterable", [iter, lambda values: (value for value in values)])
@parametrize(
    "values,maximum,expected",
    [
        ([2, 5, 10], 1, [0.2, 0.5, 1]),
        ([2, 5, 10], 10, [2, 5, 10]),
        ([-2, 0, 4], 2, [-1, 0, 2]),
        ([5], 1, [1]),
        ([Decimal("1"), Decimal("2")], Decimal("1"), [Decimal("0.5"), Decimal("1")]),
    ],
)
def test_scale_iterable(iterable, values, maximum, expected):
    assert _.scale(iterable(values), maximum) == expected


@parametrize("values,error", [([], ValueError), ([0, 0], ZeroDivisionError)])
def test_scale_iterable_errors(values, error):
    with pytest.raises(error):
        _.scale(iter(values))


@parametrize(
    "case,expected",
    [
        (([0, 0], [5, 5]), 1),
        (([0, 0], [1, 10]), 10),
        (([0, 0], [0, 10]), float("inf")),
        (([0, 0], [10, 0]), 0),
    ],
)
def test_slope(case, expected):
    assert _.slope(*case) == expected


@parametrize(
    "point1,point2",
    [
        ((1e308, 1e308), (-1e308, -1e308)),
        ((1e308, -1e308), (-1e308, 1e308)),
        ((1e308, 1.0), (-1e308, -1.0)),
        ((1.0, 1e308), (-1.0, -1e308)),
        ((1e308, 5e-16), (-1e308, -5e-16)),
        ((1e308, 1e308), (-1e308, 0)),
    ],
)
def test_slope_avoids_intermediate_float_overflow(point1, point2):
    expected = float(
        (Fraction(point2[1]) - Fraction(point1[1])) / (Fraction(point2[0]) - Fraction(point1[0]))
    )
    assert _.slope(point1, point2) == expected
    assert _.slope(point2, point1) == expected
    assert _.chain(point1).slope(point2).value() == expected


@parametrize(
    "point1,point2,expected",
    [
        ((10**400, 10**400), (0.0, 0.0), 1.0),
        ((-(10**400), -(10**400)), (0.0, 0.0), 1.0),
        ((10**400, -(10**400)), (0.0, 0.0), -1.0),
        ((10**400, 10**400), (0.0, 0), 1.0),
        ((10**400, 10**400), (0, 0.0), 1.0),
        ((10**400, 10**400), (1.0, 1.0), 1.0),
        ((10**400, 1), (0.0, 0), 0.0),
        ((1, 10**400), (0, 0.0), float("inf")),
    ],
)
def test_slope_handles_mixed_integer_conversion_overflow(point1, point2, expected):
    assert _.slope(point1, point2) == expected
    assert _.slope(point2, point1) == expected
    assert _.chain(point1).slope(point2).value() == expected


def test_slope_preserves_custom_subtraction_overflow():
    with pytest.raises(OverflowError, match="custom subtraction"):
        _.slope((0, OverflowingInt(1)), (1, OverflowingInt(2)))


@parametrize("sign", [-1, 1])
def test_slope_preserves_true_float_overflow(sign):
    assert _.slope((0.0, -1e308), (sign * 1e-308, 1e308)) == sign * float("inf")


def test_slope_preserves_decimal_arithmetic():
    result = _.slope(
        (Decimal("1e400"), Decimal("1e400")),
        (Decimal("-1e400"), Decimal("-1e400")),
    )
    assert result == Decimal(1)
    assert isinstance(result, Decimal)


def test_slope_preserves_nonfinite_inputs():
    assert _.slope((0.0, 0.0), (float("inf"), 1.0)) == 0.0
    assert math.isnan(_.slope((0.0, 0.0), (float("inf"), float("inf"))))
    assert math.isnan(_.slope((0.0, 0.0), (float("nan"), 1.0)))


def test_slope_preserves_fraction_arithmetic():
    result = _.slope((Fraction(1, 3), Fraction(1, 7)), (Fraction(2, 3), Fraction(2, 7)))
    assert result == Fraction(3, 7)
    assert isinstance(result, Fraction)


def test_slope_preserves_large_integer_arithmetic():
    assert _.slope((10**400, 10**400), (-(10**400), -(10**400))) == 1.0


def test_slope_preserves_vertical_lines():
    assert _.slope((1e308, -1e308), (1e308, 1e308)) == float("inf")
    # A downward vertical line has the opposite signed infinity.
    assert _.slope((1e308, 1e308), (1e308, -1e308)) == float("-inf")
    assert _.slope((0, 10), (0, 0)) == float("-inf")
    assert _.slope((0, Decimal(2)), (0, Decimal(1))) == float("-inf")


def test_slope_of_identical_points_is_nan():
    # Identical points have no rise and no run, so the slope is undefined
    # rather than infinite.
    assert math.isnan(_.slope((1, 1), (1, 1)))
    assert math.isnan(_.slope((0.0, float("inf")), (0.0, float("inf"))))
    assert math.isnan(_.slope((0, float("nan")), (0, 1)))
    assert math.isnan(_.slope((0, Decimal("NaN")), (0, Decimal(1))))


@parametrize("point1,point2,error", [((1,), (2, 3), IndexError), (("x", 1), (2, 3), TypeError)])
def test_slope_preserves_invalid_input_errors(point1, point2, error):
    with pytest.raises(error):
        _.slope(point1, point2)


@parametrize(
    "case,expected",
    [
        ([1, 2, 3], (2.0 / 3.0) ** 0.5),
        ((value for value in [1, 2, 3]), (2.0 / 3.0) ** 0.5),
    ],
)
def test_std_deviation(case, expected):
    assert _.std_deviation(case) == expected


@parametrize(
    "case,expected",
    [
        ([Decimal("1e200"), Decimal("2e200")], 5e199),
        ([Decimal("1e-200"), Decimal("2e-200")], 5e-201),
        ([Decimal("1e20"), Decimal("1e20") + Decimal("1")], 0.5),
    ],
)
def test_std_deviation_decimal_scaling(case, expected):
    assert _.std_deviation(case) == pytest.approx(expected)


def test_std_deviation_decimal_high_precision():
    with localcontext() as ctx:
        ctx.prec = 50
        assert _.std_deviation([Decimal("1e40"), Decimal("1e40") + Decimal("1")]) == pytest.approx(
            0.5
        )


@parametrize(
    "minuend,subtrahend,expected",
    [
        (10, 4, 6),
        (-6, -4, -2),
        (4, -10, 14),
        (-10, 4, -14),
        ("10", "5", 5),
        (2, 0.5, 1.5),
        (None, None, 0),
    ],
)
def test_subtract(minuend, subtrahend, expected):
    assert _.subtract(minuend, subtrahend) == expected


@parametrize(
    "minuend,subtrahend",
    [
        ("abs", 4),
        (4, "abc"),
        ("abs", "abc"),
        ([1, 2, 3, 4], 4),
    ],
)
def test_subtract_exception(minuend, subtrahend):
    with pytest.raises(TypeError):
        _.subtract(minuend, subtrahend)


@parametrize(
    "case,expected",
    [
        ([1, 2, 3, 4, 5], 15),
        ([0, 14, 0.2], 14.2),
    ],
)
def test_sum_(case, expected):
    assert _.sum_(case) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3, 4, 5], lambda a: a * 2), 30),
        (([{"b": 4}, {"b": 5}, {"b": 6}], "b"), 15),
        (({"one": {"a": 1}, "two": {"a": 2}, "three": {"a": 3}}, "a"), 6),
    ],
)
def test_sum_by(case, expected):
    assert _.sum_by(*case) == expected


@parametrize(
    "case,expected",
    [
        ([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [[1, 4, 7], [2, 5, 8], [3, 6, 9]]),
    ],
)
def test_transpose(case, expected):
    assert _.transpose(case) == expected


@parametrize(
    "case,expected",
    [
        ([1, 2, 3], 2.0 / 3.0),
        (iter([1, 2, 3]), 2.0 / 3.0),
        ((value for value in [1, 2, 3]), 2.0 / 3.0),
    ],
)
def test_variance(case, expected):
    assert _.variance(case) == expected


def test_variance_empty_iterators():
    assert math.isnan(_.variance(iter([])))
    assert math.isnan(_.variance(value for value in []))


class AmbiguousTruthValues:
    def __init__(self, values):
        self.values = values

    def __iter__(self):
        return iter(self.values)

    def __len__(self):
        return len(self.values)

    def __bool__(self):
        raise ValueError("the collection has no truth value")


class FalseTruthValues(AmbiguousTruthValues):
    def __bool__(self):
        return False


@parametrize("collection_type", [AmbiguousTruthValues, FalseTruthValues])
@parametrize("function", [_.variance, _.std_deviation])
@parametrize("values", [[1, 2, 3], [1.0, 2.0, 3.0], [10**18, 10**18 + 1], [0, 1], [7], []])
def test_variance_collection_truth_value(collection_type, function, values):
    expected = function(values)
    actual = function(collection_type(values))
    if values:
        assert actual == expected
    else:
        assert math.isnan(actual)


class SizedIterator:
    def __init__(self, values):
        self.values = list(values)
        self.iterator = iter(self.values)

    def __iter__(self):
        return self

    def __next__(self):
        return next(self.iterator)

    def __len__(self):
        return len(self.values)


@parametrize("function", [_.variance, _.std_deviation])
@parametrize("values", [[1, 2, 3], [7], [-4, 2, 8, 10]])
def test_variance_sized_iterators(function, values):
    assert function(SizedIterator(values)) == function(values)


@parametrize("function", [_.variance, _.std_deviation])
def test_variance_empty_sized_iterators(function):
    assert math.isnan(function(SizedIterator([])))


@parametrize("function", [_.variance, _.std_deviation])
@parametrize("mapping_type", [dict, UserDict, MappingProxyType])
def test_variance_keeps_mapping_values(function, mapping_type):
    values = {"a": 1, "b": 2, "c": 3}
    assert function(mapping_type(values)) == function([1, 2, 3])


@parametrize(
    "case",
    [
        [10**18, 10**18 + 1],
        iter([10**18, 10**18 + 1]),
        {"first": 10**18, "second": 10**18 + 1},
    ],
)
def test_variance_preserves_precision_for_large_integer_values(case):
    assert _.variance(case) == 0.25


def test_variance_with_overflowing_squared_deviation():
    # The last squared deviation is 2.25e308, but the average fits in a float.
    assert _.variance(iter([0.0, 0.0, 0.0, 2e154])) == pytest.approx(7.5e307)


@parametrize("offset", [1e16, -1e16])
@parametrize(
    "function,expected", [(_.variance, 1.0), (_.std_deviation, 1.0), (_.zscore, [-1.0, 1.0])]
)
def test_centered_statistics_with_adjacent_floats(offset, function, expected):
    values = [offset, math.nextafter(offset, math.inf)]
    assert function(iter(values)) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3],), [-1.225, 0.0, 1.225]),
        (([{"a": 1}, {"a": 2}, {"a": 3}], "a"), [-1.225, 0.0, 1.225]),
        (([Decimal("1"), Decimal("2"), Decimal("3")],), [-1.225, 0.0, 1.225]),
        (([{"a": Decimal("0.1")}, {"a": Decimal("0.3")}], "a"), [-1.0, 1.0]),
    ],
)
def test_zscore(case, expected):
    assert _.map_(_.zscore(*case), lambda v: round(v, 3)) == expected


@parametrize("offset", [10**16, -(10**16), 10**400])
@parametrize("factory", [list, tuple, iter])
def test_zscore_preserves_integer_translation_invariance(offset, factory):
    values = [0, 1, 2]
    assert _.zscore(factory([offset + value for value in values])) == pytest.approx(
        _.zscore(values)
    )


def test_zscore_centers_integer_iteratee_results():
    values = {"a": {"value": 10**16}, "b": {"value": 10**16 + 1}, "c": {"value": 10**16 + 2}}
    assert _.zscore(values, "value") == pytest.approx(_.zscore([0, 1, 2]))


@parametrize("factory", [dict, UserDict, MappingProxyType])
@parametrize("function,expected", [(_.max_by, {"score": 3}), (_.min_by, {"score": 1})])
def test_extrema_by_generic_mapping_values(factory, function, expected):
    source = {"a": {"score": 3}, "b": {"score": 1}, "c": {"score": 2}}
    collection = factory(source)
    assert function(collection, "score") == expected
    assert dict(collection) == source
    assert function(factory({}), "score", default="empty") == "empty"


def test_median_preserves_decimal_values_and_empty_fallback():
    result = _.median([Decimal("1"), Decimal("2")])
    assert isinstance(result, Decimal)
    assert result == Decimal("1.5")
    assert _.median({1: Decimal("1"), 2: Decimal("2")}) == Decimal("1.5")
    assert math.isnan(_.median([]))


@parametrize(
    "function,value,expected",
    [
        (_.ceil, 1.2345, 1.24),
        (_.floor, 1.2399, 1.23),
        (_.ceil, -1.2399, -1.23),
        (_.floor, -1.2345, -1.24),
        (_.ceil, 1.2e30, 1.2e30),
        (_.floor, -1.2e30, -1.2e30),
    ],
)
def test_float_rounding_is_independent_of_decimal_context(function, value, expected):
    with localcontext() as context:
        context.prec = 3
        context.Emax = 9
        context.Emin = -9
        context.traps[Inexact] = True
        assert function(value, 2) == expected
        assert function([value], 2) == [expected]


@parametrize("factory", [list, tuple, iter, SizedIterator, lambda data: dict(enumerate(data))])
@parametrize(
    "values,expected",
    [
        ([-1e200, 1e200], 1e200),
        ([0.0, 2e200], 1e200),
        ([-1e308, 1e308], 1e308),
        ([-(10**200), 10**200], 1e200),
        ([10**500, 10**500 + 10**200], 5e199),
        ([-1.7976931348623157e308, 1.7976931348623157e308], 1.7976931348623157e308),
    ],
)
def test_std_deviation_intermediate_overflow(factory, values, expected):
    assert _.std_deviation(factory(values)) == pytest.approx(expected)
    assert _.chain(factory(values)).std_deviation().value() == pytest.approx(expected)


class OverflowingInt(int):
    def __sub__(self, other):
        raise OverflowError("custom subtraction")


def test_std_deviation_preserves_custom_arithmetic_errors():
    with pytest.raises(OverflowError, match="custom subtraction"):
        _.std_deviation([OverflowingInt(1), OverflowingInt(2)])


@parametrize("value", [float("inf"), float("-inf"), float("nan")])
def test_std_deviation_preserves_nonfinite_behavior(value):
    assert math.isnan(_.std_deviation([value, 1]))


@parametrize("factory", [list, iter, SizedIterator, lambda data: dict(enumerate(data))])
def test_std_deviation_preserves_empty_behavior(factory):
    assert math.isnan(_.std_deviation(factory([])))


@parametrize("factory", [list, tuple, iter, SizedIterator, lambda data: dict(enumerate(data))])
@parametrize("function", [_.mean, _.mean_by])
@parametrize(
    "values,expected",
    [
        ([1e308, 1e308], 1e308),
        ([-1e308, -1e308], -1e308),
        ([1e308, 1e308, -1e308, -1e308], 0.0),
        ([1.7e308, 1.7e308, -1.7e308], 1.7e308 / 3),
        ([1.7976931348623157e308] * 2, 1.7976931348623157e308),
    ],
)
def test_default_mean_finite_overflow(factory, function, values, expected):
    assert function(factory(values)) == pytest.approx(expected)
    assert getattr(_.chain(factory(values)), function.__name__)().value() == pytest.approx(expected)


@parametrize("function", [_.mean, _.mean_by])
@parametrize("value", [float("inf"), float("-inf"), float("nan")])
def test_default_mean_preserves_nonfinite_values(function, value):
    result = function([value, 1])
    assert math.isnan(result) if math.isnan(value) else result == value


@parametrize("factory", [list, iter, SizedIterator, lambda data: dict(enumerate(data))])
@parametrize("function", [_.mean, _.mean_by])
def test_mean_recovers_conversion_overflow(factory, function):
    values = [10**400, 1.0, -(10**400)]
    assert function(factory(values)) == pytest.approx(1 / 3)
    assert getattr(_.chain(factory(values)), function.__name__)().value() == pytest.approx(1 / 3)


def test_mean_preserves_custom_sum_overflow():
    class CustomInt(int):
        def __radd__(self, other):
            raise OverflowError("custom sum")

    with pytest.raises(OverflowError, match="custom sum"):
        _.mean([CustomInt(1), 2])


def test_mean_preserves_iteratee_conversion_overflow():
    with pytest.raises(OverflowError):
        _.mean_by([10**400, 1.0, -(10**400)], lambda value: value)


def test_mean_preserves_nonfinite_conversion_overflow():
    with pytest.raises(OverflowError):
        _.mean([10**400, float("inf")])


def test_mean_by_calls_custom_iteratee_once_per_value():
    calls = []
    values = SizedIterator([1, 2])

    def callback(value, index, collection):
        assert collection is values
        calls.append(value)
        return float("inf")

    assert _.mean_by(values, callback) == float("inf")
    assert calls == [1, 2]


@parametrize("factory", [list, tuple, iter, SizedIterator, lambda data: dict(enumerate(data))])
@parametrize(
    "values,expected",
    [([9e307, 9e307], -9e307), ([-9e307, -9e307], 9e307), ([1e308, 1e308, -1e308], -1e308 / 3)],
)
def test_mean_by_recovers_iteratee_sum_overflow(factory, values, expected):
    collection = factory(values)
    calls = []

    def callback(value, key):
        assert key == len(calls)
        calls.append(value)
        return -value

    assert _.mean_by(collection, callback) == pytest.approx(expected)
    assert calls == values


@parametrize("chained", [False, True])
def test_mean_by_recovers_property_iteratee_sum_overflow(chained):
    values = {"first": {"score": 9e307}, "second": {"score": 9e307}}
    result = _.chain(values).mean_by("score").value() if chained else _.mean_by(values, "score")
    assert result == 9e307


@parametrize("number_type", [Decimal, Fraction])
def test_mean_by_preserves_iteratee_numeric_type(number_type):
    result = _.mean_by([1, 2], number_type)
    assert isinstance(result, number_type)
    assert result == number_type(3) / 2


def test_mean_by_stops_iteratee_after_sum_error():
    class InvalidNumber:
        def __radd__(self, other):
            raise TypeError("cannot add")

    calls = []

    def callback(value):
        calls.append(value)
        return InvalidNumber()

    with pytest.raises(TypeError, match="cannot add"):
        _.mean_by([1, 2], callback)
    assert calls == [1]


@parametrize("factory", [list, tuple, iter, SizedIterator, lambda data: dict(enumerate(data))])
@parametrize(
    "values,expected",
    [
        ([1e-200, -1e-200], 1e-200),
        ([1e-160, -1e-160], 1e-160),
        ([1e-170, 2e-170, 3e-170], math.sqrt(2 / 3) * 1e-170),
        ([0.0, 1e-300], 5e-301),
        ([0.0, 1e-323], 5e-324),
    ],
)
def test_std_deviation_intermediate_underflow(factory, values, expected):
    assert _.std_deviation(factory(values)) == pytest.approx(expected, rel=1e-14, abs=0)
    assert _.chain(factory(values)).std_deviation().value() == pytest.approx(
        expected, rel=1e-14, abs=0
    )


@parametrize("values", [[0.0, 0.0], [1e-200, 1e-200], [1, 1], [0.0, 5e-324]])
def test_std_deviation_zero_result(values):
    assert _.std_deviation(values) == 0.0


def test_zscore_tiny_nonconstant_sample():
    assert _.zscore([-1e-200, 1e-200]) == pytest.approx([-1, 1])


def test_std_deviation_preserves_custom_tiny_arithmetic():
    class CustomFloat(float):
        pass

    values = [CustomFloat(1e-200), CustomFloat(-1e-200)]
    assert _.std_deviation(values) == 0.0


@parametrize("precision", [-1000, -400, -324, 309, 400, 1000])
@parametrize("value", [1.25, -1.25, 0.0, 1e308, -1e308, 5e-324])
def test_round_extreme_float_precision(value, precision):
    expected = round(value, precision)
    assert _.round_(value, precision) == expected
    assert _.chain(value).round_(precision).value() == expected
    assert _.round_([value, -value], precision) == [expected, round(-value, precision)]


@parametrize("factory", [list, iter])
@parametrize("sign", [1, -1])
def test_zscore_intermediate_subtraction_overflow(factory, sign):
    values = [-1.7e308 * sign, 1.7e308 * sign, 1.7e308 * sign]
    expected = [-math.sqrt(2) * sign, sign / math.sqrt(2), sign / math.sqrt(2)]
    assert _.zscore(factory(values)) == pytest.approx(expected)


@parametrize("sign", [1, -1])
def test_zscore_mixed_integer_subtraction_overflow(sign):
    values = [int(-1.7e308) * sign, 1.7e308 * sign, 1.7e308 * sign]
    expected = [-math.sqrt(2) * sign, sign / math.sqrt(2), sign / math.sqrt(2)]
    assert _.zscore(values) == pytest.approx(expected)


@parametrize("chained", [False, True])
def test_zscore_subtraction_overflow_with_property_iteratee(chained):
    values = {"a": {"value": -1.7e308}, "b": {"value": 1.7e308}, "c": {"value": 1.7e308}}
    result = _.chain(values).zscore("value").value() if chained else _.zscore(values, "value")
    assert result == pytest.approx([-math.sqrt(2), 1 / math.sqrt(2), 1 / math.sqrt(2)])


def test_zscore_preserves_ordinary_subtraction():
    values = [float(10**16 + offset) for offset in (0, 4, 8)]
    assert _.zscore(values) == [-1.224744871391589, 0.0, 1.224744871391589]


@parametrize("value", [float("inf"), float("-inf"), float("nan")])
def test_zscore_preserves_nonfinite_behavior(value):
    assert all(math.isnan(result) for result in _.zscore([value, 1.0]))


def test_zscore_preserves_constant_sample_error():
    with pytest.raises(ZeroDivisionError):
        _.zscore([1.0, 1.0])


class OverflowingFloat(float):
    def __sub__(self, other):
        raise OverflowError("custom subtraction")


@parametrize("number_type", [OverflowingFloat, OverflowingInt])
def test_zscore_preserves_custom_subtraction_errors(number_type):
    with pytest.raises(OverflowError, match="custom subtraction"):
        _.zscore([number_type(1), number_type(2)])
