from collections import defaultdict
from decimal import Decimal
import gc
from itertools import islice
import time
from unittest import mock
import weakref

import pytest

import pydash as _


parametrize = pytest.mark.parametrize


def generator_source(values):
    yield from values


@parametrize("key", ["a.b", "a[0]", "[0]", ("a", "b")])
def test_conforms_literal_keys(key):
    source = {key: lambda value: value == 1}
    assert _.conforms(source)({key: 1}) is True
    assert _.conforms_to({key: 2}, source) is False


def test_conforms_missing_literal_key():
    assert _.conforms({"a.b": lambda value: True})({"a": {"b": 1}}) is False
    obj = defaultdict(lambda: 1)
    assert _.conforms_to(obj, {"missing": lambda value: True}) is False
    assert obj == {}


def test_conforms_predicate_error_propagates():
    def predicate(value):
        raise KeyError("predicate failure")

    with pytest.raises(KeyError, match="predicate failure"):
        _.conforms_to({"a": 1}, {"a": predicate})


@parametrize("obj", [[], None])
def test_conforms_missing_index(obj):
    assert _.conforms([lambda value: True])(obj) is False


@parametrize("case,expected", [((lambda a, b: a / b, 4, 2), 2)])
def test_attempt(case, expected):
    assert _.attempt(*case) == expected


@parametrize("case,expected", [((lambda a, b: a / b, 4, 0), ZeroDivisionError)])
def test_attempt_exception(case, expected):
    assert isinstance(_.attempt(*case), expected)


@parametrize(
    "pairs,case,expected",
    [
        (
            (
                [_.matches({"b": 2}), _.constant("matches B")],
                [_.matches({"a": 1}), _.constant("matches A")],
            ),
            {"a": 1, "b": 2},
            "matches B",
        ),
        (
            ([_.matches({"b": 2}), _.constant("matches B")], [_.matches({"a": 1}), _.invert]),
            {"a": 1, "b": 3},
            {1: "a", 3: "b"},
        ),
        (
            (
                [_.matches({"a": 1}), _.constant("matches A")],
                [_.matches({"b": 2}), _.constant("matches B")],
            ),
            {"a": 1, "b": 2},
            "matches A",
        ),
    ],
)
def test_cond(pairs, case, expected):
    func = _.cond(*pairs)
    assert func(case) == expected


@parametrize(
    "case,expected",
    [
        ([_.matches({"b": 2})], ValueError),
        ([_.matches({"b": 2}), _.matches({"a": 1}), _.constant("matches B")], ValueError),
        ([1, 2], ValueError),
        ([[1, 2]], TypeError),
        ([_.matches({"b": 2}), 2], ValueError),
    ],
)
def test_cond_exception(case, expected):
    with pytest.raises(expected):
        _.cond(case)


@parametrize(
    "source,case,expected",
    [
        ({"a": lambda n: n == 0, "b": lambda n: n < 0}, {"a": 0, "b": -1}, True),
        ({"a": lambda n: n == 0, "b": lambda n: n < 0}, {"a": 1, "b": -1}, False),
        ({"a": lambda n: n == 0, "b": lambda n: n < 0}, {"a": 0, "b": 1}, False),
        ({"b": lambda n: n > 1}, {"b": 2}, True),
        ({"b": lambda n: n > 1}, {"b": 0}, False),
        ([lambda n: n == 0, lambda n: n < 1], [0, -1], True),
        ([lambda n: n == 0, lambda n: n < 1], [1, -1], False),
        ([lambda n: n == 0, lambda n: n < 1], [0, 1], False),
    ],
)
def test_conforms(source, case, expected):
    func = _.conforms(source)
    assert func(case) == expected


@parametrize(
    "source,case,expected",
    [
        ({"a": lambda n: n == 0, "b": lambda n: n < 0}, {"a": 0, "b": -1}, True),
        ({"a": lambda n: n == 0, "b": lambda n: n < 0}, {"a": 1, "b": -1}, False),
        ({"a": lambda n: n == 0, "b": lambda n: n < 0}, {"a": 0, "b": 1}, False),
        ({"b": lambda n: n > 1}, {"b": 2}, True),
        ({"b": lambda n: n > 1}, {"b": 0}, False),
        ([lambda n: n == 0, lambda n: n < 1], [0, -1], True),
        ([lambda n: n == 0, lambda n: n < 1], [1, -1], False),
        ([lambda n: n == 0, lambda n: n < 1], [0, 1], False),
    ],
)
def test_conforms_to(source, case, expected):
    assert _.conforms_to(case, source) == expected


@parametrize("case", ["foo", "bar"])
def test_constant(case):
    assert _.constant(case)() == case


@parametrize(
    "case,expected",
    [
        (([1, 10, 20]), 1),
        (([None, 10, 20]), 10),
        (([None, None, 20]), 20),
        (([None, [1, 2], [3, 4]]), [1, 2]),
        (([None, None, [3, 4]]), [3, 4]),
        (([None, None, None]), None),
    ],
)
def test_default_to_any(case, expected):
    assert _.default_to_any(*case) == expected


@parametrize(
    "case,expected",
    [(([1, 10]), 1), (([None, 10]), 10), (([[1, 2], [3, 4]]), [1, 2]), (([None, [3, 4]]), [3, 4])],
)
def test_default_to(case, expected):
    assert _.default_to(*case) == expected


@parametrize("value", [float("nan"), Decimal("NaN")])
def test_default_to_nan(value):
    assert _.default_to(value, 10) == 10
    assert _.default_to_any(value, None, 20) == 20
    assert _.default_to_any(None, value, 20) == 20


def test_default_to_all_nan_or_none_returns_last():
    nan = float("nan")
    assert _.default_to(nan, nan) is not None
    assert _.default_to_any(nan, None) is None
    assert _.default_to_any(None, None) is None


@parametrize("case,expected", [((1,), 1), ((1, 2), 1), ((), None)])
def test_identity(case, expected):
    assert _.identity(*case) == expected


@parametrize(
    "case,arg,expected",
    [
        ("name", [{"name": "fred", "age": 40}, {"name": "barney", "age": 36}], ["fred", "barney"]),
        (
            "friends.1",
            [
                {"name": "fred", "age": 40, "friends": ["barney", "betty"]},
                {"name": "barney", "age": 36, "friends": ["fred", "wilma"]},
            ],
            ["betty", "wilma"],
        ),
        (
            ["friends.1"],
            [
                {"name": "fred", "age": 40, "friends.1": "betty"},
                {"name": "barney", "age": 36, "friends.1": "wilma"},
            ],
            ["betty", "wilma"],
        ),
        (
            {"name": "fred"},
            [{"name": "fred", "age": 40}, {"name": "barney", "age": 36}],
            [True, False],
        ),
        (
            lambda obj: obj["age"],
            [{"name": "fred", "age": 40}, {"name": "barney", "age": 36}],
            [40, 36],
        ),
        (
            None,
            [{"name": "fred", "age": 40}, {"name": "barney", "age": 36}],
            [{"name": "fred", "age": 40}, {"name": "barney", "age": 36}],
        ),
        (
            ["name", "fred"],
            [{"name": "fred", "age": 40}, {"name": "barney", "age": 36}],
            [True, False],
        ),
        (1, [[0, 1], [2, 3], [4, 5]], [1, 3, 5]),
        (("a", "b.c", ["d", 0, "f"]), [{"a": 1, "b": {"c": 2}, "d": [{"f": 3}, 4]}], [[1, 2, 3]]),
        (("a",), [{"a": 1}], [[1]]),
    ],
)
def test_iteratee(case, arg, expected):
    getter = _.iteratee(case)
    assert _.map_(arg, getter) == expected


@parametrize(
    "case,arg,expected",
    [
        ({"age": 36}, {"name": "barney", "age": 36}, True),
        ({"age": 36}, {"name": "barney", "age": 40}, False),
        ({"a": {"b": 2}}, {"a": {"b": 2, "c": 3}}, True),
    ],
)
def test_matches(case, arg, expected):
    assert _.matches(case)(arg) is expected


@pytest.mark.parametrize(
    "make_predicate,make_candidate",
    [
        (_.matches, lambda values: values),
        (
            lambda source: _.matches_property("items", source),
            lambda values: {"items": values},
        ),
    ],
)
@pytest.mark.parametrize("make_source", [iter, generator_source])
def test_matches_iterator_criteria_are_reused_for_changing_candidates(
    make_predicate, make_candidate, make_source
):
    predicate = make_predicate(make_source([1, 2]))

    assert predicate(make_candidate([1, 2])) is True
    assert predicate(make_candidate([9, 9])) is False
    assert predicate(make_candidate([1])) is False
    assert predicate(make_candidate([1, 2, 3])) is True
    assert predicate(make_candidate([1, 9])) is False


@pytest.mark.parametrize(
    "make_predicate,make_candidate",
    [
        (_.matches, lambda values: values),
        (
            lambda source: _.matches_property("items", source),
            lambda values: {"items": values},
        ),
    ],
)
def test_matches_iterator_criteria_remain_lazy_and_short_circuit(make_predicate, make_candidate):
    consumed = []

    def criteria():
        consumed.append(1)
        yield 1
        raise AssertionError("the unmatched tail should not be read")

    predicate = make_predicate(criteria())

    assert consumed == []
    assert predicate(make_candidate([9])) is False
    assert predicate(make_candidate([9])) is False
    assert consumed == [1]


@pytest.mark.parametrize(
    "make_predicate,make_candidate",
    [
        (_.matches, lambda values: values),
        (
            lambda source: _.matches_property("items", source),
            lambda values: {"items": values},
        ),
    ],
)
def test_matches_filter_reuses_iterator_based_predicate(make_predicate, make_candidate):
    first = make_candidate([1, 2])
    second = make_candidate([9, 9])
    third = make_candidate([1, 2, 3])
    predicate = make_predicate(iter([1, 2]))

    result = _.filter_([first, second, third], predicate)
    assert result == [first, third]
    assert result[0] is first
    assert result[1] is third


@pytest.mark.parametrize(
    "make_predicate,make_candidate",
    [
        (_.matches, lambda values: values),
        (
            lambda source: _.matches_property("items", source),
            lambda values: {"items": values},
        ),
    ],
)
def test_matches_empty_iterator_criteria_remain_vacuous(make_predicate, make_candidate):
    predicate = make_predicate(iter([]))

    assert predicate(make_candidate([])) is True
    assert predicate(make_candidate([9])) is True


@parametrize("source", [[], {}])
def test_matches_property_empty_value_needs_a_container(source):
    predicate = _.matches_property("a.b", source)

    assert predicate({"a": {"b": []}}) is True
    assert predicate({"a": {"b": {"c": 1}}}) is True
    assert predicate({"a": {"b": None}}) is False
    assert predicate({"a": {"b": 7}}) is False
    assert predicate({"a": {}}) is False


@pytest.mark.parametrize(
    "make_predicate,make_candidate",
    [
        (_.matches, lambda values: values),
        (
            lambda source: _.matches_property("items", source),
            lambda values: {"items": values},
        ),
    ],
)
def test_matches_reiterable_criteria_still_reflect_mutation(make_predicate, make_candidate):
    source = [1, 2]
    predicate = make_predicate(source)

    assert predicate(make_candidate([1, 2])) is True

    source[0] = 9
    assert predicate(make_candidate([9, 2])) is True
    assert predicate(make_candidate([1, 2])) is False


@parametrize(
    "case,arg,expected",
    [
        (("a", 1), {"a": 1, "b": 2}, True),
        (("a", 2), {"a": 1, "b": 2}, False),
        ((1, 2), [1, 2, 3], True),
        ((1, 3), [1, 2, 3], False),
        (("missing", None), {}, False),
        (("missing", {}), {}, False),
        (("missing", []), {}, False),
        (("a", None), {"a": None}, True),
        (("a.b", None), {"a": {}}, False),
        (("a.b", None), {"a": {"b": None}}, True),
        ((["a", 0, "b"], None), {"a": [{}]}, False),
        ((["a", 0, "b"], None), {"a": [{"b": None}]}, True),
        ((2, None), [1, 2], False),
        ((1, None), [1, None], True),
    ],
)
def test_matches_property(case, arg, expected):
    assert _.matches_property(*case)(arg) is expected


def test_matches_property_iteratee_does_not_match_absent_paths():
    records = [{}, {"a": {}}, {"a": {"b": None}}, {"a": {"b": 1}}]
    assert _.filter_(records, ["a.b", None]) == [{"a": {"b": None}}]


@parametrize(
    "case,args,kwargs,key",
    [
        ((lambda a, b: a + b,), (1, 2), {}, "(1, 2){}"),
        ((lambda a, b: a + b,), (1,), {"b": 2}, "(1,){'b': 2}"),
        ((lambda a, b: a + b, lambda a, b: a * b), (1, 2), {}, 2),
        ((lambda a, b: a + b, lambda a, b: a * b), (1,), {"b": 2}, 2),
    ],
)
def test_memoize(case, args, kwargs, key):
    memoized = _.memoize(*case)
    expected = case[0](*args, **kwargs)
    assert memoized(*args, **kwargs) == expected
    assert memoized.cache
    assert memoized.cache[key] == expected


class PlainObject:
    def __init__(self, value):
        self.value = value


@parametrize(
    "call",
    [
        lambda memoized, item: memoized(item),
        lambda memoized, item: memoized(item=item),
        lambda memoized, item: memoized([item]),
    ],
    ids=["positional", "keyword", "nested"],
)
def test_memoize_distinguishes_objects_without_a_repr(call):
    memoized = _.memoize(lambda item: item[0].value if isinstance(item, list) else item.value)
    assert [call(memoized, PlainObject(value)) for value in range(100)] == list(range(100))


def test_memoize_distinguishes_iterators():
    memoized = _.memoize(list)
    assert [memoized(iter([value])) for value in range(100)] == [[value] for value in range(100)]


def test_memoize_releases_arguments_with_the_cache_entry():
    memoized = _.memoize(lambda item: item.value)
    item = PlainObject(1)
    reference = weakref.ref(item)
    assert memoized(item) == 1

    del item
    gc.collect()
    assert reference() is not None

    memoized.cache.clear()
    gc.collect()
    assert reference() is None


class FalseyResolver:
    def __bool__(self):
        return False

    def __call__(self, value):
        return value["key"]


class EmptyResolver(dict[str, object]):
    def __call__(self, value):
        return value["key"]


@parametrize("resolver_type", [FalseyResolver, EmptyResolver])
def test_memoize_falsey_resolver(resolver_type):
    resolver = resolver_type()
    assert callable(resolver) and not resolver
    calls = []

    def compute(value):
        calls.append(value)
        return value["key"]

    memoized = _.memoize(compute, resolver=resolver)
    assert memoized({"key": "shared", "ignored": 1}) == "shared"
    assert memoized(value={"key": "shared", "ignored": 2}) == "shared"
    assert len(calls) == 1
    assert memoized.cache == {"shared": "shared"}

    memoized.cache["shared"] = "prefilled"
    assert memoized({"key": "shared", "ignored": 3}) == "prefilled"
    assert len(calls) == 1


@parametrize(
    "case,args,kwargs,expected",
    [
        (("a.b",), ({"a": {"b": lambda x, y: x + y}}, 1, 2), {}, 3),
        (
            ("a.b",),
            (
                {"a": {"b": lambda x, y: x + y}},
                1,
            ),
            {"y": 2},
            3,
        ),
        (
            ("a.b", 1),
            (
                {"a": {"b": lambda x, y: x + y}},
                2,
            ),
            {},
            3,
        ),
    ],
)
def test_method(case, args, kwargs, expected):
    assert _.method(*case)(*args, **kwargs) == expected


@parametrize(
    "case,args,kwargs,expected",
    [
        (({"a": {"b": lambda x, y: x + y}},), ("a.b", 1, 2), {}, 3),
        (
            ({"a": {"b": lambda x, y: x + y}},),
            (
                "a.b",
                1,
            ),
            {"y": 2},
            3,
        ),
    ],
)
def test_method_of(case, args, kwargs, expected):
    assert _.method_of(*case)(*args, **kwargs) == expected


@parametrize("case,expected", [((), None), ((1, 2, 3), None)])
def test_noop(case, expected):
    assert _.noop(*case) == expected


@parametrize(
    "args,pos,expected",
    [
        ([11, 22, 33, 44], 0, 11),
        ([11, 22, 33, 44], -1, 44),
        ([11, 22, 33, 44], -4, 11),
        ([11, 22, 33, 44], -5, None),
        ([11, 22, 33, 44], 4, None),
        ([11, 22, 33], "1", 22),
        ([11, 22, 33], "xyz", 11),
        ([11, 22, 33], 1.45, 33),
        ([11, 22, 33], 1.51, 33),
    ],
)
def test_nth_arg(args, pos, expected):
    func = _.nth_arg(pos)
    assert func(*args) == expected


def test_now():
    present = int(time.time() * 1000)
    # Add some leeway when comparing time.
    assert (present - 1) <= _.now() <= (present + 1)


@parametrize("funcs,data,expected", [([max, min], [1, 2, 3, 4], [4, 1])])
def test_over(funcs, data, expected):
    assert _.over(funcs)(*data) == expected


@parametrize(
    "funcs,data,expected",
    [([lambda x: x is not None, bool], [1], True), ([lambda x: x is None, bool], [1], False)],
)
def test_over_every(funcs, data, expected):
    assert _.over_every(funcs)(*data) == expected


@parametrize(
    "funcs,data,expected",
    [
        ([lambda x: x is not None, bool], [1], True),
        ([lambda x: x is None, bool], [1], True),
        ([lambda x: x is False, lambda y: y == 2], [True], False),
    ],
)
def test_over_some(funcs, data, expected):
    assert _.over_some(funcs)(*data) == expected


@parametrize("make_funcs", [iter, lambda funcs: (func for func in funcs)])
def test_over_reuses_iterator_functions(make_funcs):
    func = _.over(make_funcs([max, min]))
    assert func(1, 2, 3) == [3, 1]
    assert func(4, 5) == [5, 4]


@parametrize("make_funcs", [iter, lambda funcs: (func for func in funcs)])
def test_over_every_reuses_iterator_functions(make_funcs):
    func = _.over_every(make_funcs([lambda x: x > 0, lambda x: x < 10]))
    for value, expected in [(-1, False), (5, True), (20, False)] * 2:
        assert func(value) is expected


@parametrize("make_funcs", [iter, lambda funcs: (func for func in funcs)])
def test_over_some_reuses_iterator_functions(make_funcs):
    func = _.over_some(make_funcs([lambda x: x < 0, lambda x: x > 10]))
    for value, expected in [(-1, True), (5, False), (20, True)] * 2:
        assert func(value) is expected


@parametrize("factory", [_.over, _.over_every, _.over_some])
def test_over_combinators_leave_iterators_lazy_at_construction(factory):
    produced = []

    def functions():
        produced.append(bool)
        yield bool

    factory(functions())
    assert produced == []


@parametrize("factory,value,expected", [(_.over_every, 0, False), (_.over_some, 1, True)])
def test_over_predicates_reuse_iterators_without_consuming_short_circuited_tail(
    factory, value, expected
):
    def functions():
        yield bool
        raise AssertionError("The next function should not be consumed")

    func = factory(functions())
    assert func(value) is expected
    assert func(value) is expected


def test_over_consumes_functions_once_on_first_call():
    produced = []

    def functions():
        for function in [max, min]:
            produced.append(function)
            yield function

    func = _.over(functions())
    assert produced == []
    assert func(1, 2, 3) == [3, 1]
    assert produced == [max, min]
    assert func(4, 5) == [5, 4]
    assert produced == [max, min]


@parametrize(
    "case,arg,expected",
    [
        ("name", [{"name": "fred", "age": 40}, {"name": "barney", "age": 36}], ["fred", "barney"]),
        ("name", [{"name": "fred", "age": 40}, {"name": "barney", "age": 36}], ["fred", "barney"]),
        (
            "spouse.name",
            [
                {"name": "fred", "age": 40, "spouse": {"name": "wilma"}},
                {"name": "barney", "age": 36, "spouse": {"name": "betty"}},
            ],
            ["wilma", "betty"],
        ),
    ],
)
def test_property_(case, arg, expected):
    assert _.map_(arg, _.property_(case)) == expected


@parametrize(
    "case,arg,expected",
    [
        ({"name": "fred", "age": 40}, ["name", "age"], ["fred", 40]),
    ],
)
def test_property_of(case, arg, expected):
    assert _.map_(arg, _.property_of(case)) == expected


@parametrize(
    "case,minimum,maximum",
    [
        ((), 0, 1),
        ((25,), 0, 25),
        ((5, 10), 5, 10),
    ],
)
def test_random(case, minimum, maximum):
    for _x in range(50):
        rnd = _.random(*case)
        assert isinstance(rnd, int)
        assert minimum <= rnd <= maximum


@parametrize(
    "case,floating,minimum,maximum",
    [
        ((), True, 0, 1),
        ((25,), True, 0, 25),
        ((5, 10), True, 5, 10),
        ((5.0, 10), False, 5, 10),
        ((5, 10.0), False, 5, 10),
        ((5.0, 10.0), False, 5, 10),
        ((5.0, 10.0), True, 5, 10),
        ((-1e308, 1e308), True, -1e308, 1e308),
    ],
)
def test_random_float(case, floating, minimum, maximum):
    for _x in range(50):
        rnd = _.random(*case, floating=floating)
        assert isinstance(rnd, float)
        assert minimum <= rnd <= maximum


@parametrize(
    "case,expected",
    [
        ((10,), [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]),
        ((1, 11), [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]),
        ((11, 1), [11, 10, 9, 8, 7, 6, 5, 4, 3, 2]),
        ((11, 1, -2), [11, 9, 7, 5, 3]),
        ((11, 1, 2), []),
        ((0, 30, 5), [0, 5, 10, 15, 20, 25]),
        ((0, -10, -1), [0, -1, -2, -3, -4, -5, -6, -7, -8, -9]),
        ((0,), []),
        ((), []),
    ],
)
def test_range_(case, expected):
    assert list(_.range_(*case)) == expected


@parametrize(
    "case,expected",
    [
        ((4,), [3, 2, 1, 0]),
        ((-4,), [-3, -2, -1, 0]),
        ((1, 5), [4, 3, 2, 1]),
        ((0, 20, 5), [15, 10, 5, 0]),
        ((0, -20, -5), [-15, -10, -5, -0]),
        ((0, -4, -1), [-3, -2, -1, 0]),
        ((1, 10), [9, 8, 7, 6, 5, 4, 3, 2, 1]),
        ((-1, 10), [9, 8, 7, 6, 5, 4, 3, 2, 1, 0, -1]),
        ((-1, -10), [-9, -8, -7, -6, -5, -4, -3, -2, -1]),
        ((1, 10, 2), [9, 7, 5, 3, 1]),
        ((1, 10, -2), []),
        ((-1, 10, 2), [9, 7, 5, 3, 1, -1]),
        ((-1, 10, -2), []),
        ((-1, -10, 2), []),
        ((-1, -10, -2), [-9, -7, -5, -3, -1]),
        ((10, 1), [2, 3, 4, 5, 6, 7, 8, 9, 10]),
        ((-10, 1), [0, -1, -2, -3, -4, -5, -6, -7, -8, -9, -10]),
        ((-10, -1), [-2, -3, -4, -5, -6, -7, -8, -9, -10]),
        ((10, 1, 2), []),
        ((10, 1, -2), [2, 4, 6, 8, 10]),
        ((-10, 1, 2), [0, -2, -4, -6, -8, -10]),
        ((-10, 1, -2), []),
        ((-10, -1, 2), [-2, -4, -6, -8, -10]),
        ((-10, -1, -2), []),
        ((1, 4, 0), [1, 1, 1]),
        ((0,), []),
        ((10,), [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]),
        ((1, 5), [4, 3, 2, 1]),
        ((0, 20, 5), [15, 10, 5, 0]),
        ((0, -4, -1), [-3, -2, -1, 0]),
        ((0,), []),
        ((), []),
    ],
)
def test_range_right(case, expected):
    assert list(_.range_right(*case)) == expected


@parametrize("func", [_.range_, _.range_right])
@parametrize("case", [(0, 2**53 + 1, 2**53), (0, -(2**53) - 1, -(2**53))])
def test_range_large_integer_step(func, case):
    expected = list(range(*case))
    if func is _.range_right:
        expected.reverse()

    assert list(func(*case)) == expected


@parametrize("func", [_.range_, _.range_right])
@parametrize(
    "stop",
    [2**53 + 1, 2**53 + 3, 10**400, -(2**53) - 1, -(10**400)],
    ids=["rounded-down", "rounded-up", "overflow", "negative-rounded", "negative-overflow"],
)
def test_range_large_integer_stop_is_lazy(func, stop):
    expected = range(0, stop, 1 if stop > 0 else -1)
    if func is _.range_right:
        expected = reversed(expected)

    assert list(islice(func(stop), 3)) == list(islice(expected, 3))


@parametrize(
    "case,expected",
    [
        (({"cheese": "crumpets", "stuff": lambda: "nonsense"}, "cheese"), "crumpets"),
        (({"cheese": "crumpets", "stuff": lambda: "nonsense"}, "stuff"), "nonsense"),
        (({"cheese": "crumpets", "stuff": lambda: "nonsense"}, "foo"), None),
        ((False, "foo"), None),
        ((False, "foo", "default"), "default"),
        (({"a": [{"b": {"c1": 3, "c2": lambda: 4}}]}, "a[0].b.c1"), 3),
        (({"a": [{"b": {"c1": 3, "c2": lambda: 4}}]}, "a[0].b.c2"), 4),
        (({"a": [{"b": {"c1": 3, "c2": lambda: 4}}]}, ["a", 0, "b", "c2"]), 4),
        (({"a": {"b": 2}}, "a.c", "default"), "default"),
        (({"a": {"b": 2}}, "a.c", lambda: "default"), "default"),
        (({"a.b": lambda: 1, "a": {"b": 2}}, "a.b"), 1),
        # A callable is invoked at every step of the path, as in lodash, so
        # the rest of the path is read from what it returns.
        (({"a": lambda: {"b": 1}}, "a.b"), 1),
        (({"a": lambda: {"b": lambda: 2}}, "a.b"), 2),
        (({"a": lambda: [{"b": 3}]}, ["a", 0, "b"]), 3),
        (({"a": lambda: {}}, "a.b", "default"), "default"),
        # An empty path resolves to nothing, so it gives the default rather
        # than the object itself, unless "" is a literal key.
        (({"a": 1}, [], "default"), "default"),
        (({"a": 1}, "", "default"), "default"),
        (({"": lambda: 5}, ""), 5),
    ],
)
def test_result(case, expected):
    assert _.result(*case) == expected


@parametrize(
    "case,delay_count,delay_times",
    [
        ({}, 2, [0.5, 1.0]),
        ({"attempts": 1}, 0, []),
        ({"attempts": 3, "delay": 0.5, "scale": 2.0}, 2, [0.5, 1.0]),
        ({"attempts": 5, "delay": 1.5, "scale": 2.5}, 4, [1.5, 3.75, 9.375, 23.4375]),
        ({"attempts": 5, "delay": 1.5, "max_delay": 8.0, "scale": 2.5}, 4, [1.5, 3.75, 8.0, 8.0]),
    ],
)
def test_retry(mock_sleep, case, delay_count, delay_times):
    @_.retry(**case)
    def func():
        raise KeyError()

    with pytest.raises(KeyError):
        func()

    assert delay_count == mock_sleep.call_count

    delay_calls = [mock.call(time) for time in delay_times]
    assert delay_calls == mock_sleep.call_args_list


@parametrize(
    "case,delay_count",
    [({"attempts": 3}, 0), ({"attempts": 3}, 1), ({"attempts": 3}, 2), ({"attempts": 5}, 3)],
)
def test_retry_success(mock_sleep, case, delay_count):
    counter = {True: 0}

    @_.retry(**case)
    def func():
        if counter[True] != delay_count:
            counter[True] += 1
            raise Exception()
        return True

    result = func()

    assert result is True
    assert counter[True] == delay_count
    assert delay_count == mock_sleep.call_count


@parametrize(
    "case,unexpected_delay_times",
    [
        ({"jitter": 5, "delay": 2, "scale": 1, "attempts": 5}, [2, 2, 2, 2]),
        ({"jitter": 10, "delay": 3, "scale": 1.5, "attempts": 5}, [3, 4.5, 6.75, 10.125]),
        ({"jitter": 1.0, "delay": 3, "scale": 1.5, "attempts": 5}, [3, 4.5, 6.75, 10.125]),
    ],
)
def test_retry_jitter(mock_sleep, case, unexpected_delay_times):
    @_.retry(**case)
    def func():
        raise ValueError()

    with pytest.raises(ValueError):
        func()

    unexpected_delay_calls = [mock.call(time) for time in unexpected_delay_times]

    assert len(unexpected_delay_calls) == mock_sleep.call_count
    assert unexpected_delay_calls != mock_sleep.call_args_list


@parametrize(
    "case,raise_exc,delay_count",
    [
        ({"attempts": 1, "exceptions": (RuntimeError,)}, RuntimeError, 0),
        ({"attempts": 2, "exceptions": (RuntimeError,)}, RuntimeError, 1),
        ({"attempts": 2, "exceptions": (RuntimeError,)}, Exception, 0),
    ],
)
def test_retry_exceptions(mock_sleep, case, raise_exc, delay_count):
    @_.retry(**case)
    def func():
        raise raise_exc()

    with pytest.raises(raise_exc):
        func()

    assert delay_count == mock_sleep.call_count


def test_retry_on_exception(mock_sleep):
    attempts = 5
    error_count = {True: 0}

    def on_exception(exc):
        error_count[True] += 1

    @_.retry(attempts=attempts, on_exception=on_exception)
    def func():
        raise TypeError()

    with pytest.raises(TypeError):
        func()

    assert error_count[True] == attempts


@parametrize(
    "case,delay_times",
    [
        ({"jitter": (1, 1), "delay": 2, "scale": 1, "attempts": 5}, [3, 3, 3, 3]),
        ({"jitter": (1, 1), "delay": 2, "scale": 2, "attempts": 5}, [3, 5, 9, 17]),
        ({"jitter": (1, 1), "delay": 0, "scale": 2, "attempts": 4}, [1, 1, 1]),
        (
            {"jitter": (1, 1), "delay": 2, "scale": 2, "max_delay": 6, "attempts": 5},
            [3, 5, 6, 6],
        ),
    ],
)
def test_retry_jitter_does_not_accumulate(mock_sleep, case, delay_times):
    @_.retry(**case)
    def func():
        raise ValueError()

    with pytest.raises(ValueError):
        func()

    assert [mock.call(time) for time in delay_times] == mock_sleep.call_args_list


@parametrize(
    "case,exception",
    [
        ({"attempts": 0}, ValueError),
        ({"attempts": "1"}, ValueError),
        ({"delay": -1}, ValueError),
        ({"delay": "1"}, ValueError),
        ({"max_delay": -1}, ValueError),
        ({"max_delay": "1"}, ValueError),
        ({"scale": 0}, ValueError),
        ({"scale": "1"}, ValueError),
        ({"jitter": -1}, ValueError),
        ({"jitter": "1"}, ValueError),
        ({"jitter": (1,)}, ValueError),
        ({"jitter": ("1", "2")}, ValueError),
        ({"exceptions": (1, 2)}, TypeError),
        ({"exceptions": 1}, TypeError),
        ({"exceptions": (Exception, 2)}, TypeError),
        ({"on_exception": 5}, TypeError),
    ],
)
def test_retry_invalid_args(case, exception):
    with pytest.raises(exception):
        _.retry(**case)


@parametrize("arg", ["attempts", "delay", "max_delay", "scale", "jitter"])
def test_retry_invalid_args_message(arg):
    with pytest.raises(ValueError, match=f"^{arg} must be"):
        _.retry(**{arg: -1})


@parametrize("case,expected", [(_.times(2, _.stub_list), [[], []]), (_.stub_list(), [])])
def test_stub_list(case, expected):
    assert case == expected


@parametrize("case,expected", [(_.times(2, _.stub_dict), [{}, {}]), (_.stub_dict(), {})])
def test_stub_dict(case, expected):
    assert case == expected


@parametrize("case,expected", [(_.times(2, _.stub_false), [False, False]), (_.stub_false(), False)])
def test_stub_false(case, expected):
    assert case == expected


@parametrize("case,expected", [(_.times(2, _.stub_string), ["", ""]), (_.stub_string(), "")])
def test_stub_string(case, expected):
    assert case == expected


@parametrize("case,expected", [(_.times(2, _.stub_true), [True, True]), (_.stub_true(), True)])
def test_stub_true(case, expected):
    assert case == expected


@parametrize("case,expected", [((5, lambda i: i * i), [0, 1, 4, 9, 16]), ((5,), [0, 1, 2, 3, 4])])
def test_times(case, expected):
    assert _.times(*case) == expected


@parametrize(
    "case,expected",
    [
        ("a.b.c", ["a", "b", "c"]),
        ("a[0].b.c", ["a", 0, "b", "c"]),
        ("a[0][1][2].b.c", ["a", 0, 1, 2, "b", "c"]),
        ("a[0][1][2].b.c", ["a", 0, 1, 2, "b", "c"]),
        ("a[0][-1][-2].b.c", ["a", 0, -1, -2, "b", "c"]),
        ("a..b", ["a", "", "b"]),
        (r"a\.b.c", ["a.b", "c"]),
        (r"a\\.b.c", ["a\\", "b", "c"]),
        (r"a.b\\.c", ["a", "b\\", "c"]),
        (r"a\\\.b.c", ["a\\.b", "c"]),
        (r"a\\[0].b", ["a\\", 0, "b"]),
    ],
)
def test_to_path(case, expected):
    assert _.to_path(case) == expected


def test_unique_id_setup():
    _.utilities.ID_COUNTER = 0


@parametrize("case,expected", [((), "1"), (("foo",), "foo2")])
def test_unique_id(case, expected):
    assert _.unique_id(*case) == expected


@parametrize("prefix", ["", "id_"])
@parametrize("nested_calls", [1, 2])
def test_unique_id_reentrant_prefix(monkeypatch, prefix, nested_calls):
    monkeypatch.setattr(_.utilities, "ID_COUNTER", 0)
    nested_ids = []

    class Prefix(str):
        def __format__(self, spec):
            nested_ids.extend(_.unique_id() for _index in range(nested_calls))
            return str.__format__(self, spec)

    outer_id = _.unique_id(Prefix(prefix))

    assert outer_id == f"{prefix}1"
    assert nested_ids == [str(index) for index in range(2, nested_calls + 2)]
    assert _.unique_id() == str(nested_calls + 2)


def test_cond_keyword_only_arguments():
    def matches(*, value):
        return value > 0

    def selected(*, value):
        return value * 2

    conditional = _.cond([(matches, selected)])
    assert conditional(value=3) == 6
    assert conditional(value=-1) is None


def test_cond_mixed_arguments():
    def matches(value, *, limit):
        return value > limit

    def selected(value, *, limit):
        return value - limit

    conditional = _.cond((matches, selected), (lambda *args, **kwargs: True, selected))
    assert conditional(3, limit=2) == 1
    assert conditional(1, limit=2) == -1


def test_cond_argument_named_argcount():
    def matches(*, argcount):
        return argcount > 0

    def selected(*, argcount):
        return argcount

    assert _.cond([(matches, selected)])(argcount=2) == 2


@parametrize("bound,expected", [(5, (0, 5)), (-5, (-5, 0)), (0, (0, 0))])
def test_random_single_integer_bound(bound, expected):
    with mock.patch("pydash.utilities._random.randint", return_value=0) as draw:
        assert _.random(bound) == 0
        draw.assert_called_once_with(*expected)


def test_random_single_float_bound():
    with mock.patch("pydash.utilities._random.uniform", return_value=0.5) as draw:
        assert _.random(2.5) == 0.5
        draw.assert_called_once_with(0, 2.5)


def test_random_preserves_explicit_bounds_and_defaults():
    with mock.patch("pydash.utilities._random.randint", return_value=0) as draw:
        _.random()
        draw.assert_called_with(0, 1)
        _.random(5, 1)
        draw.assert_called_with(1, 5)
        _.random(stop=5)
        draw.assert_called_with(0, 5)
        _.random(start=0, stop=0)
        draw.assert_called_with(0, 0)
        assert _.chain(5).random().value() == 0
        draw.assert_called_with(0, 5)


def test_retry_falsey_on_exception(mock_sleep):
    calls = []

    class Callback:
        def __bool__(self):
            return False

        def __call__(self, error, attempt):
            calls.append((str(error), attempt))

    @_.retry(attempts=3, delay=0, on_exception=Callback())
    def fail():
        raise ValueError("failure")

    with pytest.raises(ValueError, match="failure"):
        fail()
    assert calls == [("failure", 1), ("failure", 2), ("failure", 3)]
    assert mock_sleep.call_count == 2


@pytest.mark.parametrize("n,expected", [(2.5, [0, 1]), (0.5, []), (-1.5, [])])
def test_times_truncates_a_fractional_count(n, expected):
    # lodash: _.times(2.5) is [0, 1]
    assert _.times(n) == expected
