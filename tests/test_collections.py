from collections import UserDict, deque, namedtuple
import math
from operator import add, attrgetter, itemgetter, methodcaller, mul
from types import MappingProxyType

import pytest

import pydash as _

from . import helpers


parametrize = pytest.mark.parametrize


@parametrize("factory", [list, tuple, iter])
def test_right_reductions_keep_original_sequence_indexes(factory):
    values = [10, 20, 30]

    def collect(accumulator, value, index):
        return accumulator + [(index, value)]

    expected = [(2, 30), (1, 20), (0, 10)]
    assert _.reduce_right(factory(values), collect, []) == expected
    assert _.reductions_right(factory(values), collect, []) == [
        expected[:1],
        expected[:2],
        expected,
    ]
    assert _.reductions(factory(values), collect, [], from_right=True)[-1] == expected
    assert values == [10, 20, 30]


@parametrize("factory", [list, tuple, iter])
def test_right_reductions_keep_indexes_without_an_initial_accumulator(factory):
    def weighted_total(accumulator, value, index):
        return accumulator + value * (index + 1)

    assert _.reduce_right(factory([10, 20, 30]), weighted_total) == 80
    assert _.reductions_right(factory([10, 20, 30]), weighted_total) == [70, 80]


@parametrize("factory", [dict, MappingProxyType])
def test_reduce_right_mapping_order(factory):
    collection = factory({"a": "A", "b": "B", "c": "C"})
    keys = []

    def join(acc, value, key):
        keys.append(key)
        return acc + value

    assert _.reduce_right(collection, join, "") == "CBA"
    assert keys == ["c", "b", "a"]
    assert list(collection.items()) == [("a", "A"), ("b", "B"), ("c", "C")]
    assert _.reductions_right(collection, lambda acc, value: acc + value, "") == ["C", "CB", "CBA"]
    assert _.reduce_right(factory({}), join, "") == ""


@parametrize(
    "case,expected",
    [
        ((["a", "b", "c", "d", "e"], [0], [2], [4]), ["a", "c", "e"]),
        ((["moe", "larry", "curly"], 0, 2), ["moe", "curly"]),
        (({"a": 1, "b": 2, "c": 3}, "a", "b"), [1, 2]),
    ],
)
def test_at(case, expected):
    assert _.at(*case) == expected


@parametrize(
    "case,expected",
    [
        (([4.3, 6.1, 6.4], lambda num: int(math.floor(num))), {4: 1, 6: 2}),
        (([{"one": 1}, {"one": 1}, {"two": 2}, {"one": 1}], {"one": 1}), {True: 3, False: 1}),
        (([{"one": 1}, {"one": 1}, {"two": 2}, {"one": 1}], "one"), {1: 3, None: 1}),
        (({1: 0, 2: 0, 4: 3},), {0: 2, 3: 1}),
        # pydash.floor/ceil/round_ have an optional `precision` arg; when used as
        # an iteratee the collection index must not be passed as precision.
        (([6.1, 4.2, 6.3], _.floor), {6.0: 2, 4.0: 1}),
        (([6.1, 4.2, 6.3], _.ceil), {7.0: 2, 5.0: 1}),
        (([1.1, 1.9, 2.1], _.round_), {1.0: 1, 2.0: 2}),
    ],
)
def test_count_by(case, expected):
    assert _.count_by(*case) == expected


@parametrize(
    "case,expected",
    [
        (([True, 1, None, "yes"], bool), False),
        (([True, 1, None, "yes"],), False),
        (([{"name": "moe", "age": 40}, {"name": "larry", "age": 50}], "age"), True),
        (([{"name": "moe", "age": 40}, {"name": "larry", "age": 50}], {"age": 50}), False),
    ],
)
def test_every(case, expected):
    assert _.every(*case) == expected


@parametrize(
    "case,expected",
    [
        (([0, True, False, None, 1, 2, 3],), [True, 1, 2, 3]),
        (([1, 2, 3, 4, 5, 6], lambda num: num % 2 == 0), [2, 4, 6]),
        ((["a", " ", "b"], str.strip), ["a", "b"]),
        (
            (
                [
                    {"name": "barney", "age": 36, "blocked": False},
                    {"name": "fred", "age": 40, "blocked": True},
                ],
                "blocked",
            ),
            [{"name": "fred", "age": 40, "blocked": True}],
        ),
        (
            (
                [
                    {"name": "barney", "age": 36, "blocked": False},
                    {"name": "fred", "age": 40, "blocked": True},
                ],
                {"age": 36},
            ),
            [{"name": "barney", "age": 36, "blocked": False}],
        ),
        (
            ([{"name": "moe", "age": 40}, {"name": "larry", "age": 50}], {"age": 40}),
            [{"name": "moe", "age": 40}],
        ),
    ],
)
def test_filter_(case, expected):
    assert _.filter_(*case) == expected


@parametrize(
    "case,expected",
    [
        (
            (
                [
                    {"name": "barney", "age": 36, "blocked": False},
                    {"name": "fred", "age": 40, "blocked": True},
                    {"name": "pebbles", "age": 1, "blocked": False},
                ],
                lambda c: c["age"] < 40,
            ),
            {"name": "barney", "age": 36, "blocked": False},
        ),
        (
            (
                [
                    {"name": "barney", "age": 36, "blocked": False},
                    {"name": "fred", "age": 40, "blocked": True},
                    {"name": "pebbles", "age": 1, "blocked": False},
                ],
                {"age": 1},
            ),
            {"name": "pebbles", "age": 1, "blocked": False},
        ),
        (
            (
                [
                    {"name": "barney", "age": 36, "blocked": False},
                    {"name": "fred", "age": 40, "blocked": True},
                    {"name": "pebbles", "age": 1, "blocked": False},
                ],
                "blocked",
            ),
            {"name": "fred", "age": 40, "blocked": True},
        ),
        (
            (
                [
                    {"name": "barney", "age": 36, "blocked": False},
                    {"name": "fred", "age": 40, "blocked": True},
                    {"name": "pebbles", "age": 1, "blocked": False},
                ],
            ),
            {"name": "barney", "age": 36, "blocked": False},
        ),
        (({"abc": 1, "xyz": 2, "c": 3}.keys(), lambda x: "y" in x), "xyz"),
        (({"abc": 1, "xyz": 2, "c": 3}.values(), lambda x: x < 2), 1),
    ],
)
def test_find(case, expected):
    assert _.find(*case) == expected


def test_find_class_object():
    obj = helpers.Object(a=1, b=2)
    assert _.find([None, {}, obj], {"b": 2}) == obj


def test_find_namedtuple():
    User = namedtuple("User", ["first_name", "last_name"])
    obj = User(first_name="Bob", last_name="Smith")
    assert _.find([None, {}, obj], {"first_name": "Bob"}) == obj


@parametrize(
    "case,expected",
    [(({"abc": 1, "xyz": 2, "c": 3}.values(), helpers.Filter(lambda x: x < 2)), 1)],
)
def test_find_using_callable_class(case, expected):
    assert _.find(*case) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3, 4], lambda num: num % 2 == 1), 3),
        (({"abc": 1, "xyz": 2, "c": 3}.keys(), lambda x: "y" in x), "xyz"),
        (({"abc": 1, "xyz": 2, "c": 3}.values(), lambda x: x < 2), 1),
    ],
)
def test_find_last(case, expected):
    assert _.find_last(*case) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3], None), [1, 2, 3]),
        (([[1], [2], [3]], None), [1, 2, 3]),
        (([[[1]], [[2]], [[3]]], None), [[1], [2], [3]]),
        (([1, 2, 3], lambda x: [x - 1]), [0, 1, 2]),
        (([1, 2, 3], lambda x: [[x], [x]]), [[1], [1], [2], [2], [3], [3]]),
    ],
)
def test_flat_map(case, expected):
    assert _.flat_map(*case) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3], None), [1, 2, 3]),
        (([[1], [2], [3]], None), [1, 2, 3]),
        (([[[1]], [[2]], [[3]]], None), [1, 2, 3]),
        (([1, 2, 3], lambda x: [x - 1]), [0, 1, 2]),
        (([1, 2, 3], lambda x: [[x], [x]]), [1, 1, 2, 2, 3, 3]),
    ],
)
def test_flat_map_deep(case, expected):
    assert _.flat_map_deep(*case) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3], None), [1, 2, 3]),
        (([[1], [2], [3]], None), [1, 2, 3]),
        (([[[1]], [[2]], [[3]]], None), [[1], [2], [3]]),
        (([[[1]], [[2]], [[3]]], None, 1), [[1], [2], [3]]),
        (([[[1]], [[2]], [[3]]], None, 2), [1, 2, 3]),
    ],
)
def test_flat_map_depth(case, expected):
    assert _.flat_map_depth(*case) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3], helpers.noop), [1, 2, 3]),
        (([1, 2, 3], lambda value: value < 2), [1, 2, 3]),
        (({"one": 1, "two": 2, "three": 3}, helpers.noop), {"one": 1, "two": 2, "three": 3}),
    ],
)
def test_for_each(case, expected):
    assert _.for_each(*case) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3], helpers.noop), [1, 2, 3]),
        (([1, 2, 3], lambda value: value < 2), [1, 2, 3]),
        (({"one": 1, "two": 2, "three": 3}, helpers.noop), {"one": 1, "two": 2, "three": 3}),
    ],
)
def test_for_each_right(case, expected):
    assert _.for_each_right(*case) == expected


@parametrize(
    "case,expected",
    [
        (([4.2, 6.1, 6.4], lambda num: int(math.floor(num))), {4: [4.2], 6: [6.1, 6.4]}),
    ],
)
def test_group_by(case, expected):
    assert _.group_by(*case) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3], 1), True),
        (([1, 2, 3], 1, 2), False),
        (({"name": "fred", "age": 40}, "fred"), True),
        (("pebbles", "eb"), True),
        (("pebbles", 1), False),
        (("123", 1), False),
        (("pebbles", None), False),
        (("pebbles", ["e"]), False),
        (("pebbles", b"e"), False),
        ((b"pebbles", "e"), False),
        ((b"pebbles", 101), True),
        ((b"pebbles", None), False),
        ((bytearray(b"pebbles"), [101]), False),
        ((b"pebbles", 256), False),
        ((bytearray(b"pebbles"), -1), False),
        ((bytearray(b"pebbles"), memoryview(b"eb"), 1), True),
        ((b"pebbles", b"eb", 2), False),
    ],
)
def test_includes(case, expected):
    assert _.includes(*case) == expected


@parametrize(
    "values,target,offset,expected",
    [
        ([1, 2, 3], 2, 0, True),
        ([1, 2, 3], 1, 1, False),
        ([1, 2, 3], 2, -2, True),
        ([1, 2, 3], 1, -2, False),
        ([1, 2, 3], 1, -(10**40), True),
        ([1, 2, 3], 3, 10**40, False),
        ([], 1, 0, False),
    ],
)
def test_includes_deque_respects_offset(values, target, offset, expected):
    assert _.includes(deque(values), target, offset) is expected


@parametrize(
    "case,expected",
    [
        (([{"a": {"b": 2}}, {"a": {"c": 3}}], "a.items"), [{"b": 2}.items(), {"c": 3}.items()]),
        (
            ([{"a": {"b": {"c": 2}}}, {"a": {"b": {"c": 3}}}], "a.b.items"),
            [{"c": 2}.items(), {"c": 3}.items()],
        ),
        (([[1, 2], [3, 4]], sum), [3, 7]),
        ((["ab", "cd"], str.upper), ["AB", "CD"]),
        ((["a-b", "c-d"], str.split, "-"), [["a", "b"], ["c", "d"]]),
    ],
)
def test_invoke_map(case, expected):
    assert _.invoke_map(*case) == expected


@parametrize(
    "case,expected",
    [
        (
            ([{"dir": "left", "code": 97}, {"dir": "right", "code": 100}], "dir"),
            {"left": {"dir": "left", "code": 97}, "right": {"dir": "right", "code": 100}},
        ),
    ],
)
def test_key_by(case, expected):
    assert _.key_by(*case) == expected


@parametrize(
    "case,expected,sort_results",
    [
        (([1, 2, 3],), [1, 2, 3], False),
        (([1.1, 2.1, 3.1], int), [1, 2, 3], False),
        (([1, 2, 3], lambda num: num * 3), [3, 6, 9], False),
        (([[1], [2, 3], [4, 5, 6]], len), [1, 2, 3], False),
        (([" a ", "b "], str.strip), ["a", "b"], False),
        ((["a b", "c d"], str.split), [["a", "b"], ["c", "d"]], False),
        ((["a\nb", "c\nd"], str.splitlines), [["a", "b"], ["c", "d"]], False),
        (({"one": 1, "two": 2, "three": 3}, lambda num: num * 3), [3, 6, 9], True),
        (
            ([{"name": "moe", "age": 40}, {"name": "larry", "age": 50}], "name"),
            ["moe", "larry"],
            False,
        ),
        (
            (
                [
                    {"level1": {"level2": {"level3": {"value": 1}}}},
                    {"level1": {"level2": {"level3": {"value": 2}}}},
                    {"level1": {"level2": {"level3": {"value": 3}}}},
                    {"level1": {"level2": {"level3": {"value": 4}}}},
                    {"level1": {"level2": {}}},
                    {},
                ],
                "level1.level2.level3.value",
            ),
            [1, 2, 3, 4, None, None],
            False,
        ),
        (([[0, 1], [2, 3], [4, 5]], 1), [1, 3, 5], False),
        (
            (
                [{"a": 1, "b": 2, "c": -1}, {"a": 3, "b": 4, "c": -1}, {"a": 5, "b": 6, "c": -1}],
                itemgetter("a", "b"),
            ),
            [(1, 2), (3, 4), (5, 6)],
            False,
        ),
        (
            (
                [helpers.Object(a=1, b=2, c=-1), helpers.Object(a=3, b=4, c=-1)],
                attrgetter("a", "b"),
            ),
            [(1, 2), (3, 4)],
            False,
        ),
        (
            (
                [{"a": 1, "b": 2, "c": -1}, {"a": 3, "b": 4}, {"a": 5}],
                methodcaller("__len__"),
            ),
            [3, 2, 1],
            False,
        ),
    ],
)
def test_map_(case, expected, sort_results):
    actual = _.map_(*case)

    if sort_results:
        actual = sorted(actual)

    assert actual == expected


@parametrize(
    "func,values,expected",
    [
        (_.capitalize, ["FOO", "BAR"], ["Foo", "Bar"]),
        (_.number_format, [1234, 5678], ["1,234", "5,678"]),
        (_.pascal_case, ["FOO BAR", "BAR BAZ"], ["FooBar", "BarBaz"]),
        (_.parse_int, ["10", "10", "10"], [10, 10, 10]),
        (_.quote, ["a", "b"], ['"a"', '"b"']),
        (_.slugify, ["Foo Bar", "Bar Baz"], ["foo-bar", "bar-baz"]),
        (_.split, ["a b", "c d"], [["a", "b"], ["c", "d"]]),
        (_.to_boolean, ["true", "false"], [True, False]),
        (_.to_list, ["ab", "cd"], [["a", "b"], ["c", "d"]]),
        (_.to_number, ["1.55", "2.55"], [2.0, 3.0]),
        (_.trim, [" a ", " b "], ["a", "b"]),
        (_.trim_end, [" a ", " b "], [" a", " b"]),
        (_.trim_start, [" a ", " b "], ["a ", "b "]),
        (_.truncate, ["a" * 31, "b"], ["a" * 27 + "...", "b"]),
        (_.unquote, ['"a"', "1b1"], ["a", "1b1"]),
        (_.words, ["a b", "c d"], [["a", "b"], ["c", "d"]]),
    ],
)
def test_map_passes_only_the_element_to_functions_with_options(func, values, expected):
    assert _.map_(values, func) == expected
    assert _.map_values(dict(zip("xyz", values)), func) == dict(zip("xyz", expected))


def test_map_using_class_instance_method_with_kwargs():
    class Thing:
        def double(self, value, **kwargs):
            return value * 2

    values = [1, 2, 3]
    thing = Thing()
    result = _.map_(values, thing.double)
    assert result == [2, 4, 6]


@parametrize(
    "case,expected",
    [
        (
            (
                [
                    {"a": 1, "b": 2, "c": 3},
                    {"a": 1, "b": 2, "c": 4},
                    {"a": 1, "b": 2, "c": 5},
                    {"a": 1, "b": 1, "c": 6},
                    {"a": 1, "b": 1, "c": 7},
                    {"a": 2, "b": 2, "c": 8},
                    {"a": 2, "b": 2, "c": 9},
                    {"a": 2, "b": 2, "c": 10},
                    {"a": 3, "b": 1, "c": 11},
                ],
                "a",
            ),
            {
                1: [
                    {"a": 1, "b": 2, "c": 3},
                    {"a": 1, "b": 2, "c": 4},
                    {"a": 1, "b": 2, "c": 5},
                    {"a": 1, "b": 1, "c": 6},
                    {"a": 1, "b": 1, "c": 7},
                ],
                2: [{"a": 2, "b": 2, "c": 8}, {"a": 2, "b": 2, "c": 9}, {"a": 2, "b": 2, "c": 10}],
                3: [{"a": 3, "b": 1, "c": 11}],
            },
        ),
        (
            (
                [
                    {"a": 1, "b": 2, "c": 3},
                    {"a": 1, "b": 2, "c": 4},
                    {"a": 1, "b": 2, "c": 5},
                    {"a": 1, "b": 1, "c": 6},
                    {"a": 1, "b": 1, "c": 7},
                    {"a": 2, "b": 2, "c": 8},
                    {"a": 2, "b": 2, "c": 9},
                    {"a": 2, "b": 2, "c": 10},
                    {"a": 3, "b": 1, "c": 11},
                ],
                "a",
                "b",
            ),
            {
                1: {
                    2: [
                        {"a": 1, "b": 2, "c": 3},
                        {"a": 1, "b": 2, "c": 4},
                        {"a": 1, "b": 2, "c": 5},
                    ],
                    1: [{"a": 1, "b": 1, "c": 6}, {"a": 1, "b": 1, "c": 7}],
                },
                2: {
                    2: [
                        {"a": 2, "b": 2, "c": 8},
                        {"a": 2, "b": 2, "c": 9},
                        {"a": 2, "b": 2, "c": 10},
                    ]
                },
                3: {1: [{"a": 3, "b": 1, "c": 11}]},
            },
        ),
        (
            (
                [
                    {"a": 1, "b": 2, "c": 3},
                    {"a": 1, "b": 2, "c": 4},
                    {"a": 1, "b": 2, "c": 5},
                    {"a": 1, "b": 1, "c": 6},
                    {"a": 1, "b": 1, "c": 7},
                    {"a": 2, "b": 2, "c": 8},
                    {"a": 2, "b": 2, "c": 9},
                    {"a": 2, "b": 2, "c": 10},
                    {"a": 3, "b": 1, "c": 11},
                ],
            ),
            [
                {"a": 1, "b": 2, "c": 3},
                {"a": 1, "b": 2, "c": 4},
                {"a": 1, "b": 2, "c": 5},
                {"a": 1, "b": 1, "c": 6},
                {"a": 1, "b": 1, "c": 7},
                {"a": 2, "b": 2, "c": 8},
                {"a": 2, "b": 2, "c": 9},
                {"a": 2, "b": 2, "c": 10},
                {"a": 3, "b": 1, "c": 11},
            ],
        ),
    ],
)
def test_nest(case, expected):
    assert _.nest(*case) == expected


@parametrize("make_collection", [list, iter])
@parametrize("properties", [(), ([],), ([], [])])
def test_nest_with_no_grouping_properties_returns_original(make_collection, properties):
    item = {"category": "a"}
    collection = make_collection([item])

    assert _.nest(collection, *properties) is collection
    assert list(collection) == [item]


@parametrize(
    "case,expected",
    [
        (
            (
                [
                    {"user": "barney", "age": 36},
                    {"user": "fred", "age": 40},
                    {"user": "barney", "age": 26},
                    {"user": "fred", "age": 30},
                ],
                [],
            ),
            [
                {"user": "barney", "age": 36},
                {"user": "fred", "age": 40},
                {"user": "barney", "age": 26},
                {"user": "fred", "age": 30},
            ],
        ),
        (
            (
                [
                    {"user": "barney", "age": 36},
                    {"user": "fred", "age": 40},
                    {"user": "barney", "age": 26},
                    {"user": "fred", "age": 30},
                ],
                ["user", "age"],
            ),
            [
                {"user": "barney", "age": 26},
                {"user": "barney", "age": 36},
                {"user": "fred", "age": 30},
                {"user": "fred", "age": 40},
            ],
        ),
        (
            (
                [
                    {"user": "barney", "age": 36},
                    {"user": "fred", "age": 40},
                    {"user": "barney", "age": 26},
                    {"user": "fred", "age": 30},
                ],
                ["-user", "age"],
            ),
            [
                {"user": "fred", "age": 30},
                {"user": "fred", "age": 40},
                {"user": "barney", "age": 26},
                {"user": "barney", "age": 36},
            ],
        ),
        (
            (
                [
                    {"user": "barney", "age": 36},
                    {"user": "fred", "age": 40},
                    {"user": "barney", "age": 26},
                    {"user": "fred", "age": 30},
                ],
                ["user", "-age"],
            ),
            [
                {"user": "barney", "age": 36},
                {"user": "barney", "age": 26},
                {"user": "fred", "age": 40},
                {"user": "fred", "age": 30},
            ],
        ),
        (
            (
                [
                    {"user": "barney", "age": 36},
                    {"user": "fred", "age": 40},
                    {"user": "barney", "age": 26},
                    {"user": "fred", "age": 30},
                ],
                ["-user", "-age"],
            ),
            [
                {"user": "fred", "age": 40},
                {"user": "fred", "age": 30},
                {"user": "barney", "age": 36},
                {"user": "barney", "age": 26},
            ],
        ),
        (
            (
                {
                    1: {"user": "barney", "age": 36},
                    2: {"user": "fred", "age": 40},
                    3: {"user": "barney", "age": 26},
                    4: {"user": "fred", "age": 30},
                },
                ["user", "age"],
            ),
            [
                {"user": "barney", "age": 26},
                {"user": "barney", "age": 36},
                {"user": "fred", "age": 30},
                {"user": "fred", "age": 40},
            ],
        ),
        (
            (
                [
                    {"user": "barney", "age": 36},
                    {"user": "fred", "age": 40},
                    {"user": "barney", "age": 26},
                    {"user": "fred", "age": 30},
                ],
                [],
                True,
            ),
            [
                {"user": "barney", "age": 36},
                {"user": "fred", "age": 40},
                {"user": "barney", "age": 26},
                {"user": "fred", "age": 30},
            ],
        ),
        (
            (
                [
                    {"user": "barney", "age": 36},
                    {"user": "fred", "age": 40},
                    {"user": "barney", "age": 26},
                    {"user": "fred", "age": 30},
                ],
                ["user", "age"],
                True,
            ),
            list(
                reversed(
                    [
                        {"user": "barney", "age": 26},
                        {"user": "barney", "age": 36},
                        {"user": "fred", "age": 30},
                        {"user": "fred", "age": 40},
                    ]
                )
            ),
        ),
        (
            (
                [
                    {"user": "barney", "age": 36},
                    {"user": "fred", "age": 40},
                    {"user": "barney", "age": 26},
                    {"user": "fred", "age": 30},
                ],
                ["-user", "age"],
                True,
            ),
            list(
                reversed(
                    [
                        {"user": "fred", "age": 30},
                        {"user": "fred", "age": 40},
                        {"user": "barney", "age": 26},
                        {"user": "barney", "age": 36},
                    ]
                )
            ),
        ),
        (
            (
                [
                    {"user": "barney", "age": 36},
                    {"user": "fred", "age": 40},
                    {"user": "barney", "age": 26},
                    {"user": "fred", "age": 30},
                ],
                ["user", "-age"],
                True,
            ),
            list(
                reversed(
                    [
                        {"user": "barney", "age": 36},
                        {"user": "barney", "age": 26},
                        {"user": "fred", "age": 40},
                        {"user": "fred", "age": 30},
                    ]
                )
            ),
        ),
        (
            (
                [
                    {"user": "barney", "age": 36},
                    {"user": "fred", "age": 40},
                    {"user": "barney", "age": 26},
                    {"user": "fred", "age": 30},
                ],
                ["-user", "-age"],
                True,
            ),
            list(
                reversed(
                    [
                        {"user": "fred", "age": 40},
                        {"user": "fred", "age": 30},
                        {"user": "barney", "age": 36},
                        {"user": "barney", "age": 26},
                    ]
                )
            ),
        ),
        (
            (
                {
                    1: {"user": "barney", "age": 36},
                    2: {"user": "fred", "age": 40},
                    3: {"user": "barney", "age": 26},
                    4: {"user": "fred", "age": 30},
                },
                ["user", "age"],
                True,
            ),
            list(
                reversed(
                    [
                        {"user": "barney", "age": 26},
                        {"user": "barney", "age": 36},
                        {"user": "fred", "age": 30},
                        {"user": "fred", "age": 40},
                    ]
                )
            ),
        ),
        (
            (
                [
                    {"user": "barney", "age": 36},
                    {"user": "fred", "age": 40},
                    {"user": "barney", "age": 26},
                    {"user": "fred", "age": 30},
                ],
                ["user", "age"],
                [False, True],
                True,
            ),
            list(
                reversed(
                    [
                        {"user": "fred", "age": 30},
                        {"user": "fred", "age": 40},
                        {"user": "barney", "age": 26},
                        {"user": "barney", "age": 36},
                    ]
                )
            ),
        ),
        (
            (
                [
                    {"user": "barney", "age": 36},
                    {"user": "fred", "age": 40},
                    {"user": "barney", "age": 26},
                    {"user": "fred", "age": 30},
                ],
                ["user", "age"],
                [False],
                True,
            ),
            list(
                reversed(
                    [
                        {"user": "fred", "age": 30},
                        {"user": "fred", "age": 40},
                        {"user": "barney", "age": 26},
                        {"user": "barney", "age": 36},
                    ]
                )
            ),
        ),
    ],
)
def test_order_by(case, expected):
    assert _.order_by(*case) == expected


def test_order_by_accepts_iterable_orders():
    items = [
        {"a": 1, "b": 1, "id": "first"},
        {"a": 2, "b": 2, "id": "second"},
        {"a": 2, "b": 1, "id": "third"},
        {"a": 2, "b": 1, "id": "fourth"},
    ]

    expected = _.order_by(items, ["a", "b"], [False, True])
    assert _.order_by(items, ["a", "b"], (order for order in [False, True])) == expected
    assert [item["id"] for item in expected] == ["third", "fourth", "second", "first"]

    # An empty iterable should behave like an empty list, including key-prefix directions.
    assert _.order_by(items, ["-a"], iter([])) == _.order_by(items, ["-a"], [])

    # Unspecified per-key directions still default to ascending.
    assert _.order_by(items, ["a", "b"], iter([False])) == _.order_by(items, ["a", "b"], [False])


@pytest.mark.parametrize(
    "orders,expected",
    [
        (["asc", "desc"], [[1, 2], [1, 1], [2, 1]]),
        (["desc", "asc"], [[2, 1], [1, 1], [1, 2]]),
        (["desc", True], [[2, 1], [1, 1], [1, 2]]),
    ],
)
def test_order_by_accepts_asc_and_desc(orders, expected):
    assert _.order_by([[2, 1], [1, 1], [1, 2]], [0, 1], orders) == expected


@pytest.mark.parametrize(
    "args,expected_ids",
    [
        (("age",), [2, 3, 1]),
        (("-age",), [1, 3, 2]),
        (("address.zip",), [3, 1, 2]),
        (("age", "desc"), [1, 3, 2]),
        (("age", "asc"), [2, 3, 1]),
        (("age", ["desc"]), [1, 3, 2]),
        (("age", None, True), [1, 3, 2]),
        ((["age"], "desc"), [1, 3, 2]),
    ],
)
def test_order_by_accepts_single_key(args, expected_ids):
    people = [
        {"id": 1, "age": 40, "address": {"zip": "b"}},
        {"id": 2, "age": 20, "address": {"zip": "c"}},
        {"id": 3, "age": 30, "address": {"zip": "a"}},
    ]

    assert [person["id"] for person in _.order_by(people, *args)] == expected_ids


def test_order_by_accepts_single_index():
    rows = [["b", 1], ["a", 2], ["c", 0]]

    assert _.order_by(rows, 0) == [["a", 2], ["b", 1], ["c", 0]]
    assert _.order_by(rows, 1) == [["c", 0], ["b", 1], ["a", 2]]
    assert _.order_by(rows, 1, "desc") == [["a", 2], ["b", 1], ["c", 0]]


def test_order_by_rejects_unknown_single_order():
    with pytest.raises(ValueError, match="Invalid sort order: 'down'"):
        _.order_by([{"a": 1}], "a", "down")


def test_order_by_does_not_truth_test_order_iterable():
    class Directions:
        def __init__(self, directions):
            self.directions = directions

        def __iter__(self):
            return iter(self.directions)

        def __bool__(self):
            raise ValueError("sort directions have no truth value")

    rows = [[2, 2], [1, 0], [2, 1]]
    assert _.order_by(rows, [0, 1], Directions([False, True])) == [
        rows[2],
        rows[0],
        rows[1],
    ]
    assert _.order_by(rows, [0], Directions([])) == [rows[1], rows[0], rows[2]]


@parametrize("orders", [None, [], iter([]), False, [True]])
def test_order_by_numeric_keys_with_default_directions(orders):
    rows = [[2, "second"], [1, "first"], [2, "third"]]
    expected = [rows[1], rows[0], rows[2]]
    assert _.order_by(rows, [0], orders) == expected
    assert rows == [[2, "second"], [1, "first"], [2, "third"]]


def test_order_by_numeric_keys_mapping_and_chain():
    rows = [{0: 2, "name": "a"}, {0: 1, "name": "b"}, {0: 2, "name": "c"}]
    expected = [rows[1], rows[2], rows[0]]
    assert _.order_by(dict(enumerate(rows)), [0, "-name"]) == expected
    assert _.chain(rows).order_by([0, "-name"]).value() == expected


def test_order_by_numeric_keys_explicit_and_reverse_directions():
    rows = [[2], [1], [3]]
    assert _.order_by(rows, [0], [False]) == [[3], [2], [1]]
    assert _.order_by(rows, [0], True) == [[3], [2], [1]]
    assert _.order_by(rows, [0], reverse=True) == [[3], [2], [1]]


@parametrize(
    "order",
    ["ASC", "DESC", "Desc", "ascending", "descending", "anything", "", None, 0, 1],
)
def test_order_by_rejects_invalid_order(order):
    with pytest.raises(ValueError, match="Invalid sort order"):
        _.order_by([[2], [1]], [0], [order])


@parametrize(
    "case,expected",
    [
        (([1, 2, 3], lambda item: item % 2), [[1, 3], [2]]),
        (([1.2, 2.3, 3.4], lambda item: math.floor(item) % 2), [[1.2, 3.4], [2.3]]),
        (
            (
                [
                    {"name": "barney", "age": 36},
                    {"name": "fred", "age": 40, "blocked": True},
                    {"name": "pebbles", "age": 1},
                ],
                {"age": 1},
            ),
            [
                [{"name": "pebbles", "age": 1}],
                [{"name": "barney", "age": 36}, {"name": "fred", "age": 40, "blocked": True}],
            ],
        ),
        (
            (
                [
                    {"name": "barney", "age": 36},
                    {"name": "fred", "age": 40, "blocked": True},
                    {"name": "pebbles", "age": 1},
                ],
                "blocked",
            ),
            [
                [{"name": "fred", "age": 40, "blocked": True}],
                [{"name": "barney", "age": 36}, {"name": "pebbles", "age": 1}],
            ],
        ),
    ],
)
def test_partition(case, expected):
    assert _.partition(*case) == expected


@parametrize(
    "case,expected",
    [
        (([{"name": "moe", "age": 40}, {"name": "larry", "age": 50}], "name"), ["moe", "larry"]),
        (
            (
                [
                    {"level1": {"level2": {"level3": {"value": 1}}}},
                    {"level1": {"level2": {"level3": {"value": 2}}}},
                    {"level1": {"level2": {"level3": {"value": 3}}}},
                    {"level1": {"level2": {"level3": {"value": 4}}}},
                    {"level1": {"level2": {}}},
                    {},
                ],
                "level1.level2.level3.value",
            ),
            [1, 2, 3, 4, None, None],
        ),
    ],
)
def test_pluck(case, expected):
    assert _.pluck(*case) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3], None), 1),
        (([1, 2, 3], helpers.reduce_iteratee0), 6),
        (({"a": 1, "b": 2, "c": 3}, helpers.reduce_iteratee1, {}), {"a": 3, "b": 6, "c": 9}),
        (([1, 2, 3, 4], mul), 24),
        (([1, 2, 3], add, 10), 16),
        (([3, 9, 2], max), 9),
        (([12, 18], math.gcd), 6),
        (([-3, -2], abs), 3),
    ],
)
def test_reduce_(case, expected):
    assert _.reduce_(*case) == expected


@parametrize("mapping_type", [dict, MappingProxyType])
@parametrize("values,expected", [({"first": 1}, 1), ({"first": 1, "second": 2, "third": 3}, 6)])
def test_reduce_mapping_without_accumulator(mapping_type, values, expected):
    collection = mapping_type(values)
    visited = []

    def accumulate(total, value, key):
        visited.append(key)
        return total + value

    assert _.reduce_(collection, accumulate) == expected
    assert visited == list(values)[1:]
    assert dict(collection) == values


@parametrize("mapping_type", [dict, MappingProxyType])
def test_reduce_empty_mapping_without_accumulator(mapping_type):
    with pytest.raises(TypeError, match=r"reduce_\(\) of empty sequence with no initial value"):
        _.reduce_(mapping_type({}), lambda total, value: total + value)


@parametrize("case,exception", [(([],), TypeError)])
def test_reduce_raise(case, exception):
    raised = False

    try:
        _.reduce_(*case)
    except exception:
        raised = True

    assert raised


@parametrize(
    "case,expected",
    [
        (([1, 2, 3], None), 3),
        (([1, 2, 3], helpers.reduce_iteratee0), 6),
        (([[0, 1], [2, 3], [4, 5]], helpers.reduce_right_iteratee0), [4, 5, 2, 3, 0, 1]),
        (({"a": 1, "b": 2, "c": 3}, helpers.reduce_iteratee1, {}), {"a": 3, "b": 6, "c": 9}),
        ((["a", "b", "c"], add), "cba"),
        (([-3, -2], abs), 2),
    ],
)
def test_reduce_right(case, expected):
    assert _.reduce_right(*case) == expected


@parametrize("case,exception", [(([],), TypeError)])
def test_reduce_right_exception(case, exception):
    raised = False

    try:
        _.reduce_right(*case)
    except exception:
        raised = True

    assert raised


@parametrize(
    "case,expected",
    [
        (([1, 2, 3], None), [1, 1]),
        (([1, 2, 3], helpers.reduce_iteratee0), [3, 6]),
        (([1, 2, 3, 4, 5], helpers.reduce_iteratee0, 0), [1, 3, 6, 10, 15]),
        (([1, 2, 3], add), [3, 6]),
        (([-3, -2], abs), [3]),
    ],
)
def test_reductions(case, expected):
    assert _.reductions(*case) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3], None), [3, 3]),
        (([1, 2, 3], helpers.reduce_iteratee0), [5, 6]),
        (
            ([[0, 1], [2, 3], [4, 5]], helpers.reduce_right_iteratee0),
            [[4, 5, 2, 3], [4, 5, 2, 3, 0, 1]],
        ),
        (([1, 2, 3], add), [5, 6]),
        (([-3, -2], abs), [2]),
    ],
)
def test_reductions_right(case, expected):
    assert _.reductions_right(*case) == expected


@parametrize(
    "case,expected",
    [
        (([0, True, False, None, 1, 2, 3],), [0, False, None]),
        (([1, 2, 3, 4, 5, 6], lambda num: num % 2 == 0), [1, 3, 5]),
        (
            (
                [
                    {"name": "barney", "age": 36, "blocked": False},
                    {"name": "fred", "age": 40, "blocked": True},
                ],
                "blocked",
            ),
            [{"name": "barney", "age": 36, "blocked": False}],
        ),
        (
            (
                [
                    {"name": "barney", "age": 36, "blocked": False},
                    {"name": "fred", "age": 40, "blocked": True},
                ],
                {"age": 36},
            ),
            [{"name": "fred", "age": 40, "blocked": True}],
        ),
    ],
)
def test_reject(case, expected):
    assert _.reject(*case) == expected


@parametrize(
    "case",
    [
        [1, 2, 3, 4, 5, 6],
    ],
)
def test_sample(case):
    assert _.sample(case) in case


@parametrize("case", [[], (), ""])
def test_sample_empty_collection_returns_none(case):
    assert _.sample(case) is None


@parametrize(
    "case,expected_size",
    [
        (([1, 2, 3, 4, 5, 6], 2), 2),
        (([1, 2, 3, 4, 5, 6], 3), 3),
        (([1, 2, 3, 4, 5, 6], 4), 4),
        (([1, 2, 3], -1), 0),
        (((1, 2, 3), -2), 0),
        (([], -1), 0),
        (([1, 2, 3], 0), 0),
        (((1, 2, 3), 0), 0),
        (([], 0), 0),
        (([1, 2, 3],), 1),
        (([1, 2, 3], None), 1),
        (([],), 0),
        (([], None), 0),
        (([1, 2, 3], 5), 3),
    ],
)
def test_sample_size(case, expected_size):
    collection = case[0]
    sample_n = _.sample_size(*case)

    assert isinstance(sample_n, list)
    assert len(sample_n) == expected_size
    assert set(sample_n).issubset(collection)


@parametrize("case", [[1, 2, 3, 4, 5, 6], {"one": 1, "two": 2, "three": 3}])
def test_shuffle(case):
    shuffled = _.shuffle(case)

    assert len(shuffled) == len(case)

    if isinstance(case, dict):
        assert set(shuffled) == set(case.values())
    else:
        assert set(shuffled) == set(case)


@parametrize("case", [[1, 2, 3, 4, 5], {"1": 1, "2": 2, "3": 3}])
def test_size(case):
    assert _.size(case) == len(case)


@parametrize(
    "case,expected",
    [
        (([None, 0, "yes", False], bool), True),
        (([None, 0, "yes", False],), True),
        (
            (
                [
                    {"name": "apple", "organic": False, "type": "fruit"},
                    {"name": "carrot", "organic": True, "type": "vegetable"},
                ],
                "organic",
            ),
            True,
        ),
        (
            (
                [
                    {"name": "apple", "organic": False, "type": "fruit"},
                    {"name": "carrot", "organic": True, "type": "vegetable"},
                ],
                {"type": "meat"},
            ),
            False,
        ),
    ],
)
def test_some(case, expected):
    assert _.some(*case) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3], math.sin), [3, 1, 2]),
        (
            (
                [
                    {"name": "barney", "age": 36},
                    {"name": "fred", "age": 40},
                    {"name": "barney", "age": 26},
                    {"name": "fred", "age": 30},
                ],
                "age",
            ),
            [
                {"name": "barney", "age": 26},
                {"name": "fred", "age": 30},
                {"name": "barney", "age": 36},
                {"name": "fred", "age": 40},
            ],
        ),
        (({"a": 1, "b": 2, "c": 3}, math.sin), [3, 1, 2]),
        (([1, 2, 3], math.sin, True), [2, 1, 3]),
        (
            (
                [
                    {"name": "barney", "age": 36},
                    {"name": "fred", "age": 40},
                    {"name": "barney", "age": 26},
                    {"name": "fred", "age": 30},
                ],
                "age",
                True,
            ),
            [
                {"name": "fred", "age": 40},
                {"name": "barney", "age": 36},
                {"name": "fred", "age": 30},
                {"name": "barney", "age": 26},
            ],
        ),
        (({"a": 1, "b": 2, "c": 3}, math.sin, True), [2, 1, 3]),
    ],
)
def test_sort_by(case, expected):
    assert _.sort_by(*case) == expected


def test_sort_by_none_keys_sort_like_order_by():
    items = [
        {"x": 2, "id": "two"},
        {"id": "missing"},
        {"x": None, "id": "none"},
        {"x": 1, "id": "one"},
    ]

    assert _.sort_by(items, "x") == [items[1], items[2], items[3], items[0]]
    assert _.sort_by(items, "x", reverse=True) == [items[0], items[3], items[1], items[2]]
    assert _.sort_by(items, "x") == _.order_by(items, ["x"])
    assert _.chain(items).sort_by("x").value() == _.sort_by(items, "x")


def test_sort_keys_with_non_boolean_comparison_results():
    # Like NumPy scalars, these keys return truth values that cannot be subtracted.
    class Scalar(int):
        def __lt__(self, other):
            return [True] if int(self) < int(other) else []

        def __gt__(self, other):
            return [True] if int(self) > int(other) else []

    items = [{"x": Scalar(2)}, {"x": Scalar(1), "id": 1}, {"x": Scalar(1), "id": 2}]
    assert _.sort_by(items, "x") == [items[1], items[2], items[0]]
    assert _.order_by(items, ["x"], ["desc"]) == items


def test_sort_by_calls_iteratee_once_per_value():
    calls = []

    def key(value):
        calls.append(value)
        return value["x"]

    items = [{"x": 2}, {"x": None}, {"x": 1}]

    assert _.sort_by(items, key) == [items[1], items[2], items[0]]
    assert calls == items


@parametrize(
    "case,expected",
    [
        (("cat",), ["c", "a", "t"]),
        ((b"cat",), ["c", "a", "t"]),
        (("cat",), ["c", "a", "t"]),
        (("cat", False), ["cat"]),
        ((b"cat", False), [b"cat"]),
        (("cat", False), ["cat"]),
        (({"a": 1, "b": 2, "c": 3},), [1, 2, 3]),
    ],
)
def test_to_list(case, expected):
    assert _.to_list(*case) == expected


@parametrize("mapping_type", [dict, UserDict, MappingProxyType])
def test_sample_returns_a_mapping_value(mapping_type):
    mapping = mapping_type({"a": 1, "b": 2, "c": 3})
    assert _.sample(mapping) in (1, 2, 3)
    assert _.sample(mapping_type({})) is None


@parametrize("factory", [set, iter])
def test_sample_accepts_non_sequence_collections(factory):
    assert _.sample(factory([1, 2, 3])) in (1, 2, 3)
    assert _.sample(factory([])) is None


@parametrize("mapping_type", [dict, UserDict, MappingProxyType])
def test_sample_size_returns_mapping_values(mapping_type):
    original = {"a": 1, "b": 1, "c": 2}
    mapping = mapping_type(original)
    assert sorted(_.sample_size(mapping, 3)) == [1, 1, 2]
    assert dict(mapping) == original


@parametrize("factory", [set, iter])
def test_sample_size_accepts_non_sequence_collections(factory):
    assert sorted(_.sample_size(factory([1, 2, 3]), 3)) == [1, 2, 3]


@parametrize("mapping_type", [dict, UserDict, MappingProxyType])
def test_shuffle_returns_mapping_values(mapping_type):
    original = {"a": 1, "b": 1, "c": 2}
    mapping = mapping_type(original)
    assert sorted(_.shuffle(mapping)) == [1, 1, 2]
    assert dict(mapping) == original


@parametrize("function,expected", [(_.every, False), (_.some, True)])
@parametrize(
    "predicate",
    [
        lambda value, index: value == 20 and index == 1,
        lambda value, index, collection: collection[index] == value and index == 1,
    ],
)
def test_quantifier_predicate_arguments(function, expected, predicate):
    assert function([10, 20], predicate) is expected


@parametrize("function,result", [(_.every, True), (_.some, False)])
@parametrize("factory", [dict, UserDict, MappingProxyType])
def test_quantifier_mapping_callback(function, result, factory):
    collection = factory({"first": 10, "second": 20})
    calls = []

    def predicate(value, key, original):
        assert original is collection
        calls.append((value, key))
        return result

    assert function(collection, predicate) is result
    assert calls == [(10, "first"), (20, "second")]


@parametrize("function", [_.every, _.some])
@parametrize("factory", [dict, UserDict, MappingProxyType])
@parametrize("collection,expected", [({"key": False}, False), ({0: True}, True)])
def test_quantifier_mapping_values(function, factory, collection, expected):
    assert function(factory(collection)) is expected


@parametrize("function", [_.every, _.some])
@parametrize("key", [0, ""])
def test_quantifier_falsey_property(function, key):
    assert function([{key: False}], key) is False


@parametrize("function", [_.every, _.some])
def test_quantifier_empty_matching_predicate(function):
    assert function([0], {}) is True


@parametrize("function", [_.every, _.some])
def test_quantifier_falsey_callable(function):
    class FalseyPredicate:
        def __bool__(self):
            return False

        def __call__(self, value):
            return not value

    assert function([True], FalseyPredicate()) is False


@parametrize("function,first", [(_.every, False), (_.some, True)])
def test_quantifier_short_circuits_generator(function, first):
    collection = iter([first, "not visited"])
    calls = []

    def predicate(value, index, original):
        assert original is collection
        calls.append((value, index))
        return value

    assert function(collection, predicate) is first
    assert calls == [(first, 0)]
    assert next(collection) == "not visited"


@parametrize("function,expected", [(_.every, True), (_.some, False)])
def test_quantifier_empty_collection(function, expected):
    def predicate(value):
        pytest.fail("Empty collections must not invoke the predicate")

    assert function(iter(()), predicate) is expected


@parametrize("mapping_type", [dict, UserDict, MappingProxyType])
@parametrize("orders", [None, [False]])
def test_order_by_mapping_values(mapping_type, orders):
    source = {"first": {"score": 3}, "second": {"score": 1}, "third": {"score": 2}}
    collection = mapping_type(source)
    expected = [{"score": 1}, {"score": 2}, {"score": 3}]
    if orders:
        expected.reverse()
    assert _.order_by(collection, ["score"], orders) == expected
    assert dict(collection) == source


@parametrize("factory", [dict, UserDict, MappingProxyType])
@parametrize(
    "target,offset,expected",
    [
        ("a", 0, False),
        (1, 1, False),
        (2, 1, True),
        (3, 3, False),
        (1, -1, False),
        (3, -1, True),
        (1, -10, True),
        (1, 10, False),
    ],
)
def test_includes_mapping_offset(factory, target, offset, expected):
    source = {"a": 1, "b": 2, "c": 3}
    mapping = factory(source)
    assert _.includes(mapping, target, from_index=offset) is expected
    assert dict(mapping) == {"a": 1, "b": 2, "c": 3}


@parametrize("factory", [dict, UserDict, MappingProxyType])
@parametrize("reverse", [False, True])
def test_sort_by_generic_mapping_values(factory, reverse):
    source = {"a": {"score": 3}, "b": {"score": 1}, "c": {"score": 2}}
    collection = factory(source)
    expected = [{"score": 1}, {"score": 2}, {"score": 3}]
    if reverse:
        expected.reverse()
    assert _.sort_by(collection, "score", reverse=reverse) == expected
    assert dict(collection) == source


@parametrize("factory", [dict, UserDict, MappingProxyType])
def test_group_by_mapping_values(factory):
    source = {"a": {"team": "x", "n": 1}, "b": {"team": "y", "n": 2}, "c": {"team": "x", "n": 3}}
    collection = factory(source)

    assert _.group_by(collection, "team") == {
        "x": [{"team": "x", "n": 1}, {"team": "x", "n": 3}],
        "y": [{"team": "y", "n": 2}],
    }
    assert _.group_by(collection, lambda item: item["n"] > 1) == {
        False: [{"team": "x", "n": 1}],
        True: [{"team": "y", "n": 2}, {"team": "x", "n": 3}],
    }
    assert dict(collection) == source


@parametrize("factory", [dict, UserDict, MappingProxyType])
def test_key_by_mapping_values(factory):
    source = {"a": {"id": 1, "name": "ann"}, "b": {"id": 2, "name": "bob"}}
    collection = factory(source)

    assert _.key_by(collection, "id") == {1: source["a"], 2: source["b"]}
    assert _.key_by(collection, lambda item: item["name"]) == {
        "ann": source["a"],
        "bob": source["b"],
    }
    assert dict(collection) == source


@parametrize("factory", [dict, UserDict, MappingProxyType])
def test_nest_mapping_values(factory):
    source = {
        "a": {"team": "x", "role": "dev"},
        "b": {"team": "x", "role": "ops"},
        "c": {"team": "y", "role": "dev"},
    }

    assert _.nest(factory(source), "team", "role") == {
        "x": {"dev": [source["a"]], "ops": [source["b"]]},
        "y": {"dev": [source["c"]]},
    }


def test_includes_finds_distinct_nan_values():
    assert _.includes([1.0, float("nan")], float("nan")) is True
    assert _.includes([float("nan"), 1.0], float("nan"), 1) is False
    assert _.includes({"a": float("nan")}, float("nan")) is True
    assert _.includes(deque([float("nan")]), float("nan")) is True
    assert _.includes([1.0, 2.0], float("nan")) is False


@parametrize("n,expected_len", [(0.5, 0), (1.5, 1), (2.5, 2)])
def test_sample_size_truncates_a_fractional_count(n, expected_len):
    # lodash: _.sampleSize([1, 2, 3], 2.5) returns two elements
    assert len(_.sample_size([1, 2, 3], n)) == expected_len


@parametrize(
    "collection,target,from_index,expected",
    [
        ("abcabc", "a", 3.5, True),
        ("abcabc", "c", 5.5, True),
        ([1, 2, 3, 1], 1, 1.5, True),
        ([1, 2, 3, 1], 2, 1.5, True),
        ({"a": 1, "b": 2}, 1, 0.5, True),
    ],
)
def test_includes_truncates_a_fractional_from_index(collection, target, from_index, expected):
    assert _.includes(collection, target, from_index) is expected
