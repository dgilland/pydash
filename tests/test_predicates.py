from collections import ChainMap, OrderedDict, UserDict, UserString, defaultdict, deque
import datetime
import decimal
import operator
import re
from types import SimpleNamespace

import pytest

import pydash as _

from . import helpers


parametrize = pytest.mark.parametrize


@parametrize("error", [RuntimeError, ValueError, KeyError])
@parametrize("value", [{"item": 1}, [1], {"items": [1]}])
def test_is_match_with_propagates_customizer_errors(value, error):
    def customizer(_value, _other):
        raise error("comparison failed")

    with pytest.raises(error, match="comparison failed"):
        _.is_match_with(value, value, customizer)
    with pytest.raises(error, match="comparison failed"):
        _.is_match_with_cmp(value, customizer)(value)


@parametrize("value,source", [({}, {"missing": 1}), ([], [1])])
def test_is_match_with_missing_values_remain_nonmatches(value, source):
    def customizer(_value, _other):
        pytest.fail("missing values should not reach the customizer")

    assert _.is_match_with(value, source, customizer) is False


@parametrize(
    "value,other,expected",
    [
        ("a", "a", True),
        (None, None, True),
        (None, "", False),
        (1, str(1), False),
        # Equal primitives constructed at runtime are distinct objects, so
        # identity alone must not decide the result.
        (int("1000"), int("1000"), True),
        (float("1.5"), float("1.5"), True),
        ("".join(["ab", "cd"]), "abcd", True),
        (b"".join([b"a", b"b"]), b"ab", True),
        (float("nan"), float("nan"), True),
        (0.0, -0.0, True),
        # Strictness is preserved across types, and containers still
        # compare by identity rather than by value.
        (1, True, False),
        (1, 1.0, False),
        ([1], [1], False),
    ],
)
def test_eq(value, other, expected):
    assert _.eq(value, other) == expected
    assert _.eq_cmp(other)(value) == expected


@parametrize(
    "case,expected",
    [
        ((2, 1), True),
        ((2.5, 2.3), True),
        ((1, 2), False),
        ((2.3, 2.5), False),
        ((1, 1), False),
    ],
)
def test_gt(case, expected):
    assert _.gt(*case) == expected
    assert _.gt_cmp(case[1])(case[0]) == expected


@parametrize(
    "case,expected",
    [
        ((2, 1), True),
        ((2.5, 2.3), True),
        ((1, 2), False),
        ((2.3, 2.5), False),
        ((1, 1), True),
    ],
)
def test_gte(case, expected):
    assert _.gte(*case) == expected
    assert _.gte_cmp(case[1])(case[0]) == expected


@parametrize(
    "case,expected",
    [
        ((2, 1), False),
        ((2.5, 2.3), False),
        ((1, 2), True),
        ((2.3, 2.5), True),
        ((1, 1), False),
    ],
)
def test_lt(case, expected):
    assert _.lt(*case) == expected
    assert _.lt_cmp(case[1])(case[0]) == expected


@parametrize(
    "case,expected",
    [
        ((2, 1), False),
        ((2.5, 2.3), False),
        ((1, 2), True),
        ((2.3, 2.5), True),
        ((1, 1), True),
    ],
)
def test_lte(case, expected):
    assert _.lte(*case) == expected
    assert _.lte_cmp(case[1])(case[0]) == expected


@parametrize(
    "case,expected",
    [
        ((3, 2, 4), True),
        ((4, 8), True),
        ((4, 2), False),
        ((2, 2), False),
        ((1.2, 2), True),
        ((5.2, 4), False),
        (("", 5), False),
        ((2, ""), False),
        ((-1, -2, ""), True),
        # Reversed ranges (start > end) are supported by swapping the bounds,
        # matching lodash's documented ``_.inRange(-3, -2, -6) // => true``.
        ((-3, -2, -6), True),
        ((-2, -2, -6), False),  # exclusive upper bound after swap
        ((-6, -2, -6), True),  # inclusive lower bound after swap
        ((1, 5, 0), True),
    ],
)
def test_in_range(case, expected):
    assert _.in_range(*case) == expected
    assert _.in_range_cmp(*case[1:])(case[0]) == expected


@parametrize(
    "case,expected",
    [
        ([], True),
        ({}, True),
        ("", True),
        (0, False),
        (True, False),
    ],
)
def test_is_associative(case, expected):
    assert _.is_associative(case) == expected


@parametrize(
    "case,expected",
    [
        ("", True),
        ("\n", True),
        (" ", True),
        ("a", False),
    ],
)
def test_is_blank(case, expected):
    assert _.is_blank(case) == expected


@parametrize(
    "case,expected",
    [
        (True, True),
        (False, True),
        (0, False),
        ("", False),
    ],
)
def test_is_boolean(case, expected):
    assert _.is_boolean(case) == expected


@parametrize(
    "case,expected",
    [
        (list, True),
        (dict, True),
        ([].append, True),
        ({}.update, True),
        (1, True),
        (True, True),
        (None, True),
        (datetime, False),
        (parametrize, False),
        ("a", False),
        (lambda: None, False),
    ],
)
def test_is_builtin(case, expected):
    assert _.is_builtin(case) == expected


@parametrize(
    "case,expected",
    [
        (datetime.date.today(), True),
        (datetime.datetime.today(), True),
        ("2014-01-01", False),
        ("2014-01-01T00:00:00", False),
        (1, False),
    ],
)
def test_is_date(case, expected):
    assert _.is_date(case) == expected


@parametrize(
    "case,expected",
    [
        ([3, 2, 1], True),
        ([6, 5, 5], True),
        (0, True),
        ([5, 4, 4, 3, 1], True),
        ([5, 4, 4, 5, 4, 3], False),
    ],
)
def test_is_decreasing(case, expected):
    assert _.is_decreasing(case) == expected


@parametrize(
    "case,expected",
    [({}, True), ([], False), (1, False), ("a", False), (iter([]), False), (iter({}), False)],
)
def test_is_dict(case, expected):
    assert _.is_dict(case) == expected


@parametrize(
    "case,expected",
    [
        (True, True),
        (0, True),
        (123.45, True),
        ("", True),
        ({}, True),
        ([], True),
        (False, True),
        (None, True),
        ({"a": 1}, False),
        ([1], False),
        ("Hello", False),
        (["Hello", "World"], False),
    ],
)
def test_is_empty(case, expected):
    assert _.is_empty(case) == expected


@parametrize(
    "case,expected",
    [
        ((1, 1), True),
        ((1, 2), False),
        (("1", "1"), True),
        (("1", "2"), False),
        (([1], {"a": 1}), False),
        (({"a": 1}, {"a": 1}), True),
        (({"a": 1}, {"b": 1}), False),
        (([1, 2, 3], [1, 2, 3]), True),
        (([1, 2, 3], [1, 2]), False),
        (([1, 2], [1, 2, 3]), False),
        (([1, 2, 3], [1, 2]), False),
        (([1, 2], [1, 2, 3]), False),
        ((["hello", "goodbye"], ["hi", "goodbye"]), False),
    ],
)
def test_is_equal(case, expected):
    assert _.is_equal(*case) == expected
    assert _.is_equal_cmp(*case[1:])(case[0]) == expected


def test_is_equal_nan():
    nan = float("nan")
    assert _.is_equal(nan, nan) is True
    assert _.is_equal([nan], [nan]) is True
    assert _.is_equal({"a": nan}, {"a": nan}) is True
    assert _.is_equal([nan], [1.0]) is False
    assert _.is_equal((nan,), (nan,)) is True
    assert _.is_equal([(nan,)], [(nan,)]) is True


@parametrize("container", [list, dict, tuple])
@parametrize("nested", [False, True])
def test_is_equal_identical_cyclic_containers(container, nested):
    child = []
    value = {"child": child} if container is dict else container([child])
    child.append(value)
    left, right = ([value], [value]) if nested else (value, value)

    assert _.is_equal(left, right) is True
    assert _.is_equal_cmp(right)(left) is True
    assert _.is_equal_with(left, right, None) is True


def test_is_equal_shared_cycle_keeps_comparing_other_values():
    cycle = []
    cycle.append(cycle)

    assert _.is_equal([cycle, 1], [cycle, 2]) is False
    assert _.is_equal([cycle, float("nan")], [cycle, float("nan")]) is True


def test_is_equal_independent_cyclic_containers():
    left = [1]
    left.append(left)
    right = [1]
    right.append(right)

    assert _.is_equal(left, right) is True
    assert _.is_equal_with(left, right, None) is True

    left_dict = {"value": 1}
    left_dict["self"] = left_dict
    right_dict = {"value": 1}
    right_dict["self"] = right_dict

    assert _.is_equal(left_dict, right_dict) is True


def test_is_equal_independent_cycles_keep_comparing_other_values():
    left = []
    left.extend([left, 1])
    right = []
    right.extend([right, 2])

    assert _.is_equal(left, right) is False


@parametrize("value", [[1], {"value": 1}, (1,)])
def test_is_equal_identical_containers_honor_nested_customizer(value):
    def customizer(left, right):
        return False if isinstance(left, int) else None

    assert _.is_equal_with(value, value, customizer) is False


@parametrize("container", [list, dict, tuple])
def test_is_equal_identical_container_subclasses_keep_their_equality(container):
    class UnequalContainer(container):
        __hash__ = None

        def __eq__(self, other):
            return False

    value = UnequalContainer()
    assert _.is_equal(value, value) is False


def test_is_equal_preserves_container_eq():
    # Subclasses keep their own __eq__: order still matters.
    assert _.is_equal(OrderedDict(a=1, b=2), OrderedDict(b=2, a=1)) is False
    assert _.is_equal(OrderedDict(a=1, b=2), OrderedDict(a=1, b=2)) is True


def test_is_equal_decimal_nan():
    assert _.is_equal(decimal.Decimal("NaN"), decimal.Decimal("NaN")) is True
    assert _.is_equal([decimal.Decimal("NaN")], [decimal.Decimal("NaN")]) is True
    assert _.is_equal(decimal.Decimal("NaN"), decimal.Decimal("1")) is False


def test_is_equal_array_like_eq_not_forced_to_bool():
    # Types whose __eq__ returns a non-bool (e.g. numpy arrays) must not
    # be forced into a truth value by the NaN handling.
    class ArrayLike:
        __hash__ = object.__hash__

        def __eq__(self, other):
            return self

        def __bool__(self):
            raise ValueError("truth value is ambiguous")

    result = _.is_equal(ArrayLike(), ArrayLike())
    assert isinstance(result, ArrayLike)


@parametrize(
    "case,expected",
    [
        ((1, 1, None), True),
        ((1, 2, None), False),
        (("1", "1", None), True),
        (("1", "2", None), False),
        (([1], {"a": 1}, None), False),
        (([1], {"a": 1}, lambda a, b: True), True),
        (({"a": 1}, {"a": 1}, None), True),
        (({"a": 1}, {"b": 1}, lambda a, b: None if isinstance(a, dict) else True), False),
        (([1, 2, 3], [1, 2, 3], None), True),
        (([1, 2, 3], [1, 2], None), False),
        (([1, 2], [1, 2, 3], None), False),
        (([1, 2, 3], [1, 2], lambda a, b: None if isinstance(a, list) else True), False),
        (([1, 2], [1, 2, 3], lambda a, b: None if isinstance(a, list) else True), False),
        ((["hello", "goodbye"], ["hi", "goodbye"], helpers.is_equal_iteratee0), True),
    ],
)
def test_is_equal_with(case, expected):
    assert _.is_equal_with(*case) == expected
    assert _.is_equal_with_cmp(*case[1:])(case[0]) == expected


@parametrize(
    "value,other,expected",
    [
        ({"a.b": "hello"}, {"a.b": "HELLO"}, True),
        ({"a[0]": "hello"}, {"a[0]": "HELLO"}, True),
        ({("a", "b"): "hello"}, {("a", "b"): "HELLO"}, True),
        ([{"a.b": "hello"}], [{"a.b": "HELLO"}], True),
        ({"a.b": "hello"}, {"a": {"b": "HELLO"}}, False),
        ({"a[0]": "hello"}, {"a": ["HELLO"]}, False),
        ({"1": "hello"}, {1: "HELLO"}, False),
        ({"plain": "hello"}, {"plain": "HELLO"}, True),
    ],
)
def test_is_equal_with_literal_dictionary_keys(value, other, expected):
    def customizer(left, right):
        if isinstance(left, str) and isinstance(right, str):
            return left.casefold() == right.casefold()
        return None

    assert _.is_equal_with(value, other, customizer) is expected
    assert _.is_equal_with(other, value, customizer) is expected
    assert _.is_equal_with_cmp(other, customizer)(value) is expected


@parametrize("value", [[], {}, [[]], {"items": {}}, {"items": []}, [{"items": {}}]])
def test_is_equal_with_empty_containers(value):
    def customizer(_value, _other):
        return None

    assert _.is_equal_with(value, value, customizer) is True
    assert _.is_equal_with_cmp(value, customizer)(value) is True


@parametrize("value", [[], {}])
def test_is_equal_with_empty_containers_honors_customizer(value):
    assert _.is_equal_with(value, value, lambda _value, _other: False) is False


@parametrize("case,expected", [(Exception(), True), ({}, False), ([], False)])
def test_is_error(case, expected):
    assert _.is_error(case) == expected


@parametrize(
    "case,expected",
    [
        (2, True),
        (16, True),
        (1, False),
        (3.0, False),
        (3.5, False),
        (None, False),
    ],
)
def test_is_even(case, expected):
    assert _.is_even(case) == expected


@parametrize(
    "case,expected",
    [
        (1.0, True),
        (3.245, True),
        (1, False),
        (True, False),
        ("", False),
    ],
)
def test_is_float(case, expected):
    assert _.is_float(case) == expected


@parametrize(
    "case,expected",
    [
        (lambda x: x + 1, True),
        ("Hello, world!", False),
    ],
)
def test_is_function(case, expected):
    assert _.is_function(case) == expected


@parametrize(
    "case,expected",
    [
        ([1, 2, 3], True),
        ([5, 5, 6], True),
        (0, True),
        ([1, 2, 3, 4, 4, 5], True),
        ([1, 2, 3, 4, 4, 3], False),
    ],
)
def test_is_increasing(case, expected):
    assert _.is_increasing(case) == expected


@parametrize(
    "case,expected",
    [
        ([], True),
        ("", True),
        ((), True),
        ({}, False),
        (1, False),
        (None, False),
    ],
)
def test_is_indexed(case, expected):
    assert _.is_indexed(case) == expected


@parametrize(
    "case,expected",
    [
        ((1, int), True),
        ((1.0, float), True),
        (([], (list, str)), True),
        (([], dict), False),
        ((True, float), False),
    ],
)
def test_is_instance_of(case, expected):
    assert _.is_instance_of(*case) == expected
    assert _.is_instance_of_cmp(case[1])(case[0]) == expected


@parametrize(
    "case,expected",
    [
        (1, True),
        (2, True),
        (1.0, False),
        (True, False),
        (None, False),
        ([], False),
    ],
)
def test_is_integer(case, expected):
    assert _.is_integer(case) == expected


@parametrize(
    "case,expected",
    [
        ([], True),
        ({}, True),
        ((), True),
        ("a", True),
        (5, False),
        (None, False),
    ],
)
def test_is_iterable(case, expected):
    assert _.is_iterable(case) == expected


@parametrize(
    "case,expected",
    [
        ('{"one": 1, "two": {"three": "3"}, "four": [4]}', True),
        ({"one": 1, "two": {"three": "3"}, "four": [4]}, False),
        ("", False),
        (1, False),
        (True, False),
    ],
)
def test_is_json(case, expected):
    assert _.is_json(case) == expected


@parametrize(
    "case,expected",
    [
        ([1, 2, 3], True),
        ({}, False),
    ],
)
def test_is_list(case, expected):
    assert _.is_list(case) == expected


@parametrize(
    "case,expected",
    [
        (({"name": "fred", "age": 40}, {"age": 40}), True),
        (({"name": "fred", "age": 40}, {"age": 40, "active": True}), False),
        (([1, 2, 3], [1, 2]), True),
        (([1, 2, 3], [1, 2, 3, 4]), False),
        (({}, {}), True),
        (({"a": 1}, {}), True),
        (([], []), True),
        (([1], []), True),
    ],
)
def test_is_match(case, expected):
    assert _.is_match(*case) == expected
    assert _.is_match_cmp(case[1])(case[0]) == expected


def test_is_match_handles_cyclic_structures():
    obj = {"name": "root"}
    obj["self"] = obj
    source = {"name": "root"}
    source["self"] = source
    assert _.is_match(obj, source) is True

    mismatched = {"name": "other"}
    mismatched["self"] = mismatched
    assert _.is_match(obj, mismatched) is False

    obj_list = [1]
    obj_list.append(obj_list)
    source_list = [1]
    source_list.append(source_list)
    assert _.is_match(obj_list, source_list) is True
    assert _.is_match_with(obj, source, lambda *_args: None) is True


@parametrize("factory", [dict, UserDict, ChainMap])
@parametrize("key", ["1", "01", "+1", "-1"])
def test_is_match_requires_literal_mapping_keys(factory, key):
    obj = factory({int(key): "admin"})
    source = {key: "admin"}

    assert _.is_match(obj, source) is False
    assert _.is_match_cmp(source)(obj) is False

    def customizer(*_args):
        pytest.fail("a missing literal key must not reach the customizer")

    assert _.is_match_with(obj, source, customizer) is False
    assert _.is_match_with_cmp(source, customizer)(obj) is False
    assert dict(obj) == {int(key): "admin"}


@parametrize("factory", [dict, UserDict, ChainMap])
@parametrize("nested_in_list", [False, True])
def test_is_match_requires_literal_keys_in_nested_mappings(factory, nested_in_list):
    def wrap(value):
        return {"records": [value] if nested_in_list else value}

    source = wrap(factory({"1": None}))
    assert _.is_match(wrap(factory({1: None})), source) is False
    assert _.is_match(wrap(factory({"1": None, 1: "other"})), source) is True
    assert _.is_match(wrap(factory({"1": "other", 1: None})), source) is False


@parametrize("factory", [dict, UserDict, ChainMap])
def test_mapping_match_predicates_filter_records_by_literal_keys(factory):
    records = [
        factory({1: "admin"}),
        factory({"1": "admin"}),
        factory({1: "admin", "1": "guest"}),
        factory({1: "guest", "1": "admin"}),
    ]
    source = {"1": "admin"}
    expected = [records[1], records[3]]

    assert _.filter_(records, source) == expected
    assert _.chain(records).filter_(source).value() == expected
    assert _.filter_(records, _.matches(source)) == expected
    assert _.find(records, source) is records[1]
    assert _.reject(records, source) == [records[0], records[2]]
    assert _.partition(records, source) == [expected, [records[0], records[2]]]
    assert _.matches_property("record", source)({"record": records[0]}) is False
    assert _.matches_property("record", source)({"record": records[1]}) is True


def test_is_match_does_not_create_missing_defaultdict_entries():
    obj = defaultdict(lambda: "admin", {1: "admin"})
    assert _.is_match(obj, {"1": "admin"}) is False
    assert dict(obj) == {1: "admin"}


def test_is_match_keeps_sequence_attribute_and_path_lookup_behavior():
    class Record:
        role = "admin"

    assert _.is_match(["admin"], {"0": "admin"}) is True
    assert _.is_match(Record(), {"role": "admin"}) is True
    assert _.is_match({1: "admin"}, {1: "admin"}) is True
    assert _.is_match({"a.b": 1}, {"a.b": 1}) is True
    assert _.get({1: "admin"}, "1") == "admin"


@parametrize(
    "case,expected",
    [
        (([1, 2], [2, 4], lambda a, b: None if isinstance(a, list) else b == a + a), True),
        (([1, 2], [2, 4], lambda a, b, key: a == b == key), False),
        (([0, 1], [0, 1], lambda a, b, key: a == b == key), True),
        (({"a": 1}, {"a": 1}, lambda a, b: None), True),
        (({"a": 1}, {"a": 2}, lambda a, b: None), False),
        (({"a": 1}, {"a": 1}, lambda a, b: False), False),
    ],
)
def test_is_match_with(case, expected):
    assert _.is_match_with(*case) == expected
    assert _.is_match_with_cmp(*case[1:])(case[0]) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3], operator.le), True),
        (([3, 2, 1], operator.ge), True),
        (([1, 1, 2], operator.lt), False),
        (([3, 3, 2], operator.gt), False),
    ],
)
def test_is_monotone(case, expected):
    assert _.is_monotone(*case) == expected
    assert _.is_monotone_cmp(case[1])(case[0]) == expected


@parametrize("factory", [tuple, deque])
def test_monotone_checks_items_of_sequences(factory):
    assert _.is_increasing(factory([1, 2, 2])) is True
    assert _.is_increasing(factory([3, 1, 2])) is False
    assert _.is_decreasing(factory([2, 2, 1])) is True
    assert _.is_decreasing(factory([1, 2, 3])) is False
    assert _.is_strictly_increasing(factory([1, 2, 2])) is False
    assert _.is_strictly_decreasing(factory([2, 2, 1])) is False
    assert _.is_monotone(factory([3, 1, 2]), operator.le) is False


@parametrize(
    "value",
    ["cba", b"cba", bytearray(b"cba"), memoryview(b"cba"), UserString("cba")],
)
def test_monotone_treats_text_as_single_value(value):
    assert _.is_increasing(value) is True


@parametrize(
    "case,expected",
    [
        (0, False),
        (123456789123456789123456789, False),
        (123.45, False),
        (decimal.Decimal(1), False),
        ("1", True),
        (None, True),
        (10**400, False),
        (float("inf"), False),
        (float("nan"), True),
        (decimal.Decimal("Infinity"), False),
        (decimal.Decimal("NaN"), True),
        (decimal.Decimal("sNaN"), True),
    ],
)
def test_is_nan(case, expected):
    assert _.is_nan(case) == expected


def test_is_nan_removes_nan_from_numbers():
    assert _.reject([1.5, float("nan"), decimal.Decimal("NaN"), 3], _.is_nan) == [1.5, 3]


@parametrize(
    "case,expected",
    [
        (-1, True),
        (-1.25, True),
        (-0.1, True),
        (0, False),
        (1, False),
        (True, False),
        (False, False),
    ],
)
def test_is_negative(case, expected):
    assert _.is_negative(case) == expected


@parametrize(
    "case,expected",
    [
        (None, True),
        (0, False),
    ],
)
def test_is_none(case, expected):
    assert _.is_none(case) == expected


@parametrize(
    "case,expected",
    [
        (0, True),
        (123456789123456789123456789, True),
        (123.45, True),
        (decimal.Decimal(1), True),
        ("1", False),
        (True, False),
        (False, False),
    ],
)
def test_is_number(case, expected):
    assert _.is_number(case) == expected


@parametrize(
    "case,expected",
    [({}, True), ([], True), (1, False), ("a", False), (iter([]), False), (iter({}), False)],
)
def test_is_object(case, expected):
    assert _.is_object(case) == expected


@parametrize(
    "case,expected",
    [
        (1, True),
        (3.0, True),
        (3.5, True),
        (2, False),
        (16, False),
        (None, False),
    ],
)
def test_is_odd(case, expected):
    assert _.is_odd(case) == expected


@parametrize(
    "case,expected",
    [(1, True), (1.25, True), (0.1, True), (-1, False), (0, False), (True, False), (False, False)],
)
def test_is_positive(case, expected):
    assert _.is_positive(case) == expected


@parametrize(
    "case,expected",
    [
        (re.compile(""), True),
        ("", False),
        ("Hello, world!", False),
        (1, False),
        ({}, False),
        ([], False),
        (None, False),
    ],
)
def test_is_reg_exp(case, expected):
    assert _.is_reg_exp(case) == expected


@parametrize("case,expected", [(set(), True), ([1, 2, 3], False)])
def test_is_set(case, expected):
    assert _.is_set(case) == expected


@parametrize(
    "case,expected",
    [
        ([1, 2, 3], False),
        ([3, 2, 1], True),
        ([1, 1, 2], False),
        ([3, 3, 2], False),
    ],
)
def test_is_strictly_decreasing(case, expected):
    assert _.is_strictly_decreasing(case) == expected


@parametrize(
    "case,expected",
    [
        ([1, 2, 3], True),
        ([3, 2, 1], False),
        ([1, 1, 2], False),
        ([3, 3, 2], False),
    ],
)
def test_is_strictly_increasing(case, expected):
    assert _.is_strictly_increasing(case) == expected


@parametrize(
    "case,expected",
    [("", True), ("Hello, world!", True), (1, False), ({}, False), ([], False), (None, False)],
)
def test_is_string(case, expected):
    assert _.is_string(case) == expected


@parametrize(
    "case,expected",
    [
        ((), True),
        ([], False),
        ({}, False),
    ],
)
def test_is_tuple(case, expected):
    assert _.is_tuple(case) == expected


@parametrize(
    "case,expected",
    [
        (0, True),
        (0.0, False),
        ("", False),
        (True, False),
        (False, False),
    ],
)
def test_is_zero(case, expected):
    assert _.is_zero(case) == expected


@parametrize("obj", [[], [1], {}, None])
def test_is_match_empty_iterator_source(obj):
    assert _.is_match(obj, iter([]))


@parametrize(
    "case,expected",
    [
        (({1, 2}, {1, 2}), True),
        (({1, 2, 3}, {3, 1}), True),
        (({1}, {1, 3}), False),
        (({1}, set()), True),
        ((frozenset([1, 2]), {2}), True),
        (({"a": 1, "b": 2}.keys(), {"b"}), True),
        (({"tags": {"x", "y"}}, {"tags": {"y"}}), True),
        (({"tags": {"x", "y"}}, {"tags": {"z"}}), False),
        (([{"tags": {"x"}}], [{"tags": {"x"}}]), True),
        (({"tags": None}, {"tags": {"x"}}), False),
    ],
)
def test_is_match_compares_sets_by_their_elements(case, expected):
    assert _.is_match(*case) is expected


def test_is_match_treats_distinct_nan_values_as_matching():
    # Distinct NaN objects are unequal with ==, but eq/is_equal treat NaN as
    # equal to itself, so a source containing NaN should match an object
    # whose corresponding value is a different NaN object.
    assert _.is_match({"a": float("nan")}, {"a": float("nan")}) is True
    assert _.is_match([{"a": [float("nan")]}], [{"a": [float("nan")]}]) is True
    assert _.is_match({"a": decimal.Decimal("NaN")}, {"a": decimal.Decimal("NaN")}) is True
    assert _.is_match({"tags": {float("nan"), 1}}, {"tags": {float("nan")}}) is True
    assert _.is_match(float("nan"), float("nan")) is True
    assert _.is_match({"a": 1.0}, {"a": float("nan")}) is False
    assert _.is_match({"a": float("nan")}, {"a": 1.0}) is False

    records = [{"a": 1.0}, {"a": float("nan")}]
    assert _.find(records, {"a": float("nan")}) is records[1]

    # A customizer verdict still wins; returning None falls through to the
    # NaN-aware comparison.
    assert _.is_match_with({"a": float("nan")}, {"a": float("nan")}, lambda *_: False) is False
    assert _.is_match_with({"a": float("nan")}, {"a": float("nan")}, lambda *_: None) is True


def test_filter_by_set_property():
    records = [{"id": 1, "roles": {"admin", "dev"}}, {"id": 2, "roles": {"dev"}}]
    assert _.filter_(records, {"roles": {"admin"}}) == [records[0]]


@parametrize(
    "obj,source,expected",
    [
        ({"tags": {"Red", "Blue"}}, {"tags": {"blue"}}, True),
        ({"tags": {"Red", "Blue"}}, {"tags": {"blue", "RED"}}, True),
        ({"tags": {"Red", "Blue"}}, {"tags": {"blue", "green"}}, False),
        ({"tags": {"Red", 1}}, {"tags": {"red", 1}}, True),
    ],
)
def test_is_match_with_calls_customizer_for_set_elements(obj, source, expected):
    def ignore_case(obj_value, src_value):
        both_strings = _.is_string(obj_value) and _.is_string(src_value)
        return obj_value.lower() == src_value.lower() if both_strings else None

    assert _.is_match_with(obj, source, ignore_case) is expected


@parametrize("source", [[], {}, (), set()])
@parametrize("value", [None, 0, 7, 1.5, True, decimal.Decimal("1"), "", "text"])
def test_is_match_nested_empty_source_does_not_match_plain_values(value, source):
    assert _.is_match({"a": value}, {"a": source}) is False
    assert _.is_match([value], [source]) is False
    assert _.is_match({"a": [{"b": value}]}, {"a": [{"b": source}]}) is False


@parametrize("source", [[], {}, (), set()])
@parametrize("value", [[], [1], {}, {"b": 1}, (1, 2), {1}, SimpleNamespace(b=1)])
def test_is_match_nested_empty_source_matches_containers(value, source):
    assert _.is_match({"a": value}, {"a": source}) is True


def test_is_match_with_customizer_decides_nested_empty_source():
    def none_is_empty(obj_value, _src_value):
        return True if obj_value is None else None

    assert _.is_match_with({"a": None}, {"a": []}, none_is_empty) is True
    assert _.is_match_with({"a": 1}, {"a": []}, none_is_empty) is False
    assert _.is_match_with({"a": None}, {"a": []}, lambda *_: False) is False


def test_filter_by_empty_property():
    records = [{"id": 1, "tags": None}, {"id": 2, "tags": []}, {"id": 3, "tags": ["x"]}, {"id": 4}]
    assert _.filter_(records, {"tags": []}) == [records[1], records[2]]
    assert _.filter_(records, ["tags", []]) == [records[1], records[2]]


def test_is_match_does_not_truth_test_iterable_sources():
    class Source(list):
        def __bool__(self):
            raise AssertionError("source truth value is not needed")

    assert _.is_match([1, 2], Source([1]))
    assert not _.is_match([2], Source([1]))
    assert not _.is_match([], iter([1]))
