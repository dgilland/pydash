"""
Numerical/mathematical related functions.

.. versionadded:: 2.1.0
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sized
import decimal
from fractions import Fraction
import math
import operator
import statistics
import sys
import typing as t

import pydash as pyd

from .helpers import UNSET, Unset, iterator, iteriteratee
from .types import IterateeObjT, NumberNoDecimalT, NumberT, SupportsMean, SupportsMul, SupportsRound


if t.TYPE_CHECKING:
    from decimal import Decimal  # pragma: no cover

    from _typeshed import SupportsAdd, SupportsRichComparisonT, SupportsSub  # pragma: no cover


__all__ = (
    "add",
    "ceil",
    "clamp",
    "divide",
    "floor",
    "max_",
    "max_by",
    "mean",
    "mean_by",
    "median",
    "min_",
    "min_by",
    "moving_mean",
    "multiply",
    "power",
    "round_",
    "scale",
    "slope",
    "std_deviation",
    "sum_",
    "sum_by",
    "subtract",
    "transpose",
    "variance",
    "zscore",
)

T = t.TypeVar("T")
T2 = t.TypeVar("T2")
T3 = t.TypeVar("T3")
MedianT = t.TypeVar("MedianT", bound=NumberT)


INFINITY = float("inf")


@t.overload
def add(a: "SupportsAdd[T, T2]", b: T) -> T2: ...


@t.overload
def add(a: T, b: "SupportsAdd[T, T2]") -> T2: ...


def add(a, b):
    """
    Adds two numbers.

    Args:
        a: First number to add.
        b: Second number to add.

    Returns:
        number

    Example:

        >>> add(10, 5)
        15

    .. versionadded:: 2.1.0

    .. versionchanged:: 3.3.0
        Support adding two numbers when passed as positional arguments.

    .. versionchanged:: 4.0.0
        Only support two argument addition.
    """
    return call_math_operator(a, b, operator.add, 0)


@t.overload
def sum_(collection: t.Mapping[t.Any, "SupportsAdd[int, T]"]) -> T: ...


@t.overload
def sum_(collection: t.Iterable["SupportsAdd[int, T]"]) -> T: ...


def sum_(collection):
    """
    Sum each element in `collection`.

    Args:
        collection: Collection to process or first number to add.

    Returns:
        Result of summation.

    Example:

        >>> sum_([1, 2, 3, 4])
        10

    .. versionadded:: 2.1.0

    .. versionchanged:: 3.3.0
        Support adding two numbers when passed as positional arguments.

    .. versionchanged:: 4.0.0
        Move iteratee support to :func:`sum_by`. Move two argument addition to
        :func:`add`.
    """
    return sum_by(collection)


@t.overload
def sum_by(
    collection: t.Mapping[T, T2],
    iteratee: t.Callable[[T2, T, t.Dict[T, T2]], "SupportsAdd[int, T3]"],
) -> T3: ...


@t.overload
def sum_by(
    collection: t.Mapping[T, T2], iteratee: t.Callable[[T2, T], "SupportsAdd[int, T3]"]
) -> T3: ...


@t.overload
def sum_by(
    collection: t.Mapping[t.Any, T2], iteratee: t.Callable[[T2], "SupportsAdd[int, T3]"]
) -> T3: ...


@t.overload
def sum_by(
    collection: t.Iterable[T], iteratee: t.Callable[[T, int, t.List[T]], "SupportsAdd[int, T2]"]
) -> T2: ...


@t.overload
def sum_by(
    collection: t.Iterable[T], iteratee: t.Callable[[T, int], "SupportsAdd[int, T2]"]
) -> T2: ...


@t.overload
def sum_by(collection: t.Iterable[T], iteratee: t.Callable[[T], "SupportsAdd[int, T2]"]) -> T2: ...


@t.overload
def sum_by(collection: t.Mapping[t.Any, "SupportsAdd[int, T]"], iteratee: None = None) -> T: ...


@t.overload
def sum_by(collection: t.Iterable["SupportsAdd[int, T]"], iteratee: None = None) -> T: ...


def sum_by(collection, iteratee=None):
    """
    Sum each element in `collection`. If iteratee is passed, each element of `collection` is passed
    through an iteratee before the summation is computed.

    Args:
        collection: Collection to process or first number to add.
        iteratee: Iteratee applied per iteration or second number to add.

    Returns:
        Result of summation.

    Example:

        >>> sum_by([1, 2, 3, 4], lambda x: x**2)
        30

    .. versionadded:: 4.0.0
    """
    return sum(result[0] for result in iteriteratee(collection, iteratee))


@t.overload
def mean(collection: t.Mapping[t.Any, SupportsMean[T3]]) -> t.Union[T3, float]: ...


@t.overload
def mean(collection: t.Iterable[SupportsMean[T3]]) -> t.Union[T3, float]: ...


def mean(collection):
    """
    Calculate arithmetic mean of each element in `collection`.

    Args:
        collection: Collection to process.

    Returns:
        Result of mean.

    Example:

        >>> mean([1, 2, 3, 4])
        2.5

    .. versionadded:: 2.1.0

    .. versionchanged:: 4.0.0

        - Removed ``average`` and ``avg`` aliases.
        - Moved iteratee functionality to :func:`mean_by`.
    """
    return mean_by(collection)


@t.overload
def mean_by(
    collection: t.Mapping[T, T2],
    iteratee: t.Callable[[T2, T, t.Dict[T, T2]], SupportsMean[T3]],
) -> t.Union[T3, float]: ...


@t.overload
def mean_by(
    collection: t.Mapping[T, T2], iteratee: t.Callable[[T2, T], SupportsMean[T3]]
) -> t.Union[T3, float]: ...


@t.overload
def mean_by(
    collection: t.Mapping[t.Any, T2], iteratee: t.Callable[[T2], SupportsMean[T3]]
) -> t.Union[T3, float]: ...


@t.overload
def mean_by(
    collection: t.Iterable[T], iteratee: t.Callable[[T, int, t.List[T]], SupportsMean[T3]]
) -> t.Union[T3, float]: ...


@t.overload
def mean_by(
    collection: t.Iterable[T], iteratee: t.Callable[[T, int], SupportsMean[T3]]
) -> t.Union[T3, float]: ...


@t.overload
def mean_by(
    collection: t.Iterable[T], iteratee: t.Callable[[T], SupportsMean[T3]]
) -> t.Union[T3, float]: ...


@t.overload
def mean_by(
    collection: t.Mapping[t.Any, SupportsMean[T3]], iteratee: None = None
) -> t.Union[T3, float]: ...


@t.overload
def mean_by(
    collection: t.Iterable[SupportsMean[T3]], iteratee: None = None
) -> t.Union[T3, float]: ...


def mean_by(collection, iteratee=None):
    """
    Calculate arithmetic mean of each element in `collection`. If iteratee is passed, each element
    of `collection` is passed through an iteratee before the mean is computed.

    Args:
        collection: Collection to process.
        iteratee: Iteratee applied per iteration.

    Returns:
        Result of mean.

    Example:

        >>> mean_by([1, 2, 3, 4], lambda x: x**2)
        7.5
        >>> math.isnan(mean_by([]))
        True

    .. versionadded:: 4.0.0
    """
    if not isinstance(collection, Sized) or (iteratee is None and isinstance(collection, Iterator)):
        collection = list(collection)
    length = len(collection)
    if not length:
        return float("nan")
    try:
        if iteratee is None:
            result = sum_by(collection) / length
        else:
            values = []

            def collect_results():
                for value, _, _, _ in iteriteratee(collection, iteratee):
                    values.append(value)
                    yield value

            result = sum(collect_results()) / length
    except OverflowError:
        if iteratee is None:
            values = [value for _, value in iterator(collection)]
            if all(
                type(value) is int or (type(value) is float and math.isfinite(value))
                for value in values
            ):
                return statistics.mean(values)
        raise
    if isinstance(result, float) and not math.isfinite(result):
        if iteratee is None:
            values = [value for _, value in iterator(collection)]
        if all(
            type(value) is int or (type(value) is float and math.isfinite(value))
            for value in values
        ):
            return statistics.mean(values)
    return result


def ceil(x: NumberT, precision: int = 0) -> float:
    """
    Round number up to precision.

    Args:
        x: Number to round up.
        precision: Rounding precision. Defaults to ``0``.

    Returns:
        Number rounded up.

    Example:

        >>> ceil(3.275) == 4.0
        True
        >>> ceil(3.215, 1) == 3.3
        True
        >>> ceil(6.004, 2) == 6.01
        True

    .. versionadded:: 3.3.0
    """
    return rounder(math.ceil, x, precision, shift_exactly=True)


# When used as an iteratee (e.g. count_by, group_by), only the element value
# should be passed; the optional `precision` parameter must not receive the
# collection index.  Marking _argcount=1 tells callit() to pass a single arg.
ceil._argcount = 1  # type: ignore[attr-defined]

NumT = t.TypeVar("NumT", int, float, "Decimal")
NumT2 = t.TypeVar("NumT2", int, float, "Decimal")
NumT3 = t.TypeVar("NumT3", int, float, "Decimal")


def clamp(x: NumT, lower: NumT2, upper: t.Union[NumT3, None] = None) -> t.Union[NumT, NumT2, NumT3]:
    """
    Clamps number within the inclusive lower and upper bounds.

    Args:
        x: Number to clamp.
        lower: Lower bound.
        upper: Upper bound

    Returns:
        number

    Example:

        >>> clamp(-10, -5, 5)
        -5
        >>> clamp(10, -5, 5)
        5
        >>> clamp(10, 5)
        5
        >>> clamp(-10, 5)
        -10

    .. versionadded:: 4.0.0
    """
    if upper is None:
        # Only an upper bound was given.
        return lower if x > lower else x  # type: ignore

    # Apply the upper bound first so that `lower` wins when the bounds are reversed (as in Lodash).
    return max(min(x, upper), lower)  # type: ignore


def divide(dividend: t.Union[NumberT, None], divisor: t.Union[NumberT, None]) -> float:
    """
    Divide two numbers.

    Args:
        dividend: The first number in a division.
        divisor: The second number in a division.

    Returns:
        Returns the quotient.

    Example:

        >>> divide(20, 5)
        4.0
        >>> divide(1.5, 3)
        0.5
        >>> divide(None, None)
        1.0
        >>> divide(5, None)
        5.0

    .. versionadded:: 4.0.0
    """
    return call_math_operator(dividend, divisor, operator.truediv, 1)


def floor(x: NumberT, precision: int = 0) -> float:
    """
    Round number down to precision.

    Args:
        x: Number to round down.
        precision: Rounding precision. Defaults to ``0``.

    Returns:
        Number rounded down.

    Example:

        >>> floor(3.75) == 3.0
        True
        >>> floor(3.215, 1) == 3.2
        True
        >>> floor(0.046, 2) == 0.04
        True

    .. versionadded:: 3.3.0
    """
    return rounder(math.floor, x, precision, shift_exactly=True)


# When used as an iteratee (e.g. count_by, group_by), only the element value
# should be passed; the optional `precision` parameter must not receive the
# collection index.  Marking _argcount=1 tells callit() to pass a single arg.
floor._argcount = 1  # type: ignore[attr-defined]


@t.overload
def max_(
    collection: t.Mapping[t.Any, "SupportsRichComparisonT"], default: Unset = UNSET
) -> "SupportsRichComparisonT": ...


@t.overload
def max_(
    collection: t.Mapping[t.Any, "SupportsRichComparisonT"], default: T
) -> t.Union["SupportsRichComparisonT", T]: ...


@t.overload
def max_(
    collection: t.Iterable["SupportsRichComparisonT"], default: Unset = UNSET
) -> "SupportsRichComparisonT": ...


@t.overload
def max_(
    collection: t.Iterable["SupportsRichComparisonT"], default: T
) -> t.Union["SupportsRichComparisonT", T]: ...


def max_(collection, default=UNSET):
    """
    Retrieves the maximum value of a `collection`.

    Args:
        collection: Collection to iterate over.
        default: Value to return if `collection` is empty.

    Returns:
        Maximum value.

    Example:

        >>> max_([1, 2, 3, 4])
        4
        >>> max_([], default=-1)
        -1

    .. versionadded:: 1.0.0

    .. versionchanged:: 4.0.0
        Moved iteratee iteratee support to :func:`max_by`.
    """
    return max_by(collection, default=default)


@t.overload
def max_by(
    collection: t.Mapping[t.Any, "SupportsRichComparisonT"],
    iteratee: None = None,
    default: Unset = UNSET,
) -> "SupportsRichComparisonT": ...


@t.overload
def max_by(
    collection: t.Mapping[t.Any, T2],
    iteratee: t.Callable[[T2], "SupportsRichComparisonT"],
    default: Unset = UNSET,
) -> T2: ...


@t.overload
def max_by(
    collection: t.Mapping[t.Any, T2],
    iteratee: t.Callable[[T2], "SupportsRichComparisonT"],
    *,
    default: T,
) -> t.Union[T2, T]: ...


@t.overload
def max_by(
    collection: t.Mapping[t.Any, "SupportsRichComparisonT"], iteratee: None = None, *, default: T
) -> t.Union["SupportsRichComparisonT", T]: ...


@t.overload
def max_by(
    collection: t.Iterable["SupportsRichComparisonT"], iteratee: None = None, default: Unset = UNSET
) -> "SupportsRichComparisonT": ...


@t.overload
def max_by(
    collection: t.Iterable[T2],
    iteratee: t.Callable[[T2], "SupportsRichComparisonT"],
    default: Unset = UNSET,
) -> T2: ...


@t.overload
def max_by(
    collection: t.Iterable[T2], iteratee: t.Callable[[T2], "SupportsRichComparisonT"], *, default: T
) -> t.Union[T2, T]: ...


@t.overload
def max_by(
    collection: t.Iterable["SupportsRichComparisonT"], iteratee: None = None, *, default: T
) -> t.Union["SupportsRichComparisonT", T]: ...


@t.overload
def max_by(collection: t.Iterable[T], iteratee: IterateeObjT, default: Unset = UNSET) -> T: ...


@t.overload
def max_by(collection: t.Iterable[T], iteratee: IterateeObjT, default: T2) -> t.Union[T, T2]: ...


def max_by(collection, iteratee=None, default=UNSET):
    """
    Retrieves the maximum value of a `collection`.

    Args:
        collection: Collection to iterate over.
        iteratee: Iteratee applied per iteration.
        default: Value to return if `collection` is empty.

    Returns:
        Maximum value.

    Example:

        >>> max_by([1.0, 1.5, 1.8], math.floor)
        1.0
        >>> max_by([{"a": 1}, {"a": 2}, {"a": 3}], "a")
        {'a': 3}
        >>> max_by([], default=-1)
        -1

    .. versionadded:: 4.0.0
    """
    if isinstance(collection, Mapping):
        collection = collection.values()

    if default is UNSET:
        return max(collection, key=pyd.iteratee(iteratee))
    return max(collection, key=pyd.iteratee(iteratee), default=default)


@t.overload
def median(
    collection: t.Mapping[T, T2], iteratee: t.Callable[[T2, T, t.Dict[T, T2]], MedianT]
) -> t.Union[float, MedianT]: ...


@t.overload
def median(
    collection: t.Mapping[T, T2], iteratee: t.Callable[[T2, T], MedianT]
) -> t.Union[float, MedianT]: ...


@t.overload
def median(
    collection: t.Mapping[t.Any, T2], iteratee: t.Callable[[T2], MedianT]
) -> t.Union[float, MedianT]: ...


@t.overload
def median(
    collection: t.Iterable[T], iteratee: t.Callable[[T, int, t.List[T]], MedianT]
) -> t.Union[float, MedianT]: ...


@t.overload
def median(
    collection: t.Iterable[T], iteratee: t.Callable[[T, int], MedianT]
) -> t.Union[float, MedianT]: ...


@t.overload
def median(
    collection: t.Iterable[T], iteratee: t.Callable[[T], MedianT]
) -> t.Union[float, MedianT]: ...


@t.overload
def median(
    collection: t.Mapping[t.Any, MedianT], iteratee: None = None
) -> t.Union[float, MedianT]: ...


@t.overload
def median(collection: t.Iterable[MedianT], iteratee: None = None) -> t.Union[float, MedianT]: ...


def median(collection, iteratee=None):
    """
    Calculate median of each element in `collection`. If iteratee is passed, each element of
    `collection` is passed through an iteratee before the median is computed.

    Args:
        collection: Collection to process.
        iteratee: Iteratee applied per iteration.

    Returns:
        Result of median.

    Example:

        >>> median([1, 2, 3, 4, 5])
        3
        >>> median([1, 2, 3, 4])
        2.5

    .. versionadded:: 2.1.0
    """
    collection = sorted(ret[0] for ret in iteriteratee(collection, iteratee))
    length = len(collection)
    if not length:
        # Match mean_by: empty collection has no median.
        return float("nan")
    middle = (length + 1) / 2

    if pyd.is_odd(length):
        result = collection[int(middle - 1)]
    else:
        left = int(middle - 1.5)
        right = int(middle - 0.5)
        middle_sum = collection[left] + collection[right]
        if (
            isinstance(middle_sum, float)
            and math.isinf(middle_sum)
            and math.isfinite(collection[left])
            and math.isfinite(collection[right])
        ):
            result = collection[left] / 2 + collection[right] / 2
        else:
            result = middle_sum / 2

    return result


@t.overload
def min_(
    collection: t.Mapping[t.Any, "SupportsRichComparisonT"], default: Unset = UNSET
) -> "SupportsRichComparisonT": ...


@t.overload
def min_(
    collection: t.Mapping[t.Any, "SupportsRichComparisonT"], default: T
) -> t.Union["SupportsRichComparisonT", T]: ...


@t.overload
def min_(
    collection: t.Iterable["SupportsRichComparisonT"], default: Unset = UNSET
) -> "SupportsRichComparisonT": ...


@t.overload
def min_(
    collection: t.Iterable["SupportsRichComparisonT"], default: T
) -> t.Union["SupportsRichComparisonT", T]: ...


def min_(collection, default=UNSET):
    """
    Retrieves the minimum value of a `collection`.

    Args:
        collection: Collection to iterate over.
        default: Value to return if `collection` is empty.

    Returns:
        Minimum value.

    Example:

        >>> min_([1, 2, 3, 4])
        1
        >>> min_([], default=100)
        100

    .. versionadded:: 1.0.0

    .. versionchanged:: 4.0.0
        Moved iteratee iteratee support to :func:`min_by`.
    """
    return min_by(collection, default=default)


@t.overload
def min_by(
    collection: t.Mapping[t.Any, "SupportsRichComparisonT"],
    iteratee: None = None,
    default: Unset = UNSET,
) -> "SupportsRichComparisonT": ...


@t.overload
def min_by(
    collection: t.Mapping[t.Any, T2],
    iteratee: t.Callable[[T2], "SupportsRichComparisonT"],
    default: Unset = UNSET,
) -> T2: ...


@t.overload
def min_by(
    collection: t.Mapping[t.Any, T2],
    iteratee: t.Callable[[T2], "SupportsRichComparisonT"],
    *,
    default: T,
) -> t.Union[T2, T]: ...


@t.overload
def min_by(
    collection: t.Mapping[t.Any, "SupportsRichComparisonT"], iteratee: None = None, *, default: T
) -> t.Union["SupportsRichComparisonT", T]: ...


@t.overload
def min_by(
    collection: t.Iterable["SupportsRichComparisonT"], iteratee: None = None, default: Unset = UNSET
) -> "SupportsRichComparisonT": ...


@t.overload
def min_by(
    collection: t.Iterable[T2],
    iteratee: t.Callable[[T2], "SupportsRichComparisonT"],
    default: Unset = UNSET,
) -> T2: ...


@t.overload
def min_by(
    collection: t.Iterable[T2], iteratee: t.Callable[[T2], "SupportsRichComparisonT"], *, default: T
) -> t.Union[T2, T]: ...


@t.overload
def min_by(
    collection: t.Iterable["SupportsRichComparisonT"], iteratee: None = None, *, default: T
) -> t.Union["SupportsRichComparisonT", T]: ...


@t.overload
def min_by(collection: t.Iterable[T], iteratee: IterateeObjT, default: Unset = UNSET) -> T: ...


@t.overload
def min_by(collection: t.Iterable[T], iteratee: IterateeObjT, default: T2) -> t.Union[T, T2]: ...


def min_by(collection, iteratee=None, default=UNSET):
    """
    Retrieves the minimum value of a `collection`.

    Args:
        collection: Collection to iterate over.
        iteratee: Iteratee applied per iteration.
        default: Value to return if `collection` is empty.

    Returns:
        Minimum value.

    Example:

        >>> min_by([1.8, 1.5, 1.0], math.floor)
        1.8
        >>> min_by([{"a": 1}, {"a": 2}, {"a": 3}], "a")
        {'a': 1}
        >>> min_by([], default=100)
        100

    .. versionadded:: 4.0.0
    """
    if isinstance(collection, Mapping):
        collection = collection.values()
    if default is UNSET:
        return min(collection, key=pyd.iteratee(iteratee))
    return min(collection, key=pyd.iteratee(iteratee), default=default)


def moving_mean(
    array: t.Sequence[SupportsMean[T3]], size: t.SupportsInt
) -> t.List[t.Union[T3, float]]:
    """
    Calculate moving mean of each element of `array`.

    Args:
        array: List to process.
        size: Positive window size.

    Returns:
        Result of moving average.

    Raises:
        ValueError: If the window size is not positive.

    Example:

        >>> moving_mean(range(10), 1)
        [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0]
        >>> moving_mean(range(10), 5)
        [2.0, 3.0, 4.0, 5.0, 6.0, 7.0]
        >>> moving_mean(range(10), 10)
        [4.5]

    .. versionadded:: 2.1.0

    .. versionchanged:: 4.0.0
        Rename to ``moving_mean`` and remove ``moving_average`` and ``moving_avg`` aliases.
    """
    result = []
    size = int(size)
    if size <= 0:
        raise ValueError("size must be positive")

    for i in range(size - 1, len(array) + 1):
        window = array[i - size : i]

        if len(window) == size:
            result.append(mean(window))

    return result


@t.overload
def multiply(multiplier: SupportsMul[int, T2], multiplicand: None) -> T2: ...


@t.overload
def multiply(multiplier: None, multiplicand: SupportsMul[int, T2]) -> T2: ...


@t.overload
def multiply(multiplier: None, multiplicand: None) -> int: ...


@t.overload
def multiply(multiplier: SupportsMul[T, T2], multiplicand: T) -> T2: ...


@t.overload
def multiply(multiplier: T, multiplicand: SupportsMul[T, T2]) -> T2: ...


def multiply(multiplier, multiplicand):
    """
    Multiply two numbers.

    Args:
        multiplier: The first number in a multiplication.
        multiplicand: The second number in a multiplication.

    Returns:
        Returns the product.

    Example:

        >>> multiply(4, 5)
        20
        >>> multiply(10, 4)
        40
        >>> multiply(None, 10)
        10
        >>> multiply(None, None)
        1

    .. versionadded:: 4.0.0
    """
    return call_math_operator(multiplier, multiplicand, operator.mul, 1)


@t.overload
def power(x: int, n: int) -> t.Union[int, float]: ...


@t.overload
def power(x: float, n: t.Union[int, float]) -> float: ...


@t.overload
def power(x: t.List[int], n: int) -> t.List[t.Union[int, float]]: ...


@t.overload
def power(x: t.List[float], n: t.Union[int, float]) -> t.List[float]: ...


def power(x, n):
    """
    Calculate exponentiation of `x` raised to the `n` power.

    Args:
        x: Base number.
        n: Exponent.

    Returns:
        Result of calculation.

    Example:

        >>> power(5, 2)
        25
        >>> power(12.5, 3)
        1953.125

    .. versionadded:: 2.1.0

    .. versionchanged:: 4.0.0
        Removed alias ``pow_``.
    """
    if pyd.is_number(x):
        result = pow(x, n)
    elif pyd.is_list(x):
        result = [pow(item, n) for item in x]
    else:
        result = None

    return result


@t.overload
def round_(x: t.List[SupportsRound[NumberT]], precision: int = 0) -> t.List[float]: ...


@t.overload
def round_(x: SupportsRound[NumberT], precision: int = 0) -> float: ...


def round_(x, precision=0):
    """
    Round number to precision.

    Args:
        x: Number to round.
        precision: Rounding precision. Defaults to ``0``.

    Returns:
        Rounded number.

    Example:

        >>> round_(3.275) == 3.0
        True
        >>> round_(3.275, 1) == 3.3
        True

    .. versionadded:: 2.1.0

    .. versionchanged:: 4.0.0
        Remove alias ``curve``.
    """
    return rounder(round, x, precision)


# When used as an iteratee (e.g. count_by, group_by), only the element value
# should be passed; the optional `precision` parameter must not receive the
# collection index.  Marking _argcount=1 tells callit() to pass a single arg.
round_._argcount = 1  # type: ignore[attr-defined]


@t.overload
def scale(array: t.Iterable["Decimal"], maximum: "Decimal") -> t.List["Decimal"]: ...


@t.overload
def scale(array: t.Iterable[NumberNoDecimalT], maximum: NumberNoDecimalT) -> t.List[float]: ...


@t.overload
def scale(array: t.Iterable[NumberT], maximum: int = 1) -> t.List[float]: ...


def scale(array, maximum: NumberT = 1):
    """
    Scale numbers proportionally so the largest input maps to `maximum`.

    Each result is ``(item / max(array)) * maximum``. For finite inputs, a positive
    input maximum and a nonnegative `maximum` preserve ordering and make `maximum`
    an upper bound. With all-negative inputs and a positive `maximum`, the scaling
    reverses ordering and results can exceed `maximum`. This is proportional scaling,
    not min-max normalization or clipping.

    Args:
        array: Nonempty iterable of numbers whose largest value is nonzero.
        maximum: Value to which the largest input is scaled. Defaults to ``1``.

    Returns:
        Scaled numbers.

    Example:

        >>> scale([1, 2, 3, 4])
        [0.25, 0.5, 0.75, 1.0]
        >>> scale([1, 2, 3, 4], 1)
        [0.25, 0.5, 0.75, 1.0]
        >>> scale([1, 2, 3, 4], 4)
        [1.0, 2.0, 3.0, 4.0]
        >>> scale([1, 2, 3, 4], 2)
        [0.5, 1.0, 1.5, 2.0]
        >>> scale([-1, -2], 1)
        [1.0, 2.0]
        >>> scale([-2, 0, 4], 2)
        [-1.0, 0.0, 2.0]

    .. versionadded:: 2.1.0
    """
    array = list(array)
    array_max = max(array)
    scaled_values = []
    for item in array:
        try:
            ratio = item / array_max
            scaled = ratio * maximum
        except OverflowError:
            if not all(
                type(value) is int or (type(value) is float and math.isfinite(value))
                for value in (item, array_max, maximum)
            ):
                raise
            # Mixed arithmetic can fail while converting an integer to float.
            exact = Fraction(item) * Fraction(maximum) / Fraction(array_max)
            scaled_values.append(float(exact))
            continue
        if (
            type(ratio) is float
            and (math.isinf(ratio) or abs(ratio) < sys.float_info.min)
            and all(
                type(value) is int or (type(value) is float and math.isfinite(value))
                for value in (item, array_max, maximum)
            )
            and item != 0
            and maximum != 0
        ):
            # Keep the ratio exact until the final conversion to float.
            exact = Fraction(item) * Fraction(maximum) / Fraction(array_max)
            try:
                scaled = float(exact)
            except OverflowError:
                pass
        scaled_values.append(scaled)
    return scaled_values


@t.overload
def slope(
    point1: t.Union[t.Tuple["Decimal", "Decimal"], t.List["Decimal"]],
    point2: t.Union[t.Tuple["Decimal", "Decimal"], t.List["Decimal"]],
) -> "Decimal": ...


@t.overload
def slope(
    point1: t.Union[t.Tuple[NumberNoDecimalT, NumberNoDecimalT], t.List[NumberNoDecimalT]],
    point2: t.Union[t.Tuple[NumberNoDecimalT, NumberNoDecimalT], t.List[NumberNoDecimalT]],
) -> float: ...


def slope(point1, point2):
    """
    Calculate the slope between two points.

    Args:
        point1: X and Y coordinates of first point.
        point2: X and Y cooredinates of second point.

    Returns:
        Calculated slope.

    Example:

        >>> slope((1, 2), (4, 8))
        2.0

    .. versionadded:: 2.1.0
    """
    x1, y1 = point1[0], point1[1]
    x2, y2 = point2[0], point2[1]

    if x1 == x2:
        # A vertical line has no finite slope. Report the signed infinity
        # of the rise, and NaN when there is no rise to sign it with
        # (identical points, or a NaN coordinate), matching what
        # (y2 - y1) / (x2 - x1) gives in float arithmetic. Compare the
        # y coordinates instead of subtracting them so that extreme
        # values cannot overflow here.
        if y1 != y1 or y2 != y2 or y1 == y2:  # noqa: PLR0124
            result = float("nan")
        else:
            result = INFINITY if y2 > y1 else -INFINITY
    else:
        try:
            rise, run = y2 - y1, x2 - x1
        except OverflowError:
            if not all(
                type(value) is int or (type(value) is float and math.isfinite(value))
                for value in (x1, y1, x2, y2)
            ):
                raise
            use_exact = True
        else:
            use_exact = any(
                isinstance(delta, float) and math.isinf(delta) for delta in (rise, run)
            ) and all(
                isinstance(value, int) or (isinstance(value, float) and math.isfinite(value))
                for value in (x1, y1, x2, y2)
            )
        if use_exact:
            # Finite coordinates can overflow during subtraction before division.
            exact = (Fraction(y2) - Fraction(y1)) / (Fraction(x2) - Fraction(x1))
            try:
                result = float(exact)
            except OverflowError:
                result = INFINITY if exact > 0 else -INFINITY
        else:
            result = rise / run

    return result


def std_deviation(array: t.Union[t.Iterable[NumberT], t.Mapping[t.Any, NumberT]]) -> float:
    """
    Calculate standard deviation of a collection of numbers.

    Args:
        array: Iterable of numbers or mapping whose values are numbers.

    Returns:
        Calculated standard deviation.

    Example:

        >>> round(std_deviation([1, 18, 20, 4]), 2) == 8.35
        True

    .. versionadded:: 2.1.0

    .. versionchanged:: 4.0.0
        Remove alias ``sigma``.
    """
    if isinstance(array, Mapping):
        array = list(array.values())
    elif isinstance(array, Iterator) or not isinstance(array, Sized):
        array = list(array)

    def _is_exact_or_finite(value):
        return (
            type(value) is int
            or (type(value) is float and math.isfinite(value))
            or (isinstance(value, decimal.Decimal) and value.is_finite())
        )

    try:
        result = math.sqrt(variance(array))
    except OverflowError:
        if not all(_is_exact_or_finite(value) for value in array):
            raise
        result = 0.0

    if result < math.sqrt(sys.float_info.min) or math.isinf(result):
        if len(array) > 0 and all(_is_exact_or_finite(value) for value in array):
            # Shift exactly before scaling so nearby large values remain distinct. Scaling also
            # avoids losing tiny deviations when their squares underflow or overflow float.
            offset = Fraction(next(iter(array)))
            differences = [Fraction(value) - offset for value in array]
            scale = max(abs(value) for value in differences)
            if not scale:
                return 0.0
            deviation = statistics.pstdev(float(value / scale) for value in differences)
            return float(scale * Fraction(deviation))

    return result


@t.overload
def subtract(minuend: "SupportsSub[T, T2]", subtrahend: T) -> T2: ...


@t.overload
def subtract(minuend: T, subtrahend: "SupportsSub[T, T2]") -> T2: ...


def subtract(minuend, subtrahend):
    """
    Subtracts two numbers.

    Args:
        minuend: Value passed in by the user.
        subtrahend: Value passed in by the user.

    Returns:
        Result of the difference from the given values.

    Example:

        >>> subtract(10, 5)
        5
        >>> subtract(-10, 4)
        -14
        >>> subtract(2, 0.5)
        1.5

    .. versionadded:: 4.0.0
    """
    return call_math_operator(minuend, subtrahend, operator.sub, 0)


def transpose(array: t.Iterable[t.Iterable[T]]) -> t.List[t.List[T]]:
    """
    Transpose the elements of `array`.

    Args:
        array: List to process.

    Returns:
        Transposed list.

    Example:

        >>> transpose([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
        [[1, 4, 7], [2, 5, 8], [3, 6, 9]]

    .. versionadded:: 2.1.0
    """
    trans: t.List[t.List[T]] = []

    # Avoid a generic path assignment per cell for rectangular sequences.
    # Keep iterators single-pass and preserve gap filling for ragged rows.
    if (type(array) is list or type(array) is tuple) and array and type(array[0]) in (list, tuple):
        width = len(array[0])
        if all((type(row) is list or type(row) is tuple) and len(row) == width for row in array):
            trans = [[] for _ in range(width)]
            for row in array:
                for column, value in enumerate(row):
                    trans[column].append(value)
            return trans

    for y, row in iterator(array):
        for x, col in iterator(row):
            trans = pyd.set_(trans, [x, y], col)

    return trans


@t.overload
def variance(array: t.Mapping[t.Any, "SupportsAdd[int, t.Any]"]) -> float: ...


@t.overload
def variance(array: t.Iterable["SupportsAdd[int, t.Any]"]) -> float: ...


def variance(array):
    """
    Calculate the variance of the elements in `array`.

    Iterators are saved for the mean and squared-deviation passes, including iterators that
    provide a length.

    Args:
        array: List to process.

    Returns:
        Calculated variance.

    Example:

        >>> variance([1, 18, 20, 4])
        69.6875

    .. versionadded:: 2.1.0
    """
    if isinstance(array, Mapping):
        array = list(array.values())
    elif isinstance(array, Iterator) or not isinstance(array, Sized):
        array = list(array)

    if len(array) > 0:
        array = _center_values(array)

    avg = mean(array)

    def var(x):
        return power(x - avg, 2)

    try:
        return pyd._(array).map_(var).mean().value()
    except OverflowError:
        if not all(
            type(value) is int or (type(value) is float and math.isfinite(value)) for value in array
        ):
            raise
        # A squared deviation can overflow even when its average is representable.
        return float(statistics.pvariance(map(Fraction, array)))


@t.overload
def zscore(
    collection: t.Mapping[T, T2], iteratee: t.Callable[[T2, T, t.Dict[T, T2]], NumberT]
) -> t.List[float]: ...


@t.overload
def zscore(
    collection: t.Mapping[T, T2], iteratee: t.Callable[[T2, T], NumberT]
) -> t.List[float]: ...


@t.overload
def zscore(
    collection: t.Mapping[t.Any, T2], iteratee: t.Callable[[T2], NumberT]
) -> t.List[float]: ...


@t.overload
def zscore(
    collection: t.Iterable[T], iteratee: t.Callable[[T, int, t.List[T]], NumberT]
) -> t.List[float]: ...


@t.overload
def zscore(collection: t.Iterable[T], iteratee: t.Callable[[T, int], NumberT]) -> t.List[float]: ...


@t.overload
def zscore(collection: t.Iterable[T], iteratee: t.Callable[[T], NumberT]) -> t.List[float]: ...


@t.overload
def zscore(collection: t.Iterable[NumberT], iteratee: None = None) -> t.List[float]: ...


def zscore(collection, iteratee=None):
    """
    Calculate the standard score assuming normal distribution. If iteratee is passed, each element
    of `collection` is passed through an iteratee before the standard score is computed.

    Args:
        collection: Collection to process.
        iteratee: Iteratee applied per iteration.

    Returns:
        Calculated standard score.

    Example:

        >>> results = zscore([1, 2, 3])

        # [-1.224744871391589, 0.0, 1.224744871391589]

    .. versionadded:: 2.1.0
    """
    array = pyd.map_(collection, iteratee)
    if array:
        array = _center_values(array)
    avg = mean(array)
    sig = std_deviation(array)

    result = []
    for item in array:
        difference = item - avg
        if isinstance(difference, decimal.Decimal):
            # The standard deviation is a float, which a Decimal cannot be divided by.
            difference = float(difference)
        if (
            (type(item) is int or type(item) is float)
            and type(avg) is float
            and math.isinf(difference)
            and (type(item) is int or math.isfinite(item))
            and math.isfinite(avg)
            and math.isfinite(sig)
            and sig != 0
        ):
            # Divide first only when subtracting finite values overflows.
            result.append(item / sig - avg / sig)
        else:
            result.append(difference / sig)
    return result


#
# Utility methods not a part of the main API
#


def _center_values(values):
    offset = next(iter(values))
    if isinstance(offset, int) and all(isinstance(value, int) for value in values):
        return [value - offset for value in values]
    if type(offset) is float and all(type(value) is float for value in values):
        # Use a small origin so that the mean can lie between adjacent inputs.
        # Keep the original values if shifting itself overflows or is non-finite.
        shifted = [value - offset for value in values]
        if all(map(math.isfinite, shifted)):
            return shifted
    return values


def call_math_operator(value1, value2, op, default):
    """Return the result of the math operation on the given values."""
    if value1 is None:
        value1 = default

    if value2 is None:
        value2 = default

    if not pyd.is_number(value1):
        try:
            value1 = float(value1)
        except Exception:
            pass

    if not pyd.is_number(value2):
        try:
            value2 = float(value2)
        except Exception:
            pass

    return op(value1, value2)


def rounder(func, x, precision, shift_exactly=False):
    if isinstance(precision, float) and math.isfinite(precision):
        # Like lodash's toInteger, truncate a fractional precision toward zero.
        precision = int(precision)
    factor = pow(10, precision)

    def rounder_func(item):
        if isinstance(item, int) and isinstance(precision, int) and precision < 0:
            # The float 10**precision is inexact, so round with integer arithmetic.
            scale = 10**-precision
            return float(func(Fraction(item, scale)) * scale)

        if isinstance(item, decimal.Decimal) and isinstance(precision, int):
            exact = item if item.is_finite() else None
            if exact is None and precision < 0:
                return func(item)
        elif (
            shift_exactly
            and isinstance(item, float)
            and isinstance(precision, int)
            and math.isfinite(item)
        ):
            # Use the shortest decimal representation so errors such as
            # 0.29 * 100 == 28.999999999999996 do not change floor or ceil results.
            exact = decimal.Decimal(repr(float(item)))
        else:
            exact = None

        if exact is not None:
            # Move the decimal point without a scale factor or context-dependent arithmetic.
            original = exact.as_tuple()
            shifted = decimal.Decimal(
                (original.sign, original.digits, int(original.exponent) + precision)
            )
            rounded = decimal.Decimal(func(shifted)).as_tuple()
            return float(
                decimal.Decimal((rounded.sign, rounded.digits, int(rounded.exponent) - precision))
            )
        if (
            func is round
            and isinstance(item, float)
            and math.isfinite(item)
            and isinstance(precision, int)
            and (precision < 0 or precision > sys.float_info.max_10_exp)
        ):
            # Adding 0.0 turns -0.0 into 0.0, as the scaled path below returns it.
            return round(item, precision) + 0.0
        scaled = item * factor
        if (
            func is round
            and isinstance(item, float)
            and math.isfinite(item)
            # Past 2**53 the scaled value can't hold the digits of the number, so
            # dividing it back changes a number that has nothing to round.
            and (not math.isfinite(scaled) or abs(scaled) >= 2**53)
        ):
            return round(item, precision)
        return func(scaled) / factor

    result = None

    if pyd.is_number(x):
        result = rounder_func(x)
    elif pyd.is_iterable(x):
        try:
            result = [rounder_func(item) for item in x]
        except TypeError:
            pass

    return result
