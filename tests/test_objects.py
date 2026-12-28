from argparse import Namespace
from collections import ChainMap, UserDict, defaultdict, namedtuple
from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass
import datetime as dt
from decimal import Decimal
from enum import IntEnum
from types import MappingProxyType, SimpleNamespace

import pytest

import pydash as _

from . import helpers


parametrize = pytest.mark.parametrize

today = dt.date.today()

SomeNamedTuple = namedtuple("SomeNamedTuple", ["a", "b"])


class BrokenSequence:
    def __init__(self, error):
        self.error = error

    def __getitem__(self, index):
        if index == 0:
            return 1
        raise self.error


class BrokenLengthHint:
    def __init__(self, error):
        self.error = error
        self.values = iter([1, 2])

    def __iter__(self):
        return self

    def __next__(self):
        return next(self.values)

    def __length_hint__(self):
        raise self.error


class NonIterable:
    def __iter__(self):
        raise TypeError("iteration is unavailable")


class Registry:
    """Supports item access but is neither a Mapping nor a Sequence."""

    def __init__(self, items):
        self.items = items

    def __getitem__(self, key):
        return self.items[key]

    def __setitem__(self, key, value):
        self.items[key] = value


def broken_generator(error):
    yield 1
    raise error


@parametrize("factory", [UserDict, ChainMap])
@parametrize("setter", [_.set_, _.set_with])
def test_set_mutable_mapping_keys(factory, setter):
    obj = factory({"keep": 1})
    assert setter(obj, "nested.value", 2) is obj
    assert dict(obj) == {"keep": 1, "nested": {"value": 2}}
    assert not hasattr(obj, "nested")


@parametrize("factory", [UserDict, ChainMap])
@parametrize("updater", [_.update, _.update_with])
def test_update_mutable_mapping_keys(factory, updater):
    obj = factory({"value": 1})
    assert updater(obj, "value", lambda value: value + 1) is obj
    assert dict(obj) == {"value": 2}
    assert not hasattr(obj, "value")


@parametrize("factory", [UserDict, ChainMap])
def test_set_mutable_mapping_integer_keys(factory):
    obj = factory()
    _.set_(obj, [0], "value")
    assert dict(obj) == {0: "value"}


@parametrize(
    "case,expected",
    [
        (({"name": "fred"}, {"employer": "slate"}), {"name": "fred", "employer": "slate"}),
        (
            ({"name": "fred"}, {"employer": "slate"}, {"employer": "medium"}),
            {"name": "fred", "employer": "medium"},
        ),
    ],
)
def test_assign(case, expected):
    assert _.assign(*case) == expected


@parametrize("func", [_.assign, _.defaults])
def test_assign_defaults_skip_none_sources(func):
    assert func({"a": 1}, None, {"b": 2}, None) == {"a": 1, "b": 2}


@parametrize(
    "case,expected",
    [
        (({"name": "fred"}, {"age": 26}, lambda obj, src: src + 1), {"name": "fred", "age": 27}),
    ],
)
def test_assign_with(case, expected):
    assert _.assign_with(*case) == expected


class MappingSource(Mapping[str, object]):
    def __init__(self, data):
        self.data = data

    def __getitem__(self, key):
        return self.data[key]

    def __iter__(self):
        return iter(self.data)

    def __len__(self):
        return len(self.data)


class NonCallableCopyMapping(MappingSource):
    copy = None


@parametrize("factory", [MappingSource, NonCallableCopyMapping])
@parametrize("method", ["assign", "assign_with"])
@parametrize("chained", [False, True])
@parametrize("empty", [False, True])
def test_assign_mapping_sources(factory, method, chained, empty):
    shared = []
    data = {} if empty else {"existing": 2, "added": shared}
    source = factory(data)
    target = {"existing": 1}
    if chained:
        result = getattr(_.chain(target), method)(source).value()
    else:
        result = getattr(_, method)(target, source)
    assert result is target
    assert result == {"existing": 1, **data}
    if not empty:
        assert result["added"] is shared
    assert dict(source) == data


@parametrize("positional", [False, True])
def test_assign_mapping_source_snapshot(positional):
    source = MappingSource({"first": 2, "second": 3})
    target = {"first": 10}
    snapshots = []

    def customizer(old, new, key, obj, snapshot):
        assert obj is target
        assert snapshot is not source
        snapshots.append(dict(snapshot))
        source.data["later"] = 4
        return (old or 0) + new

    if positional:
        result = _.assign_with(target, source, customizer)
    else:
        result = _.assign_with(target, source, customizer=customizer)
    assert result is target
    assert target == {"first": 12, "second": 3}
    assert snapshots == [{"first": 2, "second": 3}] * 2


@parametrize("factory", [dict, UserDict, ChainMap])
def test_assign_preserves_source_copy_hook(factory):
    source = factory({"value": []})
    snapshots = []

    def customizer(old, new, key, obj, snapshot):
        snapshots.append(snapshot)

    result = _.assign_with({}, source, customizer=customizer)
    assert type(snapshots[0]) is type(source)
    assert snapshots[0] is not source
    assert result["value"] is source["value"]


class Customizer:
    def __init__(self, callback):
        self.callback = callback
        self.calls = []

    def __call__(self, *args):
        self.calls.append(args)
        return self.callback(*args)


class FalseBoolCustomizer(Customizer):
    def __bool__(self):
        return False


class EmptyCustomizer(Customizer):
    def __len__(self):
        return 0


class NoTruthCustomizer(Customizer):
    def __bool__(self):
        raise AssertionError("customizer truth value must not be inspected")


CUSTOMIZERS = [FalseBoolCustomizer, EmptyCustomizer, NoTruthCustomizer]


@parametrize("factory", CUSTOMIZERS)
@parametrize("positional", [False, True])
@parametrize("use_default", [False, True])
def test_assign_with_calls_supplied_customizer(factory, positional, use_default):
    customizer = factory(lambda old, new, *_: None if use_default else old + new)
    target = {"a": 5}
    source = {"a": 10}
    if positional:
        result = _.assign_with(target, source, customizer)
    else:
        result = _.assign_with(target, source, customizer=customizer)
    assert result is target
    assert result == {"a": 10 if use_default else 15}
    assert len(customizer.calls) == 1
    old, new, key, obj, src = customizer.calls[0]
    assert (old, new, key) == (5, 10, "a")
    assert obj is target
    assert src == source


@parametrize("factory", CUSTOMIZERS)
@parametrize("helper", [_.set_with, _.update_with])
def test_path_helpers_call_supplied_customizer(factory, helper):
    customizer = factory(lambda *_: {})
    target = {}
    value = 7 if helper is _.set_with else lambda old: (old or 0) + 7
    result = helper(target, "[0][1][2]", value, customizer=customizer)
    assert result is target
    assert result == {0: {1: {2: 7}}}
    assert len(customizer.calls) == 2
    assert customizer.calls[0] == (None, 0, target)
    assert customizer.calls[1] == (None, 1, target[0])


@parametrize("name", ["assign", "assign_with"])
@parametrize("chained", [False, True])
@parametrize("populated", [False, True])
def test_assignment_accepts_no_sources(name, chained, populated):
    nested = {"keep": [1, 2]}
    target = {"nested": nested} if populated else {}
    if chained:
        result = getattr(_.chain(target), name)().value()
    else:
        result = getattr(_, name)(target)
    assert result is target
    assert target == ({"nested": {"keep": [1, 2]}} if populated else {})
    if populated:
        assert target["nested"] is nested


def test_explicit_none_customizer_accepts_no_sources():
    target = {"a": 1}
    assert _.assign_with(target, customizer=None) is target


@parametrize("positional", [False, True])
def test_no_source_does_not_call_customizer(positional):
    calls = []

    def customizer(value):
        calls.append(value)

    target = {"a": 1}
    if positional:
        result = _.assign_with(target, customizer)
    else:
        result = _.assign_with(target, customizer=customizer)
    assert result is target
    assert calls == []


@parametrize(
    "case,expected",
    [
        (({"name": "fred", "greet": lambda: "Hello, world!"},), ["greet"]),
        ((["fred", lambda: "Hello, world!"],), [1]),
    ],
)
def test_callables(case, expected):
    assert _.callables(*case) == expected


@parametrize(
    "case",
    [
        {"a": {"d": 1}, "b": {"c": 2}},
        [{"a": {"d": 1}, "b": {"c": 2}}],
    ],
)
def test_clone(case):
    result = _.clone(case)

    assert result is not case

    for key, value in _.helpers.iterator(result):
        assert value is case[key]


@parametrize(
    "case,iteratee,expected",
    [
        ({"a": {"d": 1}, "b": {"c": 2}}, lambda v: v, {"a": {"d": 1}, "b": {"c": 2}}),
        (
            {"a": 1, "b": 2, "c": {"d": 3}},
            lambda v, k: v + 2 if isinstance(v, int) and k else None,
            {"a": 3, "b": 4, "c": {"d": 3}},
        ),
    ],
)
def test_clone_with(case, iteratee, expected):
    result = _.clone_with(case, iteratee)

    assert result == expected


@parametrize(
    "case",
    [
        {"a": {"d": 1}, "b": {"c": 2}},
        {"a": {"d": 1}, "b": {"c": 2}},
        [{"a": {"d": 1}, "b": {"c": 2}}],
    ],
)
def test_clone_deep(case):
    result = _.clone_deep(case)

    assert result is not case

    for key, value in _.helpers.iterator(result):
        assert value is not case[key]


@parametrize(
    "case,iteratee,expected",
    [
        ({"a": {"d": 1}, "b": {"c": 2}}, lambda v: v, {"a": {"d": 1}, "b": {"c": 2}}),
        (
            {"a": 1, "b": 2, "c": {"d": 3}},
            lambda v, k: v + 2 if isinstance(v, int) and k else None,
            {"a": 3, "b": 4, "c": {"d": 5}},
        ),
        (["a"], lambda a: None, ["a"]),
        ("a", lambda a: None, "a"),
    ],
)
def test_clone_deep_with(case, iteratee, expected):
    result = _.clone_deep_with(case, iteratee)

    assert result == expected


def test_deep_customizer_receives_original_mapping():
    invoice = {"amount": 5, "multiplier": 2}
    source = {"invoice": invoice}

    def customizer(value, key, obj):
        if key == "amount":
            assert obj is invoice
            return value * obj["multiplier"]
        return None

    result = _.clone_deep_with(source, customizer)
    assert result == {"invoice": {"amount": 10, "multiplier": 2}}
    assert source == {"invoice": {"amount": 5, "multiplier": 2}}


def test_deep_customizer_receives_original_list():
    numbers = [5, 2]
    source = {"numbers": numbers}

    def customizer(value, key, obj):
        if key == 0:
            assert obj is numbers
            return value * obj[1]
        return None

    assert _.clone_deep_with(source, customizer) == {"numbers": [10, 2]}
    assert source == {"numbers": [5, 2]}


def multiply_numbers(value, *_):
    return value * 10 if isinstance(value, int) else None


@parametrize(
    "source,expected",
    [
        ({"outer": {"count": 1}}, {"outer": {"count": 10}}),
        ([[1], {"count": 2}], [[10], {"count": 20}]),
        ({"items": [1, {"count": 2}]}, {"items": [10, {"count": 20}]}),
    ],
)
def test_deep_customization_does_not_mutate_source(source, expected):
    before = deepcopy(source)
    result = _.clone_deep_with(source, multiply_numbers)
    assert source == before
    assert result == expected
    assert result is not source
    for key, value in _.helpers.iterator(source):
        assert result[key] is not value


def test_default_customizer_preserves_isolation():
    source = {"outer": {"items": []}}
    result = _.clone_deep_with(source, lambda *_: None)
    result["outer"]["items"].append("new")
    assert source == {"outer": {"items": []}}
    assert result == {"outer": {"items": ["new"]}}


@parametrize("source", [(1, 2), SomeNamedTuple(1, 2), {"items": (1, 2)}])
def test_default_deep_customizer_accepts_immutable_sequences(source):
    result = _.clone_deep_with(source, lambda *_: None)

    assert result == source
    assert type(result) is type(source)


@parametrize("named", [False, True])
def test_deep_customizer_updates_mutable_children_inside_tuples(named):
    child = {"count": 1}
    source = SomeNamedTuple(child, "tag") if named else (child, "tag")

    result = _.clone_deep_with(source, multiply_numbers)

    assert type(result) is type(source)
    assert result == ({"count": 10}, "tag")
    assert result[0] is not child
    assert source == ({"count": 1}, "tag")


@parametrize("customizer,expected", [(lambda *_: None, [1]), (multiply_numbers, [10])])
def test_deep_customizer_preserves_frozen_parent_attributes(customizer, expected):
    @dataclass(frozen=True)
    class Config:
        entries: list  # type: ignore

    source = Config([1])

    result = _.clone_deep_with(source, customizer)

    assert isinstance(result, Config)
    assert result is not source
    assert result.entries is not source.entries
    assert result.entries == expected
    assert source.entries == [1]


def test_default_deep_customizer_preserves_tuple_list_cycles():
    child = []
    source = (child,)
    child.append(source)

    result = _.clone_deep_with(source, lambda *_: None)

    assert isinstance(result, tuple)
    assert result is not source
    assert result[0] is not child
    assert result[0][0] is result
    assert child[0] is source


def test_customizer_observes_original_values():
    child = {"count": 1}
    source = {"child": child}
    seen = []

    def customizer(value, *_):
        if isinstance(value, dict):
            seen.append(value)
        return multiply_numbers(value)

    result = _.clone_deep_with(source, customizer)
    assert len(seen) == 2
    assert seen[0] is source
    assert seen[1] is child
    assert child == {"count": 1}
    assert result == {"child": {"count": 10}}


def test_shared_children_stay_shared_in_the_clone():
    shared = {"count": 1}
    source = {"first": shared, "second": shared}
    result = _.clone_deep_with(source, multiply_numbers)
    assert source == {"first": {"count": 1}, "second": {"count": 1}}
    assert result["first"] == {"count": 10}
    assert result["first"] is result["second"]
    assert result["first"] is not shared


@parametrize("kind", [dict, list])
def test_self_references_stay_inside_the_clone(kind):
    source = kind()
    if kind is dict:
        source["self"] = source
        key = "self"
    else:
        source.append(source)
        key = 0
    result = _.clone_deep_with(source, lambda *_: None)
    assert result is not source
    assert result[key] is result
    assert source[key] is source


def test_mutual_references_stay_inside_the_clone():
    source = {"items": []}
    source["items"].append(source)
    result = _.clone_deep_with(source, lambda *_: None)
    assert result["items"][0] is result
    assert result["items"] is not source["items"]
    assert source["items"][0] is source


def test_customizer_failure_does_not_partially_modify_the_source():
    source = {"outer": {"first": 1, "second": 2}}

    def customizer(value, key, *_):
        if key == "second":
            raise ValueError("customization failed")
        return multiply_numbers(value)

    with pytest.raises(ValueError, match="customization failed"):
        _.clone_deep_with(source, customizer)
    assert source == {"outer": {"first": 1, "second": 2}}


def test_deepcopied_dictionary_keys_remain_cloned():
    key = object()
    source = {key: {"count": 1}}
    result = _.clone_deep_with(source, multiply_numbers)
    assert len(result) == 1
    cloned_key = next(iter(result))
    assert cloned_key is not key
    assert result[cloned_key] == {"count": 10}
    assert source[key] == {"count": 1}


@parametrize("replacement", [False, 0, "", [], {}])
def test_explicit_root_override_is_returned_unchanged(replacement):
    source = {"items": [1]}
    result = _.clone_deep_with(source, lambda *_: replacement)
    assert result is replacement
    assert source == {"items": [1]}


def test_explicit_nested_override_is_not_recursively_cloned():
    source = {"branch": {"count": 1}}
    replacement = {"count": 2}
    result = _.clone_deep_with(source, lambda value, key: replacement if key == "branch" else None)
    assert result["branch"] is replacement
    assert source == {"branch": {"count": 1}}


@parametrize(
    "case,expected",
    [
        (
            ({"name": "barney"}, {"name": "fred", "employer": "slate"}),
            {"name": "barney", "employer": "slate"},
        ),
    ],
)
def test_defaults(case, expected):
    assert _.defaults(*case) == expected


@parametrize(
    "case,expected",
    [
        (
            ({"user": {"name": "barney"}}, {"user": {"name": "fred", "age": 36}}),
            {"user": {"name": "barney", "age": 36}},
        ),
        (({}, {"a": {"b": ["c"]}}, {"a": {"b": ["d"]}}), {"a": {"b": ["c"]}}),
        (
            ({"a": {"b": [{"d": "e"}]}}, {"a": {"b": [{"d": "f"}]}}, {"a": {"b": [{"g": "h"}]}}),
            {"a": {"b": [{"d": "e", "g": "h"}]}},
        ),
        (
            (
                {"a": {"b": [{"d": "e"}]}},
                {"a": {"b": [{"d": "f"}, {"g": "h"}]}},
                {"a": {"b": [{"i": "j"}]}},
            ),
            {"a": {"b": [{"d": "e", "i": "j"}]}},
        ),
        (
            (
                {"a": {"b": [{"d": "e"}, {"x": "y"}]}},
                {"a": {"b": [{"d": "f"}, {"g": "h"}]}},
                {"a": {"b": [{"i": "j"}]}},
            ),
            {"a": {"b": [{"d": "e", "i": "j"}, {"x": "y", "g": "h"}]}},
        ),
    ],
)
def test_defaults_deep(case, expected):
    assert _.defaults_deep(*case) == expected


@parametrize(
    "case,expected",
    [
        ([1, 2, 3], {0: 1, 1: 2, 2: 3}),
        ({0: 1, 1: 2, 2: 3}, {0: 1, 1: 2, 2: 3}),
    ],
)
def test_to_dict(case, expected):
    assert _.to_dict(case) == expected


@parametrize(
    "case,expected",
    [
        ({"a": 1, "b": 2, "c": 3}, [1, 2, 3]),
        ([1, 2, 3], [1, 2, 3]),
        ((1, 2), [1, 2]),
        (1, [1]),
    ],
)
def test_to_list(case, expected):
    result = _.to_list(case)
    assert result == expected
    assert isinstance(result, list)


@parametrize("mapping_type", [dict, UserDict, MappingProxyType, ChainMap])
@parametrize("chained", [False, True])
def test_to_list_mapping_values(mapping_type, chained):
    first, second = object(), object()
    source = mapping_type({"first": first, "second": second})

    result = _.chain(source).to_list().value() if chained else _.to_list(source)

    assert result == [first, second]
    result.clear()
    assert list(source.items()) == [("first", first), ("second", second)]


@pytest.mark.parametrize("factory", [broken_generator, BrokenSequence])
@pytest.mark.parametrize("chained", [False, True])
def test_to_list_propagates_errors_after_obtaining_iterator(factory, chained):
    error = TypeError("item computation failed")
    source = factory(error)

    with pytest.raises(TypeError) as caught:
        if chained:
            _.chain(source).to_list().value()
        else:
            _.to_list(source)

    assert caught.value is error


@pytest.mark.parametrize("chained", [False, True])
def test_to_list_ignores_typeerror_in_optional_length_hint(chained):
    error = TypeError("length hint is unavailable")
    source = BrokenLengthHint(error)
    result = _.chain(source).to_list().value() if chained else _.to_list(source)

    assert result == list(BrokenLengthHint(error)) == [1, 2]


@pytest.mark.parametrize("source", [None, 42, object(), NonIterable()])
@pytest.mark.parametrize("chained", [False, True])
def test_to_list_still_wraps_noniterable_values(source, chained):
    result = _.chain(source).to_list().value() if chained else _.to_list(source)

    assert len(result) == 1
    assert result[0] is source


@parametrize(
    "case,expected",
    [
        ({"a": 1, "b": 2, "c": 3}, {1: "a", 2: "b", 3: "c"}),
        ([1, 2, 3], {1: 0, 2: 1, 3: 2}),
    ],
)
def test_invert(case, expected):
    assert _.invert(case) == expected


@parametrize(
    "case,expected",
    [
        (([1, 2, 3],), {1: [0], 2: [1], 3: [2]}),
        (
            ({"first": "fred", "second": "barney", "third": "fred"},),
            {"fred": ["first", "third"], "barney": ["second"]},
        ),
        (({"a": 1, "b": 2}, lambda val: val * 2), {2: ["a"], 4: ["b"]}),
    ],
)
def test_invert_by(case, expected):
    result = _.invert_by(*case)
    for key in result:
        assert set(result[key]) == set(expected[key])


@parametrize(
    "case,expected",
    [
        (({"a": 1, "b": 2}, "get", "a"), 1),
        (({"a": {"b": {"c": [1, 2, 3, 3]}}}, "a.b.c.count", 3), 2),
        (({}, "count"), None),
    ],
)
def test_invoke(case, expected):
    assert _.invoke(*case) == expected


@parametrize(
    "case",
    [
        ({}, "__globals__"),
        ({}, "__builtins__"),
        ({}, "__class__"),
        ({}, "a.__globals__.b"),
        ({}, "a.__builtins__.b"),
        ({}, "a.__class__.b"),
        ({}, "ag_code"),
        ({}, "ag_frame"),
        ({}, "cr_code"),
        ({}, "cr_frame"),
        ({}, "gi_code"),
        ({}, "gi_frame"),
        ({}, "tb_frame"),
        ({}, "tb_next"),
        ({}, "f_globals"),
        ({}, "f_locals"),
        ({}, "f_builtins"),
        ({}, "f_back"),
        ({}, "f_code"),
        ({}, "a.ag_code"),
        ({}, "a.ag_frame"),
        ({}, "a.cr_code"),
        ({}, "a.cr_frame"),
        ({}, "a.gi_code"),
        ({}, "a.gi_frame"),
        ({}, "a.tb_frame"),
        ({}, "a.tb_next"),
        ({}, "a.f_globals"),
        ({}, "a.f_locals"),
        ({}, "a.f_builtins"),
        ({}, "a.f_back"),
        ({}, "a.f_code"),
        ([], "__globals__"),
        ([], "__builtins__"),
        ([], "__class__"),
        ([], "a.__globals__.b"),
        ([], "a.__builtins__.b"),
        ([], "a.__class__.b"),
        ([], "ag_code"),
        ([], "ag_frame"),
        ([], "cr_code"),
        ([], "cr_frame"),
        ([], "gi_code"),
        ([], "gi_frame"),
        ([], "tb_frame"),
        ([], "tb_next"),
        ([], "f_globals"),
        ([], "f_locals"),
        ([], "f_builtins"),
        ([], "f_back"),
        ([], "f_code"),
        ([], "a.ag_code"),
        ([], "a.ag_frame"),
        ([], "a.cr_code"),
        ([], "a.cr_frame"),
        ([], "a.gi_code"),
        ([], "a.gi_frame"),
        ([], "a.tb_frame"),
        ([], "a.tb_next"),
        ([], "a.f_globals"),
        ([], "a.f_locals"),
        ([], "a.f_builtins"),
        ([], "a.f_back"),
        ([], "a.f_code"),
    ],
)
def test_invoke__raises_for_objects_when_path_restricted(case):
    with pytest.raises(KeyError, match="access to restricted key"):
        _.invoke(*case)


@parametrize(
    "case,expected",
    [
        # NOTE: The expected is a list of values but find_key returns only a single
        # value. However, since dicts do not have an order, it's unknown what the
        # "first" returned value will be.
        (
            (
                {
                    "barney": {"age": 36, "blocked": False},
                    "fred": {"age": 40, "blocked": True},
                    "pebbles": {"age": 1, "blocked": False},
                },
                lambda obj: obj["age"] < 40,
            ),
            ["pebbles", "barney"],
        ),
        (
            (
                {
                    "barney": {"age": 36, "blocked": False},
                    "fred": {"age": 40, "blocked": True},
                    "pebbles": {"age": 1, "blocked": False},
                },
            ),
            ["barney", "fred", "pebbles"],
        ),
        (([1, 2, 3],), [0]),
    ],
)
def test_find_key(case, expected):
    assert _.find_key(*case) in expected


@parametrize(
    "case,expected",
    [
        # NOTE: The expected is a list of values but find_last_key returns only a
        # single value. However, since dicts do not have an order, it's unknown
        # what the "first" returned value will be.
        (
            (
                {
                    "barney": {"age": 36, "blocked": False},
                    "fred": {"age": 40, "blocked": True},
                    "pebbles": {"age": 1, "blocked": False},
                },
                lambda obj: obj["age"] < 40,
            ),
            ["pebbles", "barney"],
        ),
        (
            (
                {
                    "barney": {"age": 36, "blocked": False},
                    "fred": {"age": 40, "blocked": True},
                    "pebbles": {"age": 1, "blocked": False},
                },
            ),
            ["barney", "fred", "pebbles"],
        ),
        (([1, 2, 3],), [2]),
    ],
)
def test_find_last_key(case, expected):
    assert _.find_last_key(*case) in expected


@parametrize(
    "make_collection, keys",
    [
        (list, [2, 1]),
        (iter, [2, 1]),
        (lambda values: dict(zip("abc", values)), ["c", "b"]),
    ],
)
def test_find_last_key_calls_predicate_in_reverse_until_match(make_collection, keys):
    collection = make_collection(["skip", "match", "try"])
    seen = []

    def predicate(value, key, original):
        assert original is collection
        assert value != "skip"
        seen.append(key)
        return value == "match"

    assert _.find_last_key(collection, predicate) == keys[-1]
    assert seen == keys


def test_find_last_key_checks_all_items_in_reverse_when_no_match():
    seen = []

    def predicate(value):
        seen.append(value)
        return False

    assert _.find_last_key([1, 2, 3], predicate) is None
    assert seen == [3, 2, 1]


@parametrize(
    "case,expected",
    [
        (
            ({"name": "fred", "employer": "slate"}, helpers.for_in_iteratee0),
            ({"name": "fredfred", "employer": "slateslate"},),
        ),
        (
            ({"name": "fred", "employer": "slate"}, helpers.for_in_iteratee1),
            ({"name": "fredfred", "employer": "slate"}, {"name": "fred", "employer": "slateslate"}),
        ),
        (([1, 2, 3], helpers.for_in_iteratee2), ([False, True, 3],)),
    ],
)
def test_for_in(case, expected):
    assert _.for_in(*case) in expected


@parametrize(
    "case,expected",
    [
        (
            ({"name": "fred", "employer": "slate"}, helpers.for_in_iteratee0),
            ({"name": "fredfred", "employer": "slateslate"},),
        ),
        (
            ({"name": "fred", "employer": "slate"}, helpers.for_in_iteratee1),
            ({"name": "fredfred", "employer": "slate"}, {"name": "fred", "employer": "slateslate"}),
        ),
        (([1, 2, 3], helpers.for_in_iteratee2), ([1, True, "index:2"],)),
    ],
)
def test_for_in_right(case, expected):
    assert _.for_in_right(*case) in expected


@parametrize(
    "case,expected",
    [
        (({"one": {"two": {"three": 4}}}, "one.two"), {"three": 4}),
        (({"one": {"two": {"three": 4}}}, "one.two.three"), 4),
        (({"one": {"two": {"three": 4}}}, ["one", "two"]), {"three": 4}),
        (({"one": {"two": {"three": 4}}}, ["one", "two", "three"]), 4),
        (({"one": {"two": {"three": 4}}}, "one.four"), None),
        (({"one": {"two": {"three": 4}}}, "one.four.three", []), []),
        (({"one": {"two": {"three": 4}}}, "one.four.0.a", [{"a": 1}]), [{"a": 1}]),
        (({"one": {"two": {"three": [{"a": 1}]}}}, "one.four.three.0.a", []), []),
        (({"one": {"two": {"three": 4}}}, "one.four.three"), None),
        (({"one": {"two": {"three": [{"a": 1}]}}}, "one.four.three.0.a"), None),
        (({"one": {"two": {"three": 4}}}, "one.four.three", 2), 2),
        (({"one": {"two": {"three": [{"a": 1}]}}}, "one.four.three.0.a", 2), 2),
        (({"one": {"two": {"three": 4}}}, "one.four.three", {"test": "value"}), {"test": "value"}),
        (
            ({"one": {"two": {"three": [{"a": 1}]}}}, "one.four.three.0.a", {"test": "value"}),
            {"test": "value"},
        ),
        (({"one": {"two": {"three": 4}}}, "one.four.three", "haha"), "haha"),
        (({"one": {"two": {"three": [{"a": 1}]}}}, "one.four.three.0.a", "haha"), "haha"),
        (({"one": {"two": {"three": 4}}}, "five"), None),
        (({"one": ["two", {"three": [4, 5]}]}, ["one", 1, "three", 1]), 5),
        (({"one": ["two", {"three": [4, 5]}]}, "one.[1].three.[1]"), 5),
        (({"one": ["two", {"three": [4, 5]}]}, "one.1.three.1"), 5),
        ((["one", {"two": {"three": [4, 5]}}], "[1].two.three.[0]"), 4),
        ((["one", {"two": {"three": [4, [{"four": [5]}]]}}], "[1].two.three[1][0].four[0]"), 5),
        ((["one", {"two": {"three": [4, [{"four": [5]}], 6]}}], "[1].two.three[-2][0].four[0]"), 5),
        ((range(50), "[42]"), 42),
        ((range(50), "[-1]"), 49),
        (([[[[[[[[[[42]]]]]]]]]], "[0][0][0][0][0][0][0][0][0][0]"), 42),
        (([range(50)], "[0][42]"), 42),
        (({"a": [{"b": range(50)}]}, "a[0].b[42]"), 42),
        (
            ({"lev.el1": {"lev\\el2": {"level3": ["value"]}}}, "lev\\.el1.lev\\\\el2.level3.[0]"),
            "value",
        ),
        (({"lev\\": {"el": "value"}}, r"lev\\.el"), "value"),
        (({"one": ["hello", "there"]}, "one.bad.hello", []), []),
        (({"one": ["hello", None]}, "one.1.hello"), None),
        ((SomeNamedTuple(1, 2), "a"), 1),
        ((SomeNamedTuple(1, 2), 0), 1),
        ((SomeNamedTuple({"c": {"d": 1}}, 2), "a.c.d"), 1),
        (({}, "update"), None),
        (([], "extend"), None),
        (({(1,): {(2,): 3}}, (1,)), {(2,): 3}),
        (({(1,): {(2,): 3}}, [(1,), (2,)]), 3),
        (({object: 1}, object), 1),
        (({object: {object: 1}}, [object, object]), 1),
        (({1: {"name": "John Doe"}}, "1.name"), "John Doe"),
        (({"a": {"": {"b": 1}}}, "a..b"), 1),
        ((helpers.Object(), "[0].field"), None),
    ],
)
def test_get(case, expected):
    assert _.get(*case) == expected


def test_get__should_not_populate_defaultdict():
    data = defaultdict(list)
    _.get(data, "a")
    assert data == {}


@parametrize(
    "obj,path",
    [
        (helpers.Object(), "__init__.__globals__"),
        (SomeNamedTuple(1, 2), "__globals__"),
        (helpers.Object(subobj=helpers.Object()), "subobj.__builtins__"),
        (helpers.Object(subobj=helpers.Object()), "__builtins__"),
        (helpers.Object(), "__class__"),
        (helpers.Object(), "__name__"),
        (helpers.Object(subobj=helpers.Object()), "subobj.__dict__"),
        (helpers.Object(), "__len__"),
        (helpers.Object(), "ag_code"),
        (helpers.Object(), "ag_frame"),
        (helpers.Object(), "cr_code"),
        (helpers.Object(), "cr_frame"),
        (helpers.Object(), "gi_code"),
        (helpers.Object(), "gi_frame"),
        (helpers.Object(), "tb_frame"),
        (helpers.Object(), "tb_next"),
        (helpers.Object(), "f_globals"),
        (helpers.Object(), "f_locals"),
        (helpers.Object(), "f_builtins"),
        (helpers.Object(), "f_back"),
        (helpers.Object(), "f_code"),
    ],
)
def test_get__raises_for_objects_when_path_restricted(obj, path):
    with pytest.raises(KeyError, match="access to restricted key"):
        _.get(obj, path)


@parametrize(
    "obj,path",
    [
        ({}, "__globals__"),
        ({}, "__builtins__"),
        ({}, "__class__"),
        ({}, "ag_code"),
        ({}, "ag_frame"),
        ({}, "cr_code"),
        ({}, "cr_frame"),
        ({}, "gi_code"),
        ({}, "gi_frame"),
        ({}, "tb_frame"),
        ({}, "tb_next"),
        ({}, "f_globals"),
        ({}, "f_locals"),
        ({}, "f_builtins"),
        ({}, "f_back"),
        ({}, "f_code"),
        ([], "__globals__"),
        ([], "__builtins__"),
        ([], "__class__"),
        ([], "ag_code"),
        ([], "ag_frame"),
        ([], "cr_code"),
        ([], "cr_frame"),
        ([], "gi_code"),
        ([], "gi_frame"),
        ([], "tb_frame"),
        ([], "tb_next"),
        ([], "f_globals"),
        ([], "f_locals"),
        ([], "f_builtins"),
        ([], "f_back"),
        ([], "f_code"),
    ],
)
def test_get__does_not_raise_for_dict_or_list_when_path_restricted(obj, path):
    assert _.get(obj, path) is None


@parametrize(
    "obj,path",
    [
        (helpers.Object(), "_name"),
        (helpers.Object(), "foo._dict"),
        (helpers.Object(), "_len"),
    ],
)
def test_get__does_not_raise_for_objects_when_path_is_unrestricted(obj, path):
    assert _.get(obj, path) is None


@parametrize(
    "case,expected",
    [
        (({"a": 1, "b": 2, "c": 3}, "b"), True),
        (([1, 2, 3], 0), True),
        (([1, 2, 3], 1), True),
        (([1, 2, 3], 3), False),
        (({"a": 1, "b": 2, "c": 3}, "b"), True),
        (([1, 2, 3], 0), True),
        (([1, 2, 3], 1), True),
        (([1, 2, 3], 3), False),
        (({"one": {"two": {"three": 4}}}, "one.two"), True),
        (({"one": {"two": {"three": 4}}}, "one.two.three"), True),
        (({"one": {"two": {"three": 4}}}, ["one", "two"]), True),
        (({"one": {"two": {"three": 4}}}, ["one", "two", "three"]), True),
        (({"one": {"two": {"three": 4}}}, "one.four"), False),
        (({"one": {"two": {"three": 4}}}, "five"), False),
        (({"one": {"two": {"three": 4}}}, "one.four.three"), False),
        (({"one": {"two": {"three": [{"a": 1}]}}}, "one.four.three.0.a"), False),
        (({"one": ["two", {"three": [4, 5]}]}, ["one", 1, "three", 1]), True),
        (({"one": ["two", {"three": [4, 5]}]}, "one.[1].three.[1]"), True),
        (({"one": ["two", {"three": [4, 5]}]}, "one.1.three.1"), True),
        ((["one", {"two": {"three": [4, 5]}}], "[1].two.three.[0]"), True),
        (({"lev.el1": {r"lev\el2": {"level3": ["value"]}}}, r"lev\.el1.lev\\el2.level3.[0]"), True),
    ],
)
def test_has(case, expected):
    assert _.has(*case) == expected


def test_has__should_not_populate_defaultdict():
    data = defaultdict(list)
    _.has(data, "a")
    assert data == {}


@parametrize("case,expected", [({"a": 1, "b": 2, "c": 3}, ["a", "b", "c"]), ([1, 2, 3], [0, 1, 2])])
def test_keys(case, expected):
    assert set(_.keys(case)) == set(expected)


@parametrize(
    "case,expected",
    [
        (({"a": 1, "b": 2, "c": 3}, lambda num: num * 3), {"a": 3, "b": 6, "c": 9}),
        (
            (
                {"fred": {"name": "fred", "age": 40}, "pebbles": {"name": "pebbles", "age": 1}},
                "age",
            ),
            {"fred": 40, "pebbles": 1},
        ),
        (({"name": " fred ", "a": "banana"}, str.strip), {"name": "fred", "a": "banana"}),
    ],
)
def test_map_values(case, expected):
    assert _.map_values(*case) == expected


@parametrize(
    "case,expected",
    [
        (
            (
                {
                    "level1": {
                        "value": "value 1",
                        "level2": {"value": "value 2", "level3": {"value": "value 3"}},
                    }
                },
                lambda value, property_path: ".".join(property_path) + "==" + value,
            ),
            {
                "level1": {
                    "value": "level1.value==value 1",
                    "level2": {
                        "value": "level1.level2.value==value 2",
                        "level3": {"value": "level1.level2.level3.value==value 3"},
                    },
                }
            },
        ),
        (
            (
                [["value 1", [["value 2", ["value 3"]]]]],
                lambda value, property_path: _.join(property_path, ".") + "==" + value,
            ),
            [["0.0==value 1", [["0.1.0.0==value 2", ["0.1.0.1.0==value 3"]]]]],
        ),
    ],
)
def test_map_values_deep(case, expected):
    assert _.map_values_deep(*case) == expected


def test_map_values_deep_handles_deeply_nested_objects():
    # CWE-674 regression (#542 follow-up): the walk must not depend on the
    # interpreter recursion limit.
    depth = 500
    obj = 1
    for _level in range(depth):
        obj = {"a": obj}
    result = _.map_values_deep(obj, lambda value: value + 1)
    assert result is obj
    leaf = result
    for _level in range(depth):
        leaf = leaf["a"]
    assert leaf == 2


@parametrize("kind", ["dict", "list", "mixed"])
@parametrize("chained", [False, True])
def test_map_values_deep_rejects_cycles(kind, chained):
    if kind == "dict":
        obj = {"value": 1}
        obj["self"] = obj
    elif kind == "list":
        obj = [1]
        obj.append(obj)
    else:
        obj = {"value": 1, "child": []}
        obj["child"].append(obj)
    visits = 0

    def iteratee(value):
        nonlocal visits
        visits += 1
        # Keep a missing cycle guard from hanging the test or exhausting memory.
        if visits > 200:
            pytest.fail("the cyclic input was repeatedly traversed")
        return value

    with pytest.raises(RecursionError):
        if chained:
            _.chain(obj).map_values_deep(iteratee).value()
        else:
            _.map_values_deep(obj, iteratee)


@parametrize("explicit_none", [False, True])
def test_map_values_deep_rejects_cycles_without_an_iteratee(explicit_none):
    class BoundedDict(dict):
        calls = 0

        def items(self):
            self.calls += 1
            if self.calls > 5:
                pytest.fail("the cyclic input was repeatedly traversed")
            return super().items()

    obj = BoundedDict()
    obj["self"] = obj
    args = (None,) if explicit_none else ()

    with pytest.raises(RecursionError):
        _.map_values_deep(obj, *args)


@parametrize("child", [{"value": 1}, [1]])
def test_map_values_deep_visits_shared_children_at_each_path(child):
    obj = {"first": child, "second": child}
    paths = []

    def iteratee(value, path):
        paths.append(path)
        return value + 1

    assert _.map_values_deep(obj, iteratee) is obj
    assert obj["first"] is obj["second"] is child
    key = "value" if isinstance(child, dict) else 0
    assert child[key] == 3
    assert paths == [["first", key], ["second", key]]


def test_map_values_deep_non_object():
    assert _.map_values_deep(1) == 1
    assert _.map_values_deep(1, lambda value, path: (value, path), "foo") == (1, ["foo"])


@parametrize("explicit_none", [False, True])
@parametrize("obj", [{"a": [1, {"b": None, "c": False}], "d": ""}, [1, {"a": [2]}], {}, []])
def test_map_values_deep_default_iteratee(obj, explicit_none):
    expected = deepcopy(obj)
    args = (None,) if explicit_none else ()

    assert _.map_values_deep(obj, *args) is obj
    assert obj == expected


@parametrize(
    "obj,expected",
    [
        ({("region", "west"): 1}, {("region", "west"): [("region", "west")]}),
        ({(): {"value": 1}}, {(): {"value": [(), "value"]}}),
        (
            {"items": [{("a", ("b", "c")): 1}]},
            {"items": [{("a", ("b", "c")): ["items", 0, ("a", ("b", "c"))]}]},
        ),
        ({"[0]": {"value": 1}}, {"[0]": {"value": ["[0]", "value"]}}),
        ({r"a\.b": {"value": 1}}, {r"a\.b": {"value": [r"a\.b", "value"]}}),
        ({r"a\\b": {"value": 1}}, {r"a\\b": {"value": [r"a\\b", "value"]}}),
        ({"a.b": [1]}, {"a.b": [["a.b", 0]]}),
        ({0: {"value": 1}}, {0: {"value": [0, "value"]}}),
    ],
)
def test_map_values_deep_preserves_literal_keys_in_callback_paths(obj, expected):
    assert _.map_values_deep(obj, lambda value, path: path) is obj
    assert obj == expected


@parametrize(
    "property_path,expected_path",
    [
        ("root[1]", ["root", 1, "value"]),
        ([r"root\.name", "[2]"], ["root.name", 2, "value"]),
        ([r"root\\\\name"], [r"root\\name", "value"]),
        (("root", "group"), [("root", "group"), "value"]),
    ],
)
def test_map_values_deep_parses_prefix_once(property_path, expected_path):
    obj = {"value": 1}

    assert _.map_values_deep(obj, lambda value, path: path, property_path) == {
        "value": expected_path
    }


def test_map_values_deep_callback_paths_are_independent():
    child = {"a": 1, "b": 2}
    obj = {"items": [child, 3]}
    seen = []

    def iteratee(value, path):
        seen.append((value, path.copy()))
        path.append("visited")
        return path

    assert _.map_values_deep(obj, iteratee) is obj
    assert obj["items"][0] is child
    assert obj == {
        "items": [
            {"a": ["items", 0, "a", "visited"], "b": ["items", 0, "b", "visited"]},
            ["items", 1, "visited"],
        ]
    }
    assert seen == [(1, ["items", 0, "a"]), (2, ["items", 0, "b"]), (3, ["items", 1])]


def test_map_values_deep_default_iteratee_chained():
    child = {"value": 2}
    obj = {"items": [1, child]}

    assert _.chain(obj).map_values_deep().value() is obj
    assert obj == {"items": [1, {"value": 2}]}
    assert obj["items"][1] is child


@parametrize(
    "case,expected",
    [
        (
            (
                {"characters": [{"name": "barney"}, {"name": "fred"}]},
                {"characters": [{"age": 36}, {"age": 40}]},
            ),
            {"characters": [{"name": "barney", "age": 36}, {"name": "fred", "age": 40}]},
        ),
        (
            (
                {"characters": [{"name": "barney"}, {"name": "fred"}, {}]},
                {"characters": [{"age": 36}, {"age": 40}]},
            ),
            {"characters": [{"name": "barney", "age": 36}, {"name": "fred", "age": 40}, {}]},
        ),
        (
            (
                {"characters": [{"name": "barney"}, {"name": "fred"}]},
                {"characters": [{"age": 36}, {"age": 40}, {}]},
            ),
            {"characters": [{"name": "barney", "age": 36}, {"name": "fred", "age": 40}, {}]},
        ),
        (
            (
                {"characters": [{"name": "barney"}, {"name": "fred"}]},
                {"characters": [{"age": 36}, {"age": 40}]},
                {"characters": [{"score": 5}, {"score": 7}]},
            ),
            {
                "characters": [
                    {"name": "barney", "age": 36, "score": 5},
                    {"name": "fred", "age": 40, "score": 7},
                ]
            },
        ),
        (
            (
                {"characters": {"barney": {"age": 36}, "fred": {"score": 7}}},
                {"characters": {"barney": {"score": 5}, "fred": {"age": 40}}},
            ),
            {"characters": {"barney": {"age": 36, "score": 5}, "fred": {"age": 40, "score": 7}}},
        ),
        (
            (
                {"characters": {"barney": {"age": 36}, "fred": {"score": 7}}},
                {"characters": {"barney": [5], "fred": 7}},
            ),
            {"characters": {"barney": [5], "fred": 7}},
        ),
        (
            (
                {"characters": {"barney": {"age": 36}, "fred": {"score": 7}}},
                {"foo": {"barney": [5], "fred": 7}},
            ),
            {
                "characters": {"barney": {"age": 36}, "fred": {"score": 7}},
                "foo": {"barney": [5], "fred": 7},
            },
        ),
        (({"foo": {"bar": 1}}, {"foo": {}}), {"foo": {"bar": 1}}),
        (({},), {}),
        (([],), []),
        ((None,), None),
        ((None, {"a": 1}), None),
        ((None, None, None, {"a": 1}), None),
        (({"a": 1}, None), {"a": 1}),
        (({"a": 1}, None, None, None, {"b": 2}), {"a": 1, "b": 2}),
        (({"a": None}, None, None, None, {"b": None}), {"a": None, "b": None}),
    ],
)
def test_merge(case, expected):
    assert _.merge(*case) == expected


@parametrize("combine", [_.merge, _.merge_with, _.defaults_deep])
def test_merge_distinguishes_numeric_strings_from_integer_keys(combine):
    int_value = {"left": 1}
    obj = {"nested": {1: int_value}}
    source = {"nested": {"1": {"right": 2}}}

    assert combine(obj, source) is obj
    assert obj == {"nested": {1: {"left": 1}, "1": {"right": 2}}}
    assert obj["nested"][1] is int_value
    assert obj["nested"]["1"] is not source["nested"]["1"]


def test_merge_with_customizer_reads_literal_mapping_key():
    obj = UserDict({1: {"left": 1}})
    seen = []

    def customizer(obj_value, src_value, key):
        seen.append((key, obj_value))

    assert _.merge_with(obj, {"1": {"right": 2}}, iteratee=customizer) is obj
    assert seen == [("1", None)]
    assert obj == {1: {"left": 1}, "1": {"right": 2}}


@parametrize("combine", [_.merge, _.merge_with, _.defaults_deep])
@parametrize("destination_type", [dict, UserDict, ChainMap])
@parametrize("source_type", [dict, UserDict, ChainMap])
def test_merge_nested_mapping_types(combine, destination_type, source_type):
    nested = destination_type({"keep": 1, "shared": "destination"})
    destination = {"settings": nested}
    source = {"settings": source_type({"shared": "source", "new": [2]})}

    assert combine(destination, source) is destination
    expected_shared = "destination" if combine is _.defaults_deep else "source"
    assert destination["settings"] == {"keep": 1, "shared": expected_shared, "new": [2]}
    assert destination["settings"] is nested
    destination["settings"]["new"].append(3)
    assert source["settings"] == {"shared": "source", "new": [2]}


@parametrize("mapping_type", [UserDict, ChainMap])
def test_merge_with_customizes_nested_mapping_values(mapping_type):
    nested = mapping_type({"numbers": [1]})
    destination = {"settings": nested}
    source = {"settings": mapping_type({"numbers": [2], "new": [3]})}
    seen = []

    def customizer(obj_value, src_value, key, obj, source_value):
        seen.append(key)
        if isinstance(obj_value, list) and isinstance(src_value, list):
            return obj_value + src_value

    assert _.merge_with(destination, source, iteratee=customizer) is destination
    assert destination == {"settings": {"numbers": [1, 2], "new": [3]}}
    assert destination["settings"] is nested
    assert seen == ["settings", "numbers", "new"]
    assert source["settings"] == {"numbers": [2], "new": [3]}


def test_merge_nested_chainmap_retains_parent_layers():
    parent = {"inherited": {"keep": 1}}
    child = {"local": 2}
    nested = ChainMap(child, parent)
    destination = {"settings": nested}

    assert _.merge(destination, {"settings": {"added": 3}}) is destination
    assert destination["settings"] is nested
    assert nested.maps[0] is child
    assert nested.maps[1] is parent
    assert child == {"local": 2, "added": 3}
    assert parent == {"inherited": {"keep": 1}}


@parametrize("mapping_type", [UserDict, ChainMap])
def test_merge_nested_mappings_in_lists(mapping_type):
    nested = mapping_type({"keep": 1})
    destination = {"settings": [nested]}
    source = {"settings": [mapping_type({"new": 2})]}

    assert _.merge(destination, source) is destination
    assert destination == {"settings": [{"keep": 1, "new": 2}]}
    assert destination["settings"][0] is nested
    assert source["settings"][0] == {"new": 2}


@parametrize("mapping_type", [UserDict, ChainMap])
def test_merge_mapping_scalar_replacements_remain_unchanged(mapping_type):
    assert _.merge({"settings": mapping_type({"old": 1})}, {"settings": 2}) == {"settings": 2}
    source = {"settings": mapping_type({"new": [3]})}
    destination = {"settings": 2}
    assert _.merge(destination, source) is destination
    assert destination == source
    assert destination["settings"] is not source["settings"]
    assert destination["settings"]["new"] is not source["settings"]["new"]


def test_merge_no_link_dict():
    case1 = {"foo": {"bar": None}}
    case2 = {"foo": {"bar": False}}
    result = _.merge({}, case1, case2)
    result["foo"]["bar"] = True

    assert case1 == {"foo": {"bar": None}}
    assert case2 == {"foo": {"bar": False}}


def test_merge_no_link_list():
    case = {"foo": [{}]}
    result = _.merge({}, case)
    result["foo"][0]["bar"] = True

    assert case == {"foo": [{}]}


@parametrize(
    "case,expected",
    [
        (
            (
                {"fruits": ["apple"], "others": {"vegetables": ["beet"]}},
                {"fruits": ["banana"], "others": {"vegetables": ["carrot"]}},
                lambda a, b: a + b if isinstance(a, list) else None,
            ),
            {"fruits": ["apple", "banana"], "others": {"vegetables": ["beet", "carrot"]}},
        ),
    ],
)
def test_merge_with(case, expected):
    assert _.merge_with(*case) == expected


@parametrize(
    "case,expected",
    [
        (({"a": 1, "b": 2, "c": 3}, "a"), {"b": 2, "c": 3}),
        (({"a": 1, "b": 2, "c": 3}, "a", "b"), {"c": 3}),
        (({"a": 1, "b": 2, "c": 3}, ["a", "b"]), {"c": 3}),
        (({"a": 1, "b": 2, "c": 3}, ["a"], ["b"]), {"c": 3}),
        (([1, 2, 3],), {0: 1, 1: 2, 2: 3}),
        (([1, 2, 3], 0), {1: 2, 2: 3}),
        (([1, 2, 3], 0, 1), {2: 3}),
        (({"a": {"b": {"c": "d"}}, "e": "f"}, "a.b.c", "e"), {"a": {"b": {}}}),
        (({"a": [{"b": 1, "c": 2}, {"d": 3}]}, "a[0].c", "a[1].d"), {"a": [{"b": 1}, {}]}),
    ],
)
def test_omit(case, expected):
    assert _.omit(*case) == expected


@parametrize("container", [list, tuple, iter])
def test_omit_nested_paths_from_sequence(container):
    records = [
        {"name": "Alice"},
        {"name": "Bob"},
        {"name": "Carol", "email": "carol@example.com"},
    ]
    assert _.omit(container(records), 0, "[2].email") == {
        1: {"name": "Bob"},
        2: {"name": "Carol"},
    }
    assert records[2]["email"] == "carol@example.com"


@parametrize(
    "case,expected",
    [
        (({"a": [1, 2, 3]}, "a[0]", "a[1]"), {"a": [3]}),
        (({"a": [1, 2, 3]}, "a[1]", "a[0]"), {"a": [3]}),
        (({"a": [1, 2, 3]}, "a.0", ["a[1]"]), {"a": [3]}),
        (({"a": [1, 2, 3]}, "a[0]", "a[0]"), {"a": [2, 3]}),
        (({"a": [1, 2, 3]}, "a[-1]", "a[-2]"), {"a": [1]}),
        (({"a": [1, 2, 3]}, "a[-1]", "a[2]"), {"a": [1, 2]}),
        (({"a": [1, 2, 3]}, "a[0]", "a[3]", "a[-4]", "a.b"), {"a": [2, 3]}),
        (({"a": [{"b": 1}, {"b": 2, "c": 3}]}, "a[0]", "a[1].b"), {"a": [{"c": 3}]}),
        (({"a": [[1, 2], [3, 4]]}, "a[0]", "a[1][0]", "a[1][1]"), {"a": [[]]}),
        (([[1, 2, 3], 4], "[0][0]", "[0][1]", 1), {0: [3]}),
    ],
)
def test_omit_multiple_paths_from_nested_list(case, expected):
    original = deepcopy(case[0])
    assert _.omit(*case) == expected
    assert _.omit_by(case[0], _.flatten(case[1:])) == expected
    assert case[0] == original


@parametrize(
    "case,expected",
    [
        (({"a": 1, "b": 2, "c": 3}, ["a", "b"]), {"c": 3}),
        (({"a": 1, "b": 2, "c": 3}, lambda value, key: key == "a"), {"b": 2, "c": 3}),
        (([1, 2, 3],), {0: 1, 1: 2, 2: 3}),
        (([1, 2, 3], [0]), {1: 2, 2: 3}),
    ],
)
def test_omit_by(case, expected):
    assert _.omit_by(*case) == expected


@parametrize(
    "case,expected",
    [
        ((1,), 1),
        ((1.0,), 1),
        ((1.5,), 1),
        (("1",), 1),
        (("00001",), 1),
        ((13, 8), 11),
        (("0A",), 10),
        (("08",), 8),
        (("10",), 10),
        (("10", 10), 10),
        (("xyz",), None),
        # Base 10 default
        (("-10",), -10),
        ((" 10 ",), 10),
        (("1_0",), 10),
        # Base 16 inferred (not valid decimal, valid hex)
        (("0x1f",), 31),
        (("0X1F",), 31),
        (("-0x1f",), -31),
        (("ff",), 255),
        (("1e5",), 485),
        (("0b11",), 2833),
        # Explicit radix overrides inference
        (("12", 8), 10),
        (("0x1f", 16), 31),
        (("ff", 16), 255),
        (("0x1f", 10), None),
        (("ff", 10), None),
        # Unparsable
        (("0x",), None),
        (("1.5",), None),
        (("",), None),
        ((None,), None),
    ],
)
def test_parse_int(case, expected):
    assert _.parse_int(*case) == expected


@parametrize("value", [float("inf"), float("-inf"), Decimal("Infinity"), Decimal("-Infinity")])
@parametrize("radix", [None, 0, 10])
def test_parse_int_returns_none_for_infinite_numbers(value, radix):
    assert _.parse_int(value, radix) is None


@parametrize("value", [float("nan"), Decimal("NaN"), "inf", "-inf", "not a number", None])
def test_parse_int_other_unparseable_values_are_unchanged(value):
    assert _.parse_int(value) is None


@parametrize("value", [10**400, -(10**400)])
def test_parse_int_preserves_finite_large_integers(value):
    assert _.parse_int(value) == value


@parametrize(
    "case,expected",
    [
        (({"a": 1, "b": 2, "c": 3}, "a"), {"a": 1}),
        (({"a": 1, "b": 2, "c": 3}, "a", "b"), {"a": 1, "b": 2}),
        (({"a": 1, "b": 2, "c": 3}, ["a", "b"]), {"a": 1, "b": 2}),
        (({"a": 1, "b": 2, "c": 3}, ["a"], ["b"]), {"a": 1, "b": 2}),
        (([1, 2, 3],), {}),
        (([1, 2, 3], 0), {0: 1}),
        ((helpers.Object(a=1, b=2, c=3), "a"), {"a": 1}),
        ((helpers.ItemsObject({"a": 1, "b": 2, "c": 3}), "a"), {"a": 1}),
        ((helpers.IteritemsObject({"a": 1, "b": 2, "c": 3}), "a"), {"a": 1}),
        (({"a": {"b": 1, "c": 2, "d": 3}}, "a.b", "a.d"), {"a": {"b": 1, "d": 3}}),
        (
            ({"a": [{"b": 1}, {"c": 2}, {"d": 3}]}, "a[0]", "a[2]"),
            {"a": [{"b": 1}, None, {"d": 3}]},
        ),
        (({1: "x", 2: "y"}, "1"), {1: "x"}),
        (({1: {"b": 2, "c": 3}}, "1.b"), {1: {"b": 2}}),
        (({"a": {1: "x", 2: "y", 3: "z"}}, "a.1", "a[3]"), {"a": {1: "x", 3: "z"}}),
        (({"a": {1: "x", 2: "y"}}, [["a", 1]]), {"a": {1: "x"}}),
        (({"a": [{1: "x", 2: "y"}]}, "a[0].1"), {"a": [{1: "x"}]}),
        (({"a": {"1": "x", 1: "y"}}, "a.1"), {"a": {"1": "x"}}),
        (({"a.b": {1: "x", 2: "y"}}, "a\\.b[1]"), {"a.b": {1: "x"}}),
        (({"a": [{"b": 1, "c": 2}, {"b": 3}]}, "a.0.b"), {"a": [{"b": 1}]}),
        (
            ({"a": [{"b": 1}, {"c": 2}, {"d": 3}]}, "a.0", "a[2].d"),
            {"a": [{"b": 1}, None, {"d": 3}]},
        ),
        (({"a": ([1, 2], [3, 4])}, "a.1.0"), {"a": [None, [3]]}),
        (({"a": {"0": {"b": 1}}}, "a.0.b"), {"a": {"0": {"b": 1}}}),
        (({"a.b": {"c": [1]}}, "a\\.b.c.0"), {"a.b": {"c": [1]}}),
    ],
)
def test_pick(case, expected):
    assert _.pick(*case) == expected


@parametrize(
    "case,expected",
    [
        (({"a": 1, "b": 2, "c": 3}, ["a", "b"]), {"a": 1, "b": 2}),
        (({"a": 1, "b": 2, "c": 3}, lambda value, key: key in ["a"]), {"a": 1}),
        (([1, 2, 3],), {0: 1, 1: 2, 2: 3}),
        (([1, 2, 3], [0]), {0: 1}),
        ((helpers.Object(a=1, b=2, c=3), "a"), {"a": 1}),
        ((helpers.ItemsObject({"a": 1, "b": 2, "c": 3}), "a"), {"a": 1}),
        ((helpers.IteritemsObject({"a": 1, "b": 2, "c": 3}), "a"), {"a": 1}),
    ],
)
def test_pick_by(case, expected):
    assert _.pick_by(*case) == expected


@parametrize("key", ["a.b", "a[0]", "[0]", ("a", "b")])
def test_pick_by_literal_keys(key):
    obj = {key: 1, "other": 0}
    calls = []

    def predicate(value, name):
        calls.append((value, name))
        return value == 1

    assert _.pick_by(obj, predicate) == {key: 1}
    assert calls == [(1, key), (0, "other")]
    assert _.pick_by(obj) == {key: 1}


def test_pick_by_literal_key_does_not_read_nested_value():
    obj = {"a.b": 1, "a": {"b": 2}}
    assert _.pick_by(obj, lambda value, key: key == "a.b") == {"a.b": 1}
    assert _.pick_by(obj, ["a.b"]) == {"a": {"b": 2}}


@parametrize(
    "case,expected",
    [
        (({"a": 1, "b": 2}, {"a": "A", "b": "B"}), {"A": 1, "B": 2}),
        (({"a": 1, "b": 2}, {"a": "A"}), {"A": 1, "b": 2}),
        (({"a": 1, "b": 2}, {"c": "C", "b": "B"}), {"a": 1, "B": 2}),
    ],
)
def test_rename_keys(case, expected):
    assert _.rename_keys(*case) == expected


@parametrize(
    "case,expected",
    [
        (({}, ["one", "two", "three", "four"], 1), {"one": {"two": {"three": {"four": 1}}}}),
        (({}, "one.two.three.four", 1), {"one": {"two": {"three": {"four": 1}}}}),
        (
            ({"one": {"two": {}, "three": {}}}, ["one", "two", "three", "four"], 1),
            {"one": {"two": {"three": {"four": 1}}, "three": {}}},
        ),
        (
            ({"one": {"two": {}, "three": {}}}, "one.two.three.four", 1),
            {"one": {"two": {"three": {"four": 1}}, "three": {}}},
        ),
        (({}, "one", 1), {"one": 1}),
        (([], [0, 0, 0], 1), [[[1]]]),
        (([], "[0].[0].[0]", 1), [[[1]]]),
        (([1, 2, [3, 4, [5, 6]]], [2, 2, 1], 7), [1, 2, [3, 4, [5, 7]]]),
        (([1, 2, [3, 4, [5, 6]]], "[2].[2].[1]", 7), [1, 2, [3, 4, [5, 7]]]),
        (([1, 2, [3, 4, [5, 6]]], [2, 2, 2], 7), [1, 2, [3, 4, [5, 6, 7]]]),
        (([1, 2, [3, 4, [5, 6]]], "[2].[2].[2]", 7), [1, 2, [3, 4, [5, 6, 7]]]),
        (({}, "a.b[0].c", 1), {"a": {"b": [{"c": 1}]}}),
        (({}, "a.b[0][0].c", 1), {"a": {"b": [[{"c": 1}]]}}),
        (({}, "a..b", 1), {"a": {"": {"b": 1}}}),
        (({}, "a", tuple), {"a": tuple}),
        (({}, r"a.b\.c.d", 1), {"a": {"b.c": {"d": 1}}}),
        (({}, r"a.b\\.c", 1), {"a": {"b\\": {"c": 1}}}),
        (({}, "a[-1]", 5), {"a": {-1: 5}}),
        (({}, "a[-1].b", 5), {"a": {-1: {"b": 5}}}),
        (({"a": [1, 2, 3]}, "a[-1]", 9), {"a": [1, 2, 9]}),
    ],
)
def test_set_(case, expected):
    assert _.set_(*case) == expected


@parametrize("obj,path", [({"a": []}, "a[-1]"), ({"a": [1]}, "a[-2]")])
def test_set_negative_index_out_of_range_of_existing_list(obj, path):
    # an existing list keeps Python list semantics: no slot to assign, nothing to grow
    with pytest.raises(IndexError):
        _.set_(obj, path, 5)


@parametrize("helper", [_.set_, _.update])
@parametrize("parent", [None, 1])
def test_set_helpers_replace_primitive_path_intermediates(helper, parent):
    target = {"a": parent}
    value = "value" if helper is _.set_ else lambda old: "value"

    assert helper(target, "a.b", value) is target
    assert target == {"a": {"b": "value"}}


@parametrize("helper", [_.set_, _.update])
@parametrize(
    "target,path,expected",
    [
        ({"a": {"keep": 1}}, "a.b", {"a": {"keep": 1, "b": "value"}}),
        ({"a": [{}]}, "a[0].b", {"a": [{"b": "value"}]}),
    ],
)
def test_set_helpers_preserve_existing_path_containers(helper, target, path, expected):
    nested = target["a"]
    value = "value" if helper is _.set_ else lambda old: "value"

    assert helper(target, path, value) is target
    assert target == expected
    assert target["a"] is nested


@parametrize("helper", [_.set_, _.update])
def test_set_helpers_preserve_mutable_attribute_intermediates(helper):
    parent = Namespace()
    target = {"a": parent}
    value = "value" if helper is _.set_ else lambda old: "value"

    assert helper(target, "a.b", value) is target
    assert target["a"] is parent
    assert parent.b == "value"


def test_set_preserves_tuple_path_intermediate_with_mutable_child():
    child = {"keep": 1}
    parent = (child,)
    target = {"a": parent}

    assert _.set_(target, "a[0].b", 2) is target
    assert target["a"] is parent
    assert child == {"keep": 1, "b": 2}


@parametrize("helper", [_.set_with, _.update_with])
def test_update_with_customizer_replaces_primitive_intermediate(helper):
    target = {"a": 1}

    def customizer(*_):
        return Namespace()

    value = "value" if helper is _.set_with else lambda old: "value"

    assert helper(target, "a.b", value, customizer) is target
    assert isinstance(target["a"], Namespace)
    assert target["a"].b == "value"


def test_set_on_class_works_the_same_with_string_and_list():
    class A:
        def __init__(self):
            self.x = {}

    a1 = A()
    a2 = A()

    assert _.set_(a1, "x.a.b", 1).x == _.set_(a2, ["x", "a", "b"], 1).x


@parametrize(
    "case",
    [
        "__class__.is_admin",
        "ag_code",
        "ag_frame",
        "cr_code",
        "cr_frame",
        "gi_code",
        "gi_frame",
        "tb_frame",
        "tb_next",
        "f_globals",
        "f_locals",
        "f_builtins",
        "f_back",
        "f_code",
    ],
)
def test_set__raises_for_objects_when_path_restricted(case):
    class User:
        is_admin = False

    user = User()

    with pytest.raises(KeyError, match="access to restricted key"):
        _.set_(user, case, True)

    assert User.is_admin is False
    assert User().is_admin is False


@parametrize(
    "case,expected",
    [
        (({}, "[0][1]", "a", lambda: {}), {0: {1: "a"}}),
        (({}, "[0][1]", dict, lambda: {}), {0: {1: dict}}),
        ((Namespace(), "a.b", 5, lambda: Namespace()), Namespace(a=Namespace(b=5))),  # noqa: PLW0108
        (
            (Namespace(a=Namespace(b=5)), "a.c.d", 55, lambda: Namespace()),  # noqa: PLW0108
            Namespace(a=Namespace(b=5, c=Namespace(d=55))),
        ),
    ],
)
def test_set_with(case, expected):
    assert _.set_with(*case) == expected


@parametrize(
    "case,expected",
    [
        (("1",), True),
        (("0",), False),
        (("true",), True),
        (("True",), True),
        (("false",), False),
        (("False",), False),
        (("",), None),
        (("a",), None),
        ((0,), False),
        ((1,), True),
        (([],), False),
        ((True,), True),
        ((False,), False),
        ((None,), False),
        (("Truthy", ["truthy"]), True),
        (("Falsey", [], ["falsey"]), False),
        (("foobar", ["^[f]"]), True),
        (("ofobar", ["^[f]"]), None),
        (("foobar", [], [".+[r]$"]), False),
        (("foobra", [], [".+[r]$"]), None),
        (("YES", ["^yes$"]), True),
        (("yes", ["^YES$"]), True),
        (("No", [], ["^no$"]), False),
        (("no", [], ["^NO$"]), False),
        (("YeS", ["^y[a-z]s$"]), True),
        (("YES!", ["^yes$"]), None),
        (("X", [r"^\S$"]), True),
        ((" ", [r"^\S$"]), None),
        (("YES", [r"(?-i:^yes$)"]), None),
    ],
)
def test_to_boolean(case, expected):
    assert _.to_boolean(*case) is expected


@parametrize("truthy", [True, False])
@parametrize(
    "patterns,text,expected",
    [
        ((r"^other$", r"(?i)^yes$"), "YeS", True),
        ((r"^other$", r"(?i)^yes$"), "never", None),
        ((r"^(no)$", r"^(y)\1$"), "yy", True),
        ((r"^(no)$", r"^(y)\1$"), "yno", None),
        ((r"^(no)$", r"^(y)\1$"), "no", True),
        ((r"^(?P<value>no)$", r"^(?P<value>yes)$"), "yes", True),
        ((r"^(?P<value>no)$", r"^(?P<value>yes)$"), "never", None),
    ],
)
def test_to_boolean_regex_patterns_are_independent(truthy, patterns, text, expected):
    if truthy:
        result = _.to_boolean(text, true_values=patterns, false_values=())
    else:
        result = _.to_boolean(text, true_values=(), false_values=patterns)

    assert result is (truthy if expected else None)


@parametrize(
    "case,expected",
    [
        (1.4, 1),
        (1.9, 1),
        ("1.4", 1),
        ("1.9", 1),
        (2**53 + 1, 2**53 + 1),
        (-(2**53 + 1), -(2**53 + 1)),
        (str(2**53 + 1), 2**53 + 1),
        (str(-(2**53 + 1)), -(2**53 + 1)),
        (10**400, 10**400),
        (str(10**400), 10**400),
        (float("inf"), 0),
        (float("-inf"), 0),
        ("inf", 0),
        ("-inf", 0),
        (float("nan"), 0),
        ("foo", 0),
        (None, 0),
        (True, 1),
        (False, 0),
        ({}, 0),
        ([], 0),
        ((), 0),
    ],
)
def test_to_integer(case, expected):
    result = _.to_integer(case)
    assert result == expected
    assert type(result) is int


@parametrize("kind", ["int", "enum", "str"])
@parametrize("expected", [0, 1, -1, 2**53 + 1, -(2**53 + 1), 10**400, -(10**400)])
def test_to_integer_preserves_subclass_precision(kind, expected):
    class IntegerSubclass(int):
        pass

    class StringSubclass(str):
        pass

    integer_enum = IntEnum("IntegerEnum", {"VALUE": expected})
    case = {
        "int": IntegerSubclass(expected),
        "enum": integer_enum.VALUE,
        "str": StringSubclass(str(expected)),
    }[kind]

    result = _.to_integer(case)
    assert result == expected
    assert type(result) is int


@parametrize("case,expected", [("1.9", 1), ("1e3", 1000), ("foo", 0), ("inf", 0)])
def test_to_integer_string_subclass_fallback(case, expected):
    class StringSubclass(str):
        pass

    assert _.to_integer(StringSubclass(case)) == expected


@parametrize("subclass", [False, True])
@parametrize(
    "value,expected",
    [
        ("0.99999999999999999", 0),
        ("-0.99999999999999999", 0),
        ("1.99999999999999999", 1),
        ("-1.99999999999999999", -1),
        ("9007199254740993.9", 9007199254740993),
        ("-9007199254740993.9", -9007199254740993),
        ("9.99999999999999999e-1", 0),
        ("1e30", 10**30),
    ],
)
def test_to_integer_preserves_fractional_string_precision(value, expected, subclass):
    class StringSubclass(str):
        pass

    if subclass:
        value = StringSubclass(value)
    result = _.to_integer(value)
    assert result == expected
    assert type(result) is int
    assert _.chain(value).to_integer().value() == expected


@parametrize(
    "value,expected",
    [
        ("1__2", 0),
        ("_1", 0),
        ("1_.2", 0),
        ("1_2.9", 12),
        ("NaN", 0),
        ("Infinity", 0),
        ("1e400", 0),
        ("1e-9999999999999999999", 0),
        ("  +1.9  ", 1),
        ("١.٩", 1),
    ],
)
def test_to_integer_preserves_float_string_syntax_and_fallback(value, expected):
    assert _.to_integer(value) == expected


def test_to_integer_preserves_float_conversion_protocol():
    class FloatConvertible:
        def __int__(self):
            return 99

        def __float__(self):
            return 1.9

    class IntegerSubclass(int):
        def __float__(self):
            return 2.9

    class StringSubclass(str):
        def __float__(self):
            return 3.9

    assert _.to_integer(FloatConvertible()) == 1
    assert _.to_integer(IntegerSubclass(99)) == 2
    assert _.to_integer(StringSubclass("99")) == 3


@parametrize(
    "case,expected",
    [(("2.556",), 3.0), (("2.556", 1), 2.6), (("999.999", -1), 990.0), (("foo",), None)],
)
def test_to_number(case, expected):
    assert _.to_number(*case) == expected


@parametrize("value", [100_000_000_000, 100_000_000_000.0, "100000000000"])
def test_to_number_negative_precision_preserves_exact_multiple(value):
    assert _.to_number(value, -11) == 100_000_000_000.0


@parametrize("value", [1e308, -1e308, "1e308", "-1e308"])
@parametrize("precision", [1, 100, 308])
def test_to_number_finite_overflow(value, precision):
    expected = float(value)
    assert _.to_number(value, precision) == expected
    assert _.chain(value).to_number(precision).value() == expected


@parametrize("value", [float("inf"), float("-inf"), float("nan")])
@parametrize("precision", [-1, 0, 1])
def test_to_number_nonfinite(value, precision):
    assert _.to_number(value, precision) is None
    assert _.chain(value).to_number(precision).value() is None


@parametrize(
    "case,expected",
    [
        ({"a": 1, "b": 2, "c": 3}, [("a", 1), ("b", 2), ("c", 3)]),
        ([1, 2, 3], [(0, 1), (1, 2), (2, 3)]),
    ],
)
def test_to_pairs(case, expected):
    assert dict(_.to_pairs(case)) == dict(expected)


@parametrize("attribute", ["items", "iteritems"])
@parametrize("deep", [False, True])
def test_clone_with_mapping_data_attributes(attribute, deep):
    child = [1, {"count": 2}]
    source = SimpleNamespace(**{attribute: child, "count": 2})
    clone = _.clone_deep_with if deep else _.clone_with

    result = clone(source, multiply_numbers)

    assert isinstance(result, SimpleNamespace)
    assert result is not source
    assert result.count == 20
    assert source.count == 2
    assert getattr(source, attribute) is child
    assert child == [1, {"count": 2}]
    if deep:
        assert getattr(result, attribute) is not child
        assert getattr(result, attribute) == [10, {"count": 20}]
    else:
        assert getattr(result, attribute) is child


@parametrize(
    "transform,expected",
    [
        (_.to_pairs, [("items", [1]), ("iteritems", 0), ("count", 2)]),
        (_.values, [[1], 0, 2]),
        (_.map_values, {"items": [1], "iteritems": 0, "count": 2}),
    ],
)
def test_object_transforms_with_mapping_data_attributes(transform, expected):
    source = SimpleNamespace(items=[1], iteritems=0, count=2)

    assert transform(source) == expected


def test_iterable_with_noncallable_items():
    class Values:
        items = "metadata"

        def __iter__(self):
            return iter([1, 2])

    assert _.to_pairs(Values()) == [(0, 1), (1, 2)]


@parametrize("factory", [helpers.ItemsObject, helpers.IteritemsObject])
def test_iterator_callable_mapping_methods(factory):
    assert _.to_pairs(factory({"value": 3})) == [("value", 3)]


@parametrize(
    "factory,attribute",
    [(helpers.ItemsObject, "iteritems"), (helpers.IteritemsObject, "items")],
)
def test_iterator_callable_mapping_methods_with_data_attributes(factory, attribute):
    source = factory({"value": 3})
    setattr(source, attribute, None)

    assert _.to_pairs(source) == [("value", 3)]


@parametrize("attribute", ["items", "iteritems"])
def test_iterator_method_errors_propagate(attribute):
    def broken_method():
        raise TypeError("mapping iteration failed")

    source = SimpleNamespace(**{attribute: broken_method})

    with pytest.raises(TypeError, match="mapping iteration failed"):
        _.to_pairs(source)


@parametrize(
    "case,expected",
    [
        (1, "1"),
        (1.25, "1.25"),
        (True, "True"),
        ([1], "[1]"),
        ("d\xc3\xa9j\xc3\xa0 vu", "d\xc3\xa9j\xc3\xa0 vu"),
        ("", ""),
        (None, ""),
        (today, str(today)),
    ],
)
def test_to_string(case, expected):
    assert _.to_string(case) == expected


@parametrize(
    "case,expected",
    [
        (
            ([1, 2, 3, 4, 5], lambda acc, value, key: acc.append((key, value))),
            [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)],
        ),
        (([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], helpers.transform_iteratee0), [1, 9, 25]),
        (([1, 2, 3, 4, 5],), []),
    ],
)
def test_transform(case, expected):
    assert _.transform(*case) == expected


@parametrize(
    "case,expected",
    [
        (
            (
                {"rome": "Republic"},
                ["rome"],
                lambda value: "Empire" if value == "Republic" else value,
            ),
            {"rome": "Empire"},
        ),
        (({}, ["rome"], lambda value: "Empire" if value == "Republic" else value), {"rome": None}),
        (
            (
                {"earth": {"rome": "Republic"}},
                ["earth", "rome"],
                lambda value: "Empire" if value == "Republic" else value,
            ),
            {"earth": {"rome": "Empire"}},
        ),
    ],
)
def test_update(case, expected):
    assert _.update(*case) == expected


@parametrize(
    "case,expected",
    [
        (({}, "[0][1]", _.constant("a"), lambda *_: {}), {0: {1: "a"}}),
        (({}, "[0][1]", _.constant("a"), {}), {0: {1: "a"}}),
        (({}, "[0][1]", "a", {}), {0: {1: "a"}}),
    ],
)
def test_update_with(case, expected):
    assert _.update_with(*case) == expected


@parametrize(
    "obj,path,expected,new_obj",
    [
        ({"a": [{"b": {"c": 7}}]}, "a.0.b.c", True, {"a": [{"b": {}}]}),
        ([1, 2, 3], "1", True, [1, 3]),
        ([1, 2, 3], 1, True, [1, 3]),
        ([1, [2, 3]], [1, 1], True, [1, [2]]),
        ([1, 2, 3], "[0][0]", False, [1, 2, 3]),
        ([1, 2, 3], "[0][0][0]", False, [1, 2, 3]),
    ],
)
def test_unset(obj, path, expected, new_obj):
    assert _.unset(obj, path) == expected
    assert obj == new_obj


@parametrize("set_value", [_.set_, _.set_with])
def test_set_empty_path_leaves_root_unchanged(set_value):
    obj = {None: 7}

    assert set_value(obj, [], 8) is obj
    assert obj == {None: 7}

    assert set_value(obj, [None], 8) is obj
    assert obj == {None: 8}


@parametrize("update_value", [_.update, _.update_with])
def test_update_empty_path_leaves_root_unchanged(update_value):
    obj = {None: 7}
    seen = []

    def updater(value):
        seen.append(value)
        return value + 1

    assert update_value(obj, [], updater) is obj
    assert obj == {None: 7}
    assert seen == []

    assert update_value(obj, [None], updater) is obj
    assert obj == {None: 8}
    assert seen == [7]


def test_unset_empty_path_leaves_root_unchanged():
    obj = {None: 7}

    assert _.unset(obj, []) is False
    assert obj == {None: 7}

    assert _.unset(obj, [None]) is True
    assert obj == {}


@parametrize("case,expected", [({"a": 1, "b": 2, "c": 3}, [1, 2, 3]), ([1, 2, 3], [1, 2, 3])])
def test_values(case, expected):
    assert set(_.values(case)) == set(expected)


@parametrize("case,expected", [((5, lambda x: x * 2), 10)])
def test_apply(case, expected):
    assert _.apply(*case) == expected


@parametrize(
    "case,expected",
    [((5, lambda x: x * 2, lambda x: x == 5), 10), ((5, lambda x: x * 2, lambda x: x == 10), 5)],
)
def test_apply_if(case, expected):
    assert _.apply_if(*case) == expected


@parametrize("case,expected", [((5, lambda x: x * 2), 10), ((None, lambda x: x * 2), None)])
def test_apply_if_not_none(case, expected):
    assert _.apply_if_not_none(*case) == expected


@parametrize(
    "case,expected",
    [((5, lambda x: x * 2, [ValueError]), 10), ((5, lambda x: x / 0, [ZeroDivisionError]), 5)],
)
def test_apply_catch(case, expected):
    assert _.apply_catch(*case) == expected


def test_invoke_dictionary_callables():
    def add(value, *, increment=1):
        return value + increment

    obj = {"nested": {"add": add}}
    assert _.invoke(obj, "nested.add", 3, increment=2) == 5
    assert _.invoke(obj, ["nested", "add"], 4) == 5
    assert _.method("nested.add", 3, increment=2)(obj) == 5
    assert _.method_of(obj, 4)("nested.add") == 5


def test_invoke_indexed_callables():
    functions = [lambda value: value * 2]
    assert _.invoke(functions, [0], 3) == 6
    assert _.invoke({0: functions[0]}, [0], 4) == 8
    assert _.invoke(functions, [1], 3) is None


def test_invoke_noncallable_attribute():
    class Container:
        value = None

    with pytest.raises(TypeError):
        _.invoke(Container(), "value")


@parametrize("deep", [False, True])
def test_clone_with_customized_object_attributes(deep):
    child = SimpleNamespace(count=2)
    source = SimpleNamespace(count=1, child=child)
    factory = _.clone_deep_with if deep else _.clone_with
    result = factory(source, multiply_numbers)
    assert isinstance(result, SimpleNamespace)
    assert result is not source
    assert result.count == 10
    assert source.count == 1
    assert source.child.count == 2
    if deep:
        assert result.child is not child
        assert result.child.count == 20
    else:
        assert result.child is child


def test_deep_clone_customized_attributes_preserve_aliases_and_cycles():
    shared = SimpleNamespace(count=1)
    shared.self = shared
    source = {"first": shared, "second": shared}
    result = _.clone_deep_with(source, multiply_numbers)
    assert result["first"] is result["second"]
    assert result["first"] is not shared
    assert result["first"].self is result["first"]
    assert result["first"].count == 10
    assert shared.count == 1
    assert shared.self is shared


@parametrize(
    "obj,path,expected",
    [
        ({1: {"x": 0}}, "1.y", {1: {"x": 0, "y": 2}}),
        ({"a": {1: 5}}, "a.1", {"a": {1: 2}}),
        ({"a": {1: 5, "1": 6}}, "a.1", {"a": {1: 5, "1": 2}}),
        ({1: 5}, ["1"], {1: 2}),
        (UserDict({1: 5}), "1", {1: 2}),
    ],
)
def test_set_writes_to_the_key_that_get_reads(obj, path, expected):
    assert _.set_(obj, path, 2) == expected
    assert _.get(obj, path) == 2


def test_update_writes_to_the_integer_key_it_read():
    obj = {"a": {1: 5}}

    assert _.update(obj, "a.1", lambda value: value + 1) == {"a": {1: 6}}


def test_update_resolves_int_key_on_item_only_object():
    registry = Registry({1: "Republic"})

    result = _.update(registry, ["1"], lambda value: "Empire" if value == "Republic" else value)

    assert result is registry
    assert registry.items == {1: "Empire"}


def test_update_prefers_exact_str_key_on_item_only_object():
    registry = Registry({"1": "Republic", 1: "Kingdom"})

    result = _.update(registry, ["1"], lambda value: "Empire" if value == "Republic" else value)

    assert result is registry
    assert registry.items == {"1": "Empire", 1: "Kingdom"}


@parametrize(
    "obj,path,expected",
    [
        ({1: 5, 2: 6}, "1", {2: 6}),
        ({"a": {1: 5}}, "a.1", {"a": {}}),
        ({1: {"b": 5}}, "1.b", {1: {}}),
    ],
)
def test_unset_removes_the_integer_key_that_has_finds(obj, path, expected):
    assert _.has(obj, path)
    assert _.unset(obj, path) is True
    assert obj == expected
