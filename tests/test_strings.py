from decimal import Decimal, localcontext
import re
from urllib.parse import parse_qsl, urlsplit

import pytest

import pydash as _


parametrize = pytest.mark.parametrize


@parametrize(
    "case,expected",
    [
        ("foo bar baz", "fooBarBaz"),
        ("foo  bar baz", "fooBarBaz"),
        ("foo__bar_baz", "fooBarBaz"),
        ("foo-_bar-_-baz", "fooBarBaz"),
        ("foo!bar,baz", "fooBarBaz"),
        ("--foo.bar;baz", "fooBarBaz"),
        ("Foo!#Bar's", "fooBars"),
        ("你好,世界", "你好世界"),
        ("你好 世界", "你好世界"),
        ("你好(世界)", "你好世界"),
        ("你好（世界）", "你好（世界）"),
        ("你好，世界", "你好，世界"),
        ("Σὲ γνωρίζω ἀπὸ τὴν κόψη", "σὲΓνωρίζωἈπὸΤὴνΚόψη"),
        ("แผ่นดินฮั่นเสื่อมโทรมแสนสังเวช", "แผ่นดินฮั่นเสื่อมโทรมแสนสังเวช"),
        ("いろはにほへど　ちりぬるを", "いろはにほへどちりぬるを"),
        (
            "나는 유리를 먹을 수 있어요. 그래도 아프지 않아요",
            "나는유리를먹을수있어요그래도아프지않아요",
        ),
        ("J'peux manger d'la vitre, ça m'fa pas mal.", "jpeuxMangerDlaVitreCaMfaPasMal"),
        ("e peux manger du verre, ça ne me fait pas mal.", "ePeuxMangerDuVerreCaNeMeFaitPasMal"),
        (8, "8"),
        ("", ""),
        (None, ""),
        ("1st place", "1stPlace"),
        ("the 3rd one", "the3rdOne"),
        ("2ndItem", "2ndItem"),
        ("21ST CENTURY", "21stCentury"),
    ],
)
def test_camel_case(case, expected):
    assert _.camel_case(case) == expected


@parametrize(
    "case,expected",
    [
        (("foo",), "Foo"),
        (("foo bar",), "Foo bar"),
        (("fOO bar",), "Foo bar"),
        (("foo Bar",), "Foo bar"),
        (("foo", False), "Foo"),
        (("foo bar", False), "Foo bar"),
        (("fOO bar", False), "FOO bar"),
        (("foo Bar", False), "Foo Bar"),
        ((8,), "8"),
        ((" ",), " "),
        (("",), ""),
        ((None,), ""),
    ],
)
def test_capitalize(case, expected):
    assert _.capitalize(*case) == expected


@parametrize(
    "case,expected",
    [
        (("foobarbaz", 3), ["foo", "bar", "baz"]),
        (("foobarbazaa", 3), ["foo", "bar", "baz", "aa"]),
        (("foo", 4), ["foo"]),
        (("foo", 0), ["foo"]),
        (("", 3), []),
        (("foo", -2), ["foo"]),
        ((None, 0), []),
        ((None, 1), []),
        ((None, -1), []),
    ],
)
def test_chop(case, expected):
    assert _.chop(*case) == expected


@parametrize(
    "case,expected",
    [
        (("foobarbaz", 3), ["foo", "bar", "baz"]),
        (("foobarbazaa", 3), ["fo", "oba", "rba", "zaa"]),
        (("foo", 4), ["foo"]),
        (("foo", 0), ["foo"]),
        (("", 3), []),
        (("foo", -2), ["foo"]),
        ((None, 0), []),
        ((None, 1), []),
        ((None, -1), []),
    ],
)
def test_chop_right(case, expected):
    assert _.chop_right(*case) == expected


@parametrize(
    "case,expected",
    [
        ("  foo bar", "foo bar"),
        ("  foo  bar", "foo bar"),
        ("  foo  bar  ", "foo bar"),
        ("", ""),
        (None, ""),
    ],
)
def test_clean(case, expected):
    assert _.clean(case) == expected


@parametrize(
    "case,expected",
    [
        ("foobar", ["f", "o", "o", "b", "a", "r"]),
        ("", []),
        (5, ["5"]),
        (-5.6, ["-", "5", ".", "6"]),
        (None, []),
    ],
)
def test_chars(case, expected):
    assert _.chars(case) == expected


@parametrize(
    "case,expected",
    [
        (("foobar", "o"), 2),
        (("foobar", "oo"), 1),
        (("foobar", "ooo"), 0),
        (("", "ooo"), 0),
        (("", None), 0),
        ((None, "ooo"), 0),
        ((None, None), 0),
        ((5, None), 0),
        ((5, 5), 1),
        ((5.5, 5), 2),
        ((5.5, "5."), 1),
        ((65.5, "5."), 1),
        ((654.5, "5."), 0),
        (("", ""), 1),
        (("1", ""), 2),
        ((1.4, ""), 4),
    ],
)
def test_count_substr(case, expected):
    assert _.count_substr(*case) == expected


@parametrize(
    "case,expected",
    [
        (
            "\xc0\xc1\xc2\xc3\xc4\xc5\xc6\xc7\xc8\xc9\xca\xcb\xcc\xcd\xce\xcf"
            "\xd0\xd1\xd2\xd3\xd4\xd5\xd6\xd7\xd8\xd9\xda\xdb\xdc\xdd\xde\xdf"
            "\xe0\xe1\xe2\xe3\xe4\xe5\xe6\xe7\xe8\xe9\xea\xeb\xec\xed\xee\xef"
            "\xf0\xf1\xf2\xf3\xf4\xf5\xf6\xf7\xf8\xf9\xfa\xfb\xfc\xfd\xfe\xff",
            "AAAAAAAeCEEEEIIIIDNOOOOO OUUUUYThssaaaaaaaeceeeeiiiidnooooo ouuuuythy",
        ),
        ("abcABC", "abcABC"),
        ("", ""),
        (None, ""),
    ],
)
def test_deburr(case, expected):
    assert _.deburr(case) == expected


@parametrize(
    "case,expected",
    [
        # Latin Extended-A letters are deburred like lodash (issue #441).
        ("\u0142\u00f3\u0142\u0107", "lolc"),  # łółć
        ("\u011f\u00fc\u015f\u0131\u00f6\u00e7", "gusioc"),  # güşıöç
        ("\u0141ukasz \u017b\u00f3\u0142\u0107", "Lukasz Zolc"),
        ("s\u0153ur", "soeur"),
        ("\u0152uvre", "Oeuvre"),
        ("\u0130stanbul", "Istanbul"),
        ("\u0132 \u0133 \u017f \u0149", "IJ ij s 'n"),
        # Combining diacritical marks are removed like lodash.
        ("e\u0301\u0302x", "ex"),
        ("a\u0327", "a"),
        ("abcABC", "abcABC"),
        ("", ""),
        (None, ""),
    ],
)
def test_deburr_latin_extended_a(case, expected):
    assert _.deburr(case) == expected


@parametrize(
    "case,expected",
    [
        ("Foo", "foo"),
        ("Foo bar", "foo bar"),
        ("Foo Bar", "foo Bar"),
        ("FOO BAR", "fOO BAR"),
        (None, ""),
    ],
)
def test_decapitalize(case, expected):
    assert _.decapitalize(case) == expected


@parametrize(
    "case,expected",
    [
        (("abc", "c"), True),
        (("abc", "b"), False),
        (("abc", None), True),
        (("", "b"), False),
        (("", None), True),
        ((None, "b"), False),
        ((None, None), True),
        ((6.34, 4), True),
        ((6.34, 3), False),
        (("abc", "c", 3), True),
        (("abc", "c", 2), False),
        (("abc", "b", 2), True),
        (("abc", "b", 1), False),
        ((6.34, "b", 1), False),
        (("abc", "b", -1), True),
        (("abc", "c", -1), False),
        (("abc", "", 0), True),
        (("abc", "a", -100), False),
        (("abc", "", -(10**100)), True),
        (("abc", "c", 10**100), True),
        (("a\u2603b", "\u2603", -1), True),
    ],
)
def test_ends_with(case, expected):
    assert _.ends_with(*case) == expected


def test_ends_with_index_position():
    class Position:
        def __index__(self):
            return -1

    assert _.ends_with("abc", "b", Position())


def test_ends_with_preserves_string_subclass_slices():
    class CustomText(str):
        def __getitem__(self, key):
            return "custom"

        def endswith(self, target):
            raise AssertionError("The sliced value should handle the suffix check")

    assert _.ends_with(CustomText("abc"), "tom")
    assert _.ends_with(CustomText("abc"), "tom", 2)


@parametrize(
    "case,expected",
    [
        ("abc<> &\"'`efg", "abc&lt;&gt; &amp;&quot;&#39;&#96;efg"),
        ("abc", "abc"),
        ("", ""),
        (None, ""),
    ],
)
def test_escape(case, expected):
    assert _.escape(case) == expected


def test_escape_existing_entities_and_repeated_characters():
    assert _.escape("Ω&amp;<<&&") == "Ω&amp;amp;&lt;&lt;&amp;&amp;"


def test_escape_preserves_string_subclass_iteration():
    class CustomText(str):
        def __iter__(self):
            return iter("<&")

    assert _.escape(CustomText("abc")) == "&lt;&amp;"


@parametrize(
    "case,expected",
    [
        ("abc", "abc"),
        ("", ""),
        (None, ""),
        (
            "[pydash](http://pydash.readthedocs.org/)",
            "\\[pydash\\]\\(http://pydash\\.readthedocs\\.org/\\)",
        ),
    ],
)
def test_escape_reg_exp(case, expected):
    assert _.escape_reg_exp(case) == expected


@parametrize(
    "text,prefix,expected",
    [
        ("Hello world!", "Hello", "Hello world!"),
        (" world!", "Hello", "Hello world!"),
        ("", "Hello", "Hello"),
        ("", "", ""),
        ("1", "", "1"),
        ("1", "1", "1"),
        (5, 6, "65"),
        (None, 6, "6"),
        (None, None, ""),
    ],
)
def test_ensure_starts_with(text, prefix, expected):
    assert _.ensure_starts_with(text, prefix) == expected


@parametrize(
    "text,suffix,expected",
    [
        ("Hello world!", "world!", "Hello world!"),
        ("Hello ", "world!", "Hello world!"),
        ("", "Hello", "Hello"),
        ("", "", ""),
        ("1", "", "1"),
        ("1", "1", "1"),
        (5, 6, "56"),
        (None, 6, "6"),
        (None, None, ""),
    ],
)
def test_ensure_ends_with(text, suffix, expected):
    assert _.ensure_ends_with(text, suffix) == expected


@parametrize(
    "case,expected",
    [
        (("foobar", "oo"), True),
        (("foobar", "x"), False),
        (("foobar", "f"), True),
        (("foobar", "r"), True),
        (("foobar", ""), True),
        (("foobar", None), True),
        (("", ""), True),
        (("", None), True),
        ((None, None), True),
        ((56, 6), True),
        ((56, 7), False),
        ((5.6, "."), True),
    ],
)
def test_has_substr(case, expected):
    assert _.has_substr(*case) == expected


@parametrize(
    "case,expected",
    [
        (
            "  capitalize dash-CamelCase_underscore trim_id  ",
            "Capitalize dash camel case underscore trim",
        ),
        ("foo_bar_id", "Foo bar"),
        ("FooBar", "Foo bar"),
        (5, "5"),
        ("", ""),
        (None, ""),
    ],
)
def test_human_case(case, expected):
    assert _.human_case(case) == expected


@parametrize(
    "case,expected",
    [
        (("foobar", 0, "xx"), "xxfoobar"),
        (("foobar", 1, "xx"), "fxxoobar"),
        (("foobar", 4, "xx"), "foobxxar"),
        (("foobar", 6, "xx"), "foobarxx"),
        (("foobar", 7, "xx"), "foobarxx"),
        (("f", 7, "xx"), "fxx"),
        (("", 7, "xx"), "xx"),
        (("", 7, ""), ""),
        (("", 7, None), ""),
        ((None, 7, None), ""),
        ((None, 0, None), ""),
    ],
)
def test_insert_substr(case, expected):
    assert _.insert_substr(*case) == expected


@parametrize(
    "case,expected",
    [
        (((1, 2, 3), "."), "1.2.3"),
        ((("one", "two", "three"), "-.-"), "one-.-two-.-three"),
        ((("s", "t", "r", "i", "n", "g"), ""), "string"),
        ((("s", "t", "r", "i", "n", "g"),), "string"),
        ((("s", "t", "r", "i", "n", "g"), None), "string"),
        ((("string1", "string2"), ","), "string1,string2"),
        ((("string1", "string2"), 5.6), "string15.6string2"),
        (((None, "string2"), 5.6), "5.6string2"),
        (((7,), 5.6), "7"),
        (((None,), 5.6), ""),
        (((None, None), 5.6), "5.6"),
        (((None, None, None), 5.6), "5.65.6"),
        (((None, None, None), None), ""),
        ((None, None), ""),
    ],
)
def test_join(case, expected):
    assert _.join(*case) == expected


def test_join_does_not_check_the_truth_value_of_the_iterable():
    class Values(list[int]):
        def __bool__(self):
            raise AssertionError("join should only iterate over the values")

    assert _.join(Values([0, 1]), ",") == "0,1"


@parametrize(
    "case,expected",
    [
        ("foo  bar baz", "foo-bar-baz"),
        ("foo__bar_baz", "foo-bar-baz"),
        ("foo-_bar-_-baz", "foo-bar-baz"),
        ("foo!bar,baz", "foo-bar-baz"),
        ("--foo.bar;baz", "foo-bar-baz"),
        ("Foo Bar", "foo-bar"),
        ("fooBar", "foo-bar"),
        ("你好,世界", "你好-世界"),
        ("你好(世界)", "你好-世界"),
        ("你好（世界）", "你好（世界）"),
        ("Σὲ γνωρίζω ἀπὸ τὴν κόψη", "σὲ-γνωρίζω-ἀπὸ-τὴν-κόψη"),
        ("แผ่นดินฮั่นเสื่อมโทรมแสนสังเวช", "แผ่นดินฮั่นเสื่อมโทรมแสนสังเวช"),
        ("いろはにほへど　ちりぬるを", "いろはにほへど-ちりぬるを"),
        (
            "나는 유리를 먹을 수 있어요. 그래도 아프지 않아요",
            "나는-유리를-먹을-수-있어요-그래도-아프지-않아요",
        ),
        ("J'peux manger d'la vitre, ça m'fa pas mal.", "jpeux-manger-dla-vitre-ca-mfa-pas-mal"),
        (
            "e peux manger du verre, ça ne me fait pas mal.",
            "e-peux-manger-du-verre-ca-ne-me-fait-pas-mal",
        ),
        (None, ""),
        (5, "5"),
        (5.6, "5-6"),
        (-5.6, "5-6"),
    ],
)
def test_kebab_case(case, expected):
    assert _.kebab_case(case) == expected


@parametrize(
    "case,expected",
    [
        ("foo\nbar", ["foo", "bar"]),
        ("foo\rbar", ["foo", "bar"]),
        ("foo\r\nbar", ["foo", "bar"]),
        ("foo\n", ["foo"]),
        ("\nfoo", ["", "foo"]),
        ("", []),
        (None, []),
    ],
)
def test_lines(case, expected):
    assert _.lines(case) == expected


@parametrize(
    "case,expected",
    [  # noqa
        ("fooBar", "foo bar"),
        ("--foo-Bar--", "foo bar"),
        ("*Foo*B_a*R", "foo b a r"),
        ("*Foo10_B*Ar", "foo 10 b ar"),
        ('/?*Foo10/;"B*Ar', "foo 10 b ar"),
        ('/?F@O__o10456?>.B?>";Ar', "f o o 10456 b ar"),
        ("FoO Bar", "fo o bar"),
        ("F\n\\soO Bar", "f so o bar"),
        ("Foo1054665Bar", "foo 1054665 bar"),
    ],
)
def test_lower_case(case, expected):
    assert _.lower_case(case) == expected


@parametrize(
    "case,expected",
    [("Foobar", "foobar"), ("Foo Bar", "foo Bar"), ("1foobar", "1foobar"), (";foobar", ";foobar")],
)
def test_lower_first(case, expected):
    assert _.lower_first(case) == expected


@parametrize(
    "case,expected",
    [
        ((1234,), "1,234"),
        ((1234567890,), "1,234,567,890"),
        ((1234, 2), "1,234.00"),
        ((1234, 1), "1,234.0"),
        ((1234, 2, ",", "."), "1.234,00"),
        (("1234",), ""),
        ((-1,), "-1"),
        ((-999,), "-999"),
        ((-1234,), "-1,234"),
        ((-123456,), "-123,456"),
        ((-123456789.12, 2), "-123,456,789.12"),
        ((-999.5, 2, ",", "."), "-999,50"),
        ((-0.4,), "0"),
        ((-0.0004, 2), "0.00"),
        ((-0.0,), "0"),
        ((-0.5, 1), "-0.5"),
    ],
)
def test_number_format(case, expected):
    assert _.number_format(*case) == expected


@pytest.mark.parametrize("number,prefix", [(1234567, ""), (-1234567, "-")])
@pytest.mark.parametrize("separator", ["ab", "<>", "\u202f\u2009"])
def test_number_format_keeps_separator_character_order(number, prefix, separator):
    assert (
        _.number_format(number, 2, ":", separator)
        == prefix + separator.join(["1", "234", "567"]) + ":00"
    )


def test_number_format_decimal_and_chain_controls():
    value = Decimal("12345.67")
    assert _.number_format(value, 2, ",", "ab") == "12ab345,67"
    assert _.chain(12345).number_format(0, ".", "ab").value() == "12ab345"


def test_number_format_single_or_empty_separator_controls():
    assert _.number_format(-12345, 0, ".", ",") == "-12,345"
    assert _.number_format(12345, 0, ".", "") == "12345"


@parametrize("number", [2**53 + 1, -(2**53 + 1), 1234567890123456789, 10**400, -(10**400)])
@parametrize("scale", [0, 2])
def test_number_format_preserves_integer_digits(number, scale):
    expected = format(number, ",d") + (".00" if scale else "")
    assert _.number_format(number, scale) == expected


def test_number_format_exact_integer_separators_and_chain():
    assert _.number_format(2**53 + 1, 2, ":", "ab") == "9ab007ab199ab254ab740ab993:00"
    assert _.chain(-(2**53 + 1)).number_format(2, ",", " ").value() == "-9 007 199 254 740 993,00"


def test_number_format_integer_ignores_decimal_context():
    with localcontext() as context:
        context.prec = 3
        assert _.number_format(2**53 + 1, 2) == "9,007,199,254,740,993.00"


def test_number_format_preserves_float_rounding():
    assert _.number_format(2.675, 2) == "2.67"


@parametrize(
    "case,expected",
    [
        (("abc", 5, "12"), "1abc1"),
        (("abc", 8), "  abc   "),
        (("abc", 8, "_-"), "_-abc_-_"),
        (("abc", 3), "abc"),
        (("", 3), "   "),
        ((" ", 3), "   "),
        ((None, 3), "   "),
    ],
)
def test_pad(case, expected):
    assert _.pad(*case) == expected


@parametrize("text", ["", "abc", "é🌱"])
@parametrize("padding", ["", None])
def test_pad_large_integer_width_with_empty_padding(text, padding):
    assert _.pad(text, 10**400, padding) == text


@parametrize(
    "case,expected",
    [
        (("abc", 5.5, "xy"), "xabcxy"),
        ((None, 2.5, "_"), "___"),
        (("abc", Decimal("5.5"), "xy"), "xabcxy"),
    ],
)
def test_pad_fractional_width(case, expected):
    assert _.pad(*case) == expected


@parametrize(
    "case,expected",
    [
        (("aaaaa", 3), "aaaaa"),
        (("aaaaa", 6), " aaaaa"),
        (("aaaaa", 10), "     aaaaa"),
        (("aaaaa", 6, "b"), "baaaaa"),
        (("aaaaa", 6, "bc"), "caaaaa"),
        (("aaaaa", 9, "bc"), "bcbcaaaaa"),
        (("a", 9, "12"), "12121212a"),
        (("a", 8, "12"), "2121212a"),
        (("", 8, "12"), "12121212"),
        ((None, 8, "12"), "12121212"),
    ],
)
def test_pad_start(case, expected):
    assert _.pad_start(*case) == expected


@parametrize(
    "case,expected",
    [
        (("aaaaa", 3), "aaaaa"),
        (("aaaaa", 6), "aaaaa "),
        (("aaaaa", 10), "aaaaa     "),
        (("aaaaa", 6, "b"), "aaaaab"),
        (("aaaaa", 6, "bc"), "aaaaab"),
        (("aaaaa", 9, "bc"), "aaaaabcbc"),
        (("a", 9, "12"), "a12121212"),
        (("a", 8, "12"), "a1212121"),
        (("", 8, "12"), "12121212"),
        ((None, 8, "12"), "12121212"),
    ],
)
def test_pad_end(case, expected):
    assert _.pad_end(*case) == expected


@parametrize(
    "case,expected",
    [
        (("abc", 5.5, "xy"), "yxyabc"),
        (("abc", 5.1), "   abc"),
        ((None, 2.5, "_"), "___"),
        (("abc", Decimal("5.5"), "xy"), "yxyabc"),
    ],
)
def test_pad_start_fractional_width(case, expected):
    assert _.pad_start(*case) == expected


@parametrize(
    "case,expected",
    [
        (("abc", 5.5, "xy"), "abcxyx"),
        (("abc", 5.1), "abc   "),
        ((None, 2.5, "_"), "___"),
        (("abc", Decimal("5.5"), "xy"), "abcxyx"),
    ],
)
def test_pad_end_fractional_width(case, expected):
    assert _.pad_end(*case) == expected


@parametrize("pad_func", [_.pad_start, _.pad_end])
@parametrize("length", [2, 3])
def test_padding_characters_are_unused_when_text_is_wide_enough(pad_func, length):
    class UnusedPadding:
        def __str__(self) -> str:
            raise AssertionError("padding characters were converted without any padding")

    assert pad_func("abc", length, UnusedPadding()) == "abc"


@parametrize("pad_func", [_.pad_start, _.pad_end])
@parametrize("padding", ["", None])
def test_padding_with_an_empty_pattern(pad_func, padding):
    assert pad_func("abc", 8, padding) == "abc"


@parametrize(
    "case,expected",
    [
        ("foo bar baz", "FooBarBaz"),
        ("foo  bar baz", "FooBarBaz"),
        ("foo__bar_baz", "FooBarBaz"),
        ("foo-_bar-_-baz", "FooBarBaz"),
        ("foo!bar,baz", "FooBarBaz"),
        ("--foo.bar;baz", "FooBarBaz"),
        ("", ""),
        (None, ""),
    ],
)
def test_pascal_case(case, expected):
    assert _.pascal_case(case) == expected


@parametrize(
    "case,expected",
    [
        ("b", "a"),
        ("B", "A"),
    ],
)
def test_predecessor(case, expected):
    assert _.predecessor(case) == expected


@parametrize(
    "case,expected",
    [
        (("Hello, world",), "..."),
        (("Hello, world", 5), "Hello..."),
        (("Hello, world", 8), "Hello..."),
        (("Hello, world", 5, " (read a lot more)"), "Hello, world"),
        (("Hello, cruel world", 15), "Hello, cruel..."),
        (("Hello", 10), "Hello"),
        (("v1 beta", 2), "v1..."),
        (("123 next", 3), "123..."),
        (("item2 next", 5), "item2..."),
        (("中文 next", 2), "中文..."),
        (("v12beta rest", 2), "..."),
        (("Fe fi fo fum", -2), "..."),
        (("Fe fi fo fum", -5), "..."),
        (("", 10), ""),
        (("",), ""),
        ((None,), ""),
    ],
)
def test_prune(case, expected):
    assert _.prune(*case) == expected


@parametrize(
    "case,expected",
    [
        (("hello world!",), '"hello world!"'),
        (("",), '""'),
        (("", None), ""),
        ((None,), '""'),
        ((None, None), ""),
        ((5,), '"5"'),
        ((5, None), "5"),
        ((-89,), '"-89"'),
        (("hello world!", "*"), "*hello world!*"),
        (("hello world!", "**"), "**hello world!**"),
        (("", "**"), "****"),
        (("hello world!", ""), "hello world!"),
        ((28, "**"), "**28**"),
        ((28, ""), "28"),
        ((2, 8), "828"),
        ((-2, 8), "8-28"),
        ((-2, -8), "-8-2-8"),
        ((-8.5, 0), "0-8.50"),
    ],
)
def test_quote(case, expected):
    assert _.quote(*case) == expected


@parametrize(
    "case,expected",
    [
        (("Hello World", "/[A-Z]/"), ["H"]),
        (("Hello World", "/[A-Z]/g"), ["H", "W"]),
        (("hello world", "/[A-Z]/i"), ["h"]),
        (("hello world", "/[A-Z]/gi"), ["h", "e", "l", "l", "o", "w", "o", "r", "l", "d"]),
        (("12345", "/[A-Z]/"), []),
    ],
)
def test_reg_exp_js_match(case, expected):
    assert _.reg_exp_js_match(*case) == expected


@parametrize(
    "case,expected",
    [
        (("Hello World", "/[A-Z]/", "!"), "!ello World"),
        (("Hello World", "/[A-Z]/g", "!"), "!ello !orld"),
        (("hello world", "/[A-Z]/i", "!"), "!ello world"),
        (("hello world", "/[A-Z]/gi", "!"), "!!!!! !!!!!"),
        (("hello world", "/[A-Z]/gi", ""), " "),
        (("hello world", "/[A-Z]/gi", None), " "),
    ],
)
def test_reg_exp_js_replace(case, expected):
    assert _.reg_exp_js_replace(*case) == expected


@parametrize(
    "case,expected",
    [
        (("foo", "o", "a"), "faa"),
        (("foo", "o", "a", False, 1), "fao"),
        (("fOO", "o", "a"), "fOO"),
        (("fOO", "o", "a", True), "faa"),
        (("", "", ""), ""),
        (("foo", "o", ""), "f"),
        (("foo", "x", "y"), "foo"),
        (("foo", "^o", "a"), "foo"),
        (("ooo", "^o", "f"), "foo"),
        (("foo", "o$", "a"), "foa"),
        (("foo", "", "a"), "afaoaoa"),
        (("foo", "", ""), "foo"),
        (("foo", "", None), "foo"),
        (("foo", None, None), "foo"),
        (("foo", None, ""), "foo"),
        (("foo", None, "a"), "foo"),
        ((54.7, 5, 6), "64.7"),
    ],
)
def test_reg_exp_replace(case, expected):
    assert _.reg_exp_replace(*case) == expected


@parametrize(
    "case,expected",
    [
        (("foo",), ""),
        (("foo", 0), ""),
        (("foo", 1), "foo"),
        (("foo", 3), "foofoofoo"),
        (("", 3), ""),
        (("", 0), ""),
        ((None, 0), ""),
        ((None, 1), ""),
    ],
)
def test_repeat(case, expected):
    assert _.repeat(*case) == expected


@parametrize(
    "case,expected",
    [
        (("foo", "o", "a"), "faa"),
        (("foo", re.compile("o"), "a"), "faa"),
        (("foo", "o", "a", False, 1), "fao"),
        (("fOO", "o", "a"), "fOO"),
        (("fOO", "o", "a", True), "faa"),
        (("", "", ""), ""),
        (("foo", "o", ""), "f"),
        (("foo", "x", "y"), "foo"),
        (("foo", "", ""), "foo"),
        (("foo", "", None), "foo"),
        (("foo", None, None), "foo"),
        (("foo", None, ""), "foo"),
        (("foo", None, "a"), "foo"),
        ((54.7, 5, 6), "64.7"),
    ],
)
def test_replace(case, expected):
    assert _.replace(*case) == expected


@parametrize(
    "case,expected",
    [
        (("a/b/c", "/", "\\"), "a\\b\\c"),
        (("a,b", ",", r"\n"), r"a\nb"),
        (("x1", "1", r"\1"), r"x\1"),
        (("x1", "1", r"\g<0>"), r"x\g<0>"),
        (("aXbx", "x", r"\d", True), r"a\db\d"),
    ],
)
def test_replace_literal_backslash(case, expected):
    assert _.replace(*case) == expected


def test_replace_literal_backslash_at_string_boundaries():
    assert _.replace_start("/a/", "/", "\\") == "\\a/"
    assert _.replace_end("/a/", "/", "\\") == "/a\\"


def test_replace_regex_group_references():
    assert _.replace("ab", "(a)(b)", r"\2\1", escape=False) == "ba"
    assert _.replace("ab", re.compile("(a)(b)"), r"\2\1") == "ba"
    assert _.replace("ab", "a", lambda match: match.group() * 2) == "aab"


@parametrize(
    "case,expected",
    [
        (("foo", "o", "a"), "foa"),
        (("foo", "f", "a"), "foo"),
    ],
)
def test_replace_end(case, expected):
    assert _.replace_end(*case) == expected


@parametrize(
    "case,expected",
    [
        (("foo", "o", "a"), "foo"),
        (("foo", "f", "a"), "aoo"),
    ],
)
def test_replace_start(case, expected):
    assert _.replace_start(*case) == expected


@parametrize(
    "text,expected",
    [("xbar", "xbar"), ("bar foo", "X foo")],
)
def test_replace_start_alternatives(text, expected):
    assert _.replace_start(text, "foo|bar", "X", escape=False) == expected


@parametrize(
    "text,expected",
    [("foox", "foox"), ("bar foo", "bar X")],
)
def test_replace_end_alternatives(text, expected):
    assert _.replace_end(text, "foo|bar", "X", escape=False) == expected


def test_replace_both_ends_alternatives():
    assert _.replace("foox", "foo|bar", "X", escape=False, from_start=True, from_end=True) == "foox"
    assert _.replace_start("bar", "(foo)|(bar)", r"\2!", escape=False) == "bar!"


@parametrize("compile_pattern", [str, re.compile])
def test_replace_anchored_inline_flags(compile_pattern):
    pattern = compile_pattern("(?x) # flags\n (?i) foo|bar # end")
    assert _.replace_start("BAR foo", pattern, "X", escape=False) == "X foo"
    assert _.replace_end("bar FOO", pattern, "X", escape=False) == "bar X"
    assert _.replace_start("xBAR", pattern, "X", escape=False) == "xBAR"
    assert _.replace_end("FOOx", pattern, "X", escape=False) == "FOOx"


def test_replace_anchored_inline_comments():
    pattern = r"(?#before)(?i)(?#escaped\)comment)foo|bar"
    assert _.replace_end("bar FOO", pattern, "X", escape=False) == "bar X"


def test_replace_end_before_final_newline():
    assert _.replace_end("foo\n", "foo", "X") == "foo\n"
    assert _.replace_end("foo\n", "\n", "X") == "fooX"


def test_replace_end_skips_empty_match_after_suffix():
    pattern = re.compile(r"\s*")
    assert _.replace_end("hello   ", pattern, "!") == "hello!"
    assert _.replace_end("hello", pattern, "!") == "hello!"


def test_replace_start_uses_only_the_first_match_at_the_prefix():
    assert _.replace_start("hello", r"(?=hello)|hello", "!", escape=False) == "!hello"


def test_replace_boundary_count_with_optional_match():
    pattern = re.compile(r"\d*")
    assert _.replace("42", pattern, "!", from_end=True, count=2) == "!"
    assert _.replace("42", pattern, "!", from_end=True, count=-1) == "42"
    assert _.replace("42", pattern, "!") == "!!"


@parametrize("compile_pattern", [str, re.compile])
def test_replace_multiline_string_boundaries(compile_pattern):
    pattern = compile_pattern("(?m)foo")
    assert _.replace_start("bar\nfoo", pattern, "X", escape=False) == "bar\nfoo"
    assert _.replace_end("foo\nbar", pattern, "X", escape=False) == "foo\nbar"
    assert _.replace_start("foo\nfoo", pattern, "X", escape=False) == "X\nfoo"
    assert _.replace_end("foo\nfoo", pattern, "X", escape=False) == "foo\nX"
    assert _.replace("foo\n", pattern, "X", escape=False, from_start=True, from_end=True) == "foo\n"


@parametrize(
    "case,expected",
    [
        (("foo  bar baz", "-"), "foo-bar-baz"),
        (("foo__bar_baz", "-"), "foo-bar-baz"),
        (("foo-_bar-_-baz", "-"), "foo-bar-baz"),
        (("foo!bar,baz", "-"), "foo-bar-baz"),
        (("--foo.bar;baz", "-"), "foo-bar-baz"),
        (("Foo Bar", "-"), "foo-bar"),
        (("foo  bar baz", "_"), "foo_bar_baz"),
        (("foo__bar_baz", "_"), "foo_bar_baz"),
        (("foo-_bar-_-baz", "_"), "foo_bar_baz"),
        (("foo!bar,baz", "_"), "foo_bar_baz"),
        (("--foo.bar;baz", "_"), "foo_bar_baz"),
        (("Foo Bar", "_"), "foo_bar"),
        (("", "_"), ""),
        ((None, "_"), ""),
    ],
)
def test_separator_case(case, expected):
    assert _.separator_case(*case) == expected


@parametrize(
    "case,expected",
    [
        (([],), ""),
        ((tuple(),), ""),
        (((None,),), ""),
        (((None, None),), ""),
        ((("", None),), ""),
        (((None, ""),), ""),
        (((None, 5),), "5"),
        (((7.88, None),), "7.88"),
        ((["", ""],), ""),
        ((["foo"],), "foo"),
        ((["foo", "bar"],), "foo and bar"),
        ((["foo", "bar", "baz"],), "foo, bar and baz"),
        ((["foo", "bar", "baz", "qux"], ", ", " or "), "foo, bar, baz or qux"),
        ((["foo", "bar", "baz", "qux"], ";", " or "), "foo;bar;baz or qux"),
        ((["foo", "bar", "baz", "qux"], 0.6, " or "), "foo0.6bar0.6baz or qux"),
        ((["foo", "bar", "baz", "qux"], 0.6, 1), "foo0.6bar0.6baz1qux"),
        ((["foo", "bar", "baz", "qux"], 0.6, None), "foo0.6bar0.6bazqux"),
        ((["foo", 23, "baz", "qux"], None, None), "foo23bazqux"),
    ],
)
def test_series_phrase(case, expected):
    assert _.series_phrase(*case) == expected


@parametrize(
    "case,expected",
    [
        (([],), ""),
        ((tuple(),), ""),
        (((None,),), ""),
        (((None, None),), ""),
        ((("", None),), ""),
        (((None, ""),), ""),
        (((None, 5),), "5"),
        (((7.88, None),), "7.88"),
        ((["", ""],), ""),
        ((["foo"],), "foo"),
        ((["foo", "bar"],), "foo and bar"),
        ((["foo", "bar", "baz"],), "foo, bar, and baz"),
        ((["foo", "bar", "baz", "qux"], ", ", " or "), "foo, bar, baz, or qux"),
        ((["foo", "bar", "baz", "qux"], ";", " or "), "foo;bar;baz; or qux"),
    ],
)
def test_series_phrase_serial(case, expected):
    assert _.series_phrase_serial(*case) == expected


@parametrize(
    "case,expected",
    [
        ("Foo Bar", "foo-bar"),
        (" foo bar ", "foo-bar"),
        ("Un éléphant à l'orée du bois", "un-elephant-a-loree-du-bois"),
        ("shouldn't couldn't wouldn't", "shouldnt-couldnt-wouldnt"),
        ("Ærøskøbing Straße", "aeroskobing-strasse"),
        ("", ""),
        (5, "5"),
        (None, ""),
    ],
)
def test_slugify(case, expected):
    assert _.slugify(case) == expected


@parametrize(
    "case,expected",
    [
        ("foo  bar baz", "foo_bar_baz"),
        ("foo__bar_baz", "foo_bar_baz"),
        ("foo-_bar-_-baz", "foo_bar_baz"),
        ("foo!bar,baz", "foo_bar_baz"),
        ("--foo.bar;baz", "foo_bar_baz"),
        ("FooBar", "foo_bar"),
        ("fooBar", "foo_bar"),
        ("你好,世界", "你好_世界"),
        ("你好(世界)", "你好_世界"),
        ("你好（世界）", "你好（世界）"),
        ("你好，世界", "你好，世界"),
        ("Σὲ γνωρίζω ἀπὸ τὴν κόψη", "σὲ_γνωρίζω_ἀπὸ_τὴν_κόψη"),
        ("แผ่นดินฮั่นเสื่อมโทรมแสนสังเวช", "แผ่นดินฮั่นเสื่อมโทรมแสนสังเวช"),
        ("いろはにほへど　ちりぬるを", "いろはにほへど_ちりぬるを"),
        (
            "나는 유리를 먹을 수 있어요. 그래도 아프지 않아요",
            "나는_유리를_먹을_수_있어요_그래도_아프지_않아요",
        ),
        ("J'peux manger d'la vitre, ça m'fa pas mal.", "jpeux_manger_dla_vitre_ca_mfa_pas_mal"),
        (
            "e peux manger du verre, ça ne me fait pas mal.",
            "e_peux_manger_du_verre_ca_ne_me_fait_pas_mal",
        ),
        ("", ""),
        (None, ""),
        (5, "5"),
    ],
)
def test_snake_case(case, expected):
    assert _.snake_case(case) == expected


@parametrize(
    "case,expected",
    [
        (("string1 string2",), ["string1", "string2"]),
        (("string", ""), ["s", "t", "r", "i", "n", "g"]),
        (("string", None), ["s", "t", "r", "i", "n", "g"]),
        (("", ""), []),
        (("", None), []),
        ((None, None), []),
        (("string1,string2", ","), ["string1", "string2"]),
    ],
)
def test_split(case, expected):
    assert _.split(*case) == expected


@parametrize(
    "case,expected",
    [
        ("foo bar baz", "Foo Bar Baz"),
        ("foo-bar-baz", "Foo Bar Baz"),
        ("Foo!#Bar's", "Foo Bars"),
        ("fooBar", "Foo Bar"),
        ("___FOO-BAR___", "FOO BAR"),
        ("XMLHttp", "XML Http"),
        ("", ""),
        (None, ""),
        (5, "5"),
    ],
)
def test_start_case(case, expected):
    assert _.start_case(case) == expected


@parametrize(
    "case,expected",
    [
        (("abc", "a"), True),
        (("abc", "b"), False),
        (("abc", "a", 0), True),
        (("abc", "a", 1), False),
        (("abc", "b", 1), True),
        (("abc", "b", 2), False),
        ((5.78, 5), True),
        (("5.78", 5), True),
        ((5.78, "5"), True),
        ((5.78, ""), True),
        ((5.78, None), True),
        ((None, None), True),
        (("", None), True),
        ((" ", None), True),
        (("abc", "c", -1), True),
        (("abc", "b", -1), False),
        (("abc", "", 4), True),
        (("abc", "", 10**100), True),
        (("abc", "a", -(10**100)), True),
        (("a\u2603b", "\u2603", 1), True),
    ],
)
def test_starts_with(case, expected):
    assert _.starts_with(*case) == expected


def test_starts_with_index_position():
    class Position:
        def __index__(self):
            return 1

    assert _.starts_with("abc", "b", Position())


def test_starts_with_preserves_string_subclass_slices():
    class CustomText(str):
        def __getitem__(self, key):
            return "custom"

        def startswith(self, target, *args):
            raise AssertionError("The sliced value should handle the prefix check")

    assert _.starts_with(CustomText("abc"), "cus", 1)


def test_starts_with_does_not_truth_test_target_subclasses():
    class Target(str):
        def __bool__(self):
            raise AssertionError("The prefix check should not test the target's truth value")

    assert _.starts_with("abc", Target("b"), 1)


@parametrize(
    "case,expected",
    [
        ('a <a href="#">link</a>', "a link"),
        (
            'a <a href="#">link</a><script>alert("hello world!")</script>',
            'a linkalert("hello world!")',
        ),
        ('<a title="a > b">link</a>', "link"),
        ("a<img alt='x > y' src='chart.png'/>b", "ab"),
        ('<span title="a > b" data-test="x > y">text</span>', "text"),
        ("a<!-- <b>old</b> -->c", "ac"),
        ("a<!--\n1 > 0\n-->c", "ac"),
        ("a < b > c", "a < b > c"),
        ("1<2 and 3>2", "1<2 and 3>2"),
        ("x <= y >= z", "x <= y >= z"),
        ("I <3 <b>this</b>", "I <3 this"),
        ("<!DOCTYPE html><p>text</p>", "text"),
        ("", ""),
        (None, ""),
    ],
)
def test_strip_tags(case, expected):
    assert _.strip_tags(case) == expected


@parametrize(
    "case,expected",
    [
        (("This_is_a_test_string", "_"), "This"),
        (("This_is_a_test_string", ""), "This_is_a_test_string"),
        (("This_is_a_test_string", " "), "This_is_a_test_string"),
        (("This_is_a_test_string", None), "This_is_a_test_string"),
        ((None, None), ""),
        ((None, "4"), ""),
        ((None, ""), ""),
    ],
)
def test_substr_left(case, expected):
    assert _.substr_left(*case) == expected


@parametrize(
    "case,expected",
    [
        (("This_is_a_test_string", "_"), "This_is_a_test"),
        (("This_is_a_test_string", ""), "This_is_a_test_string"),
        (("This_is_a_test_string", " "), "This_is_a_test_string"),
        (("This_is_a_test_string", None), "This_is_a_test_string"),
        ((None, None), ""),
        ((None, "4"), ""),
        ((None, ""), ""),
    ],
)
def test_substr_left_end(case, expected):
    assert _.substr_left_end(*case) == expected


@parametrize(
    "case,expected",
    [
        (("This_is_a_test_string", "_"), "is_a_test_string"),
        (("This_is_a_test_string", ""), "This_is_a_test_string"),
        (("This_is_a_test_string", " "), "This_is_a_test_string"),
        (("This_is_a_test_string", None), "This_is_a_test_string"),
        ((None, None), ""),
        ((None, "4"), ""),
        ((None, ""), ""),
    ],
)
def test_substr_right(case, expected):
    assert _.substr_right(*case) == expected


@parametrize(
    "case,expected",
    [
        (("This_is_a_test_string", "_"), "string"),
        (("This_is_a_test_string", ""), "This_is_a_test_string"),
        (("This_is_a_test_string", " "), "This_is_a_test_string"),
        (("This_is_a_test_string", None), "This_is_a_test_string"),
        ((None, None), ""),
        ((None, "4"), ""),
        ((None, ""), ""),
    ],
)
def test_substr_right_end(case, expected):
    assert _.substr_right_end(*case) == expected


@parametrize(
    "case,expected",
    [
        ("a", "b"),
        ("A", "B"),
    ],
)
def test_successor(case, expected):
    assert _.successor(case) == expected


@parametrize(
    "source,wrapper,expected",
    [
        ("hello world!", "*", "*hello world!*"),
        ("hello world!", "**", "**hello world!**"),
        ("", "**", "****"),
        ("hello world!", "", "hello world!"),
        (5, "1", "151"),
        (5, 1, "151"),
        ("5", 1, "151"),
        ("5", 12, "12512"),
        (5, "", "5"),
        ("", 5, "55"),
        ("", None, ""),
        (None, None, ""),
        (5, None, "5"),
    ],
)
def test_surround(source, wrapper, expected):
    assert _.surround(source, wrapper) == expected


@parametrize(
    "case,expected",
    [
        ("fOoBaR", "FoObAr"),
        ("", ""),
        (None, ""),
    ],
)
def test_swap_case(case, expected):
    assert _.swap_case(case) == expected


@parametrize(
    "case,expected",
    [
        ("foo bar baz", "Foo Bar Baz"),
        ("they're bill's friends from the UK", "They're Bill's Friends From The Uk"),
        ("", ""),
        (None, ""),
        (5, "5"),
    ],
)
def test_title_case(case, expected):
    assert _.title_case(case) == expected


@parametrize(
    "case,expected",
    [("--Foo-Bar--", "--foo-bar--"), ("fooBar", "foobar"), ("__FOO_BAR__", "__foo_bar__")],
)
def test_to_lower(case, expected):
    assert _.to_lower(case) == expected


@parametrize(
    "case,expected",
    [("--Foo-Bar--", "--FOO-BAR--"), ("fooBar", "FOOBAR"), ("__FOO_BAR__", "__FOO_BAR__")],
)
def test_to_upper(case, expected):
    assert _.to_upper(case) == expected


@parametrize(
    "case,expected",
    [
        (("  fred  ",), "fred"),
        (("-_-fred-_-", "_-"), "fred"),
        (("-_-fred-_-", None), "-_-fred-_-"),
        ((None,), ""),
        ((None, None), ""),
    ],
)
def test_trim(case, expected):
    assert _.trim(*case) == expected


@parametrize(
    "case,expected",
    [
        (("  fred  ",), "fred  "),
        (("-_-fred-_-", "_-"), "fred-_-"),
        (("-_-fred-_-", None), "-_-fred-_-"),
        ((None,), ""),
        ((None, None), ""),
    ],
)
def test_trim_start(case, expected):
    assert _.trim_start(*case) == expected


@parametrize(
    "case,expected",
    [
        (("  fred  ",), "  fred"),
        (("-_-fred-_-", "_-"), "-_-fred"),
        (("-_-fred-_-", None), "-_-fred-_-"),
        ((None,), ""),
        ((None, None), ""),
    ],
)
def test_trim_end(case, expected):
    assert _.trim_end(*case) == expected


@parametrize(
    "case,expected",
    [
        (("hi-diddly-ho there, neighborino",), "hi-diddly-ho there, neighbo..."),
        (("hi-diddly-ho there, neighborino", 24), "hi-diddly-ho there, n..."),
        (("hi-diddly-ho there, neighborino", 24, "...", " "), "hi-diddly-ho there,..."),
        (
            ("hi-diddly-ho there, neighborino", 24, "...", re.compile(",? +")),
            "hi-diddly-ho there...",
        ),
        (("hi-diddly-ho there, neighborino", 30, " [...]"), "hi-diddly-ho there, neig [...]"),
        (("123456789", 9), "123456789"),
        (("123456789", 8), "12345..."),
        (("x",), "x"),
        ((" ",), " "),
        (("",), ""),
        ((None,), ""),
    ],
)
def test_truncate(case, expected):
    assert _.truncate(*case) == expected


@parametrize(
    "text,length,omission,separator,expected",
    [
        ("helloworld", 8, "...", " ", "hello..."),
        ("hello world", 8, "...", " ", "hello..."),
        ("hello--world", 8, "...", "--", "hello..."),
        ("abcdefgh", 4, "...", " ", "a..."),
        ("abcdefgh", 5, "", " ", "abcde"),
        ("abcdefgh", 6, "~", "::", "abcde~"),
        ("\u4f60\u597d\u4e16\u754c\u6b22\u8fce", 5, "...", " ", "\u4f60\u597d..."),
    ],
)
def test_truncate_missing_string_separator(text, length, omission, separator, expected):
    assert _.truncate(text, length, omission, separator) == expected
    assert _.truncate(text, length, omission, re.compile(re.escape(separator))) == expected


@parametrize(
    "text,length,omission,separator,expected",
    [
        ("hello world again", 14, "...", " ", "hello world..."),
        ("one--two--three", 11, "...", "--", "one--two..."),
        ("one--two--three", 9, "~", "--", "one--two~"),
        ("hello world again", 11, "", " ", "hello world"),
        ("hello world again", 13, "...", " ", "hello..."),
    ],
)
def test_truncate_at_separator_boundary(text, length, omission, separator, expected):
    assert _.truncate(text, length, omission, separator) == expected
    assert _.truncate(text, length, omission, re.compile(re.escape(separator))) == expected


def test_truncate_regex_boundary_preserves_lookbehind_context():
    assert _.truncate("one two three", 10, separator=re.compile(r"(?<=\w)\s+")) == "one two..."


@parametrize(
    "length,pattern,expected",
    [(7, r"\s(?=\w)", "foo..."), (8, r"\w+$", "foo b...")],
)
def test_truncate_regex_uses_original_context(length, pattern, expected):
    assert _.truncate("foo bar baz", length, separator=re.compile(pattern)) == expected


@parametrize("length", [-1, 0, 1, 2, 3])
@parametrize("separator", [None, " ", re.compile(" ")])
def test_truncate_limit_no_longer_than_omission(length, separator):
    assert _.truncate("abcdefgh", length, separator=separator) == "..."


@parametrize(
    "case,expected",
    [
        ("abc&lt;&gt; &amp;&quot;&#39;&#96;efg", "abc<> &\"'`efg"),
        ("", ""),
        (" ", " "),
        (None, ""),
    ],
)
def test_unescape(case, expected):
    assert _.unescape(case) == expected


@parametrize(
    "case,expected",
    [
        (('"foo"',), "foo"),
        (("'foo'", "'"), "foo"),
        (('"foo',), '"foo'),
        (('foo"',), 'foo"'),
        ((" ",), " "),
        (("",), ""),
        ((None,), ""),
    ],
)
def test_unquote(case, expected):
    assert _.unquote(*case) == expected


@parametrize("delimiter", ["**", "<<<", "🙂🙂", -8])
@parametrize("text", ["hello", "", "**nested**"])
def test_unquote_round_trips_quote_with_complete_delimiter(text, delimiter):
    assert _.unquote(_.quote(text, delimiter), delimiter) == text


@parametrize(
    "text, delimiter",
    [
        ("**hello", "**"),
        ("hello**", "**"),
        ("*hello*", "**"),
        ("aaa", "aa"),
        ("*", "**"),
        ("hello", ""),
        ("hello", None),
    ],
)
def test_unquote_does_not_remove_incomplete_or_empty_delimiters(text, delimiter):
    assert _.unquote(text, delimiter) == text


def test_unquote_removes_one_delimiter_pair():
    assert _.unquote("****hello****", "**") == "**hello**"


def test_unquote_preserves_delimiter_subclass_formatting():
    class FormattedDelimiter(str):
        def __format__(self, spec):
            return "!"

    assert _.unquote("!hello!", FormattedDelimiter('"')) == "hello"


def test_unquote_preserves_text_subclass_slicing():
    class CustomSlice(str):
        def __getitem__(self, key):
            return "custom slice"

    text = CustomSlice('"hello"')
    assert _.unquote(text) is text


@parametrize(
    "case,expected",
    [  # noqa
        ("fooBar", "FOO BAR"),
        ("--foo-Bar--", "FOO BAR"),
        ("*Foo*B_a*R", "FOO B A R"),
        ("*Foo10_B*Ar", "FOO 10 B AR"),
        ('/?*Foo10/;"B*Ar', "FOO 10 B AR"),
        ('/?F@O__o10456?>.B?>";Ar', "F O O 10456 B AR"),
        ("FoO Bar", "FO O BAR"),
        ("F\n\\soO Bar", "F SO O BAR"),
        ("Foo1054665Bar", "FOO 1054665 BAR"),
    ],
)
def test_upper_case(case, expected):
    assert _.upper_case(case) == expected


@parametrize(
    "case,expected",
    [("foobar", "Foobar"), ("Foobar", "Foobar"), ("1foobar", "1foobar"), (";foobar", ";foobar")],
)
def test_upper_first(case, expected):
    assert _.upper_first(case) == expected


@parametrize(
    "paths",
    [
        ("/", "/"),
        ("/", "", "/"),
        ("/", "/", "/"),
        ("/", ["/"]),
    ],
)
def test_url_joins_root_paths_to_root(paths):
    assert _.url(*paths) == "/"
    assert _.url(*paths, a=1) == "/?a=1"


@parametrize(
    "case,expected",
    [
        ({"args": [""], "kwargs": {}}, ""),
        ({"args": ["/"], "kwargs": {}}, "/"),
        ({"args": ["http://github.com"], "kwargs": {}}, "http://github.com"),
        ({"args": ["http://github.com:80"], "kwargs": {}}, "http://github.com:80"),
        (
            {"args": ["http://github.com:80", "pydash", "issues/"], "kwargs": {}},
            "http://github.com:80/pydash/issues/",
        ),
        ({"args": ["/foo", "bar", "/baz", "/qux/"], "kwargs": {}}, "/foo/bar/baz/qux/"),
        ({"args": ["/foo/bar"], "kwargs": {"a": 1, "b": "two"}}, "/foo/bar?a=1&b=two"),
        ({"args": ["/foo/bar?x=5"], "kwargs": {"a": 1, "b": "two"}}, "/foo/bar?x=5&a=1&b=two"),
        (
            {"args": ["/foo/bar?x=5", "baz?z=3"], "kwargs": {"a": 1, "b": "two"}},
            "/foo/bar/baz?x=5&a=1&b=two&z=3",
        ),
        (
            {"args": ["/foo/bar?x=5", "baz?z=3"], "kwargs": {"a": [1, 2], "b": "two"}},
            "/foo/bar/baz?x=5&a=1&a=2&b=two&z=3",
        ),
        (
            {"args": ["/foo#bar", "baz"], "kwargs": {"a": [1, 2], "b": "two"}},
            "/foo?a=1&a=2&b=two#bar/baz",
        ),
        (
            {"args": ["/foo", "baz#bar"], "kwargs": {"a": [1, 2], "b": "two"}},
            "/foo/baz?a=1&a=2&b=two#bar",
        ),
    ],
)
def test_url(case, expected):
    result = _.url(*case["args"], **case["kwargs"])

    r_scheme, r_netloc, r_path, r_query, r_fragment = urlsplit(result)
    e_scheme, e_netloc, e_path, e_query, e_fragment = urlsplit(expected)

    assert r_scheme == e_scheme
    assert r_netloc == e_netloc
    assert r_path == e_path
    assert set(parse_qsl(r_query)) == set(parse_qsl(e_query))
    assert r_fragment == e_fragment


@parametrize(
    "case,expected",
    [
        (
            {"args": ["https://example.com/path?a=&b=1"], "kwargs": {}},
            "https://example.com/path?a=&b=1",
        ),
        ({"args": ["/foo?flag"], "kwargs": {}}, "/foo?flag="),
        (
            {"args": ["/foo?tag=first&tag=&tag=last"], "kwargs": {}},
            "/foo?tag=first&tag=&tag=last",
        ),
        ({"args": ["/foo?=value&empty="], "kwargs": {}}, "/foo?=value&empty="),
        (
            {"args": ["/foo?x=", "bar?y="], "kwargs": {"z": ""}},
            "/foo/bar?z=&x=&y=",
        ),
        ({"args": ["/foo"], "kwargs": {"a": ""}}, "/foo?a="),
    ],
)
def test_url_blank_query_values(case, expected):
    assert _.url(*case["args"], **case["kwargs"]) == expected


@parametrize(
    "paths,expected",
    [
        (("//cdn.example.com", "js", "app.js"), "//cdn.example.com/js/app.js"),
        (("//cdn.example.com/assets/", "main.css"), "//cdn.example.com/assets/main.css"),
        (("", "//cdn.example.com", "", "app.js"), "//cdn.example.com/app.js"),
        ((["//cdn.example.com/assets"], "theme.css"), "//cdn.example.com/assets/theme.css"),
        (("//[2001:db8::1]:8443", "image.png"), "//[2001:db8::1]:8443/image.png"),
        (("//cdn.example.com",), "//cdn.example.com"),
    ],
)
def test_url_preserves_scheme_relative_authorities(paths, expected):
    result = _.url(*paths, version="1")
    assert result == expected + "?version=1"
    assert urlsplit(result).netloc == urlsplit(expected).netloc


@parametrize(
    "paths,expected",
    [
        (
            ("https://en.wikipedia.org/wiki", "Category:Physics"),
            "https://en.wikipedia.org/wiki/Category:Physics",
        ),
        (("/users", "ID:42", "Posts"), "/users/ID:42/Posts"),
        (("/wiki", " Category:Physics"), "/wiki/Category:Physics"),
        (("/wiki", "\x00Category:Physics"), "/wiki/Category:Physics"),
        (("/wiki", "Cat\tegory:CATEGORY:Physics"), "/wiki/Category:CATEGORY:Physics"),
        (("/redirect", "HTTPS://example.com/a"), "/redirect/HTTPS://example.com/a"),
        (("HTTPS://example.com", "a"), "https://example.com/a"),
    ],
)
def test_url_preserves_case_of_segments_with_colon(paths, expected):
    assert _.url(*paths) == expected


@parametrize(
    "case,expected",
    [  # noqa
        ("hello world!", ["hello", "world"]),  # noqa
        ("hello_world", ["hello", "world"]),
        ("hello!@#$%^&*()_+{}|:\"<>?-=[]\\;\\,.'/world", ["hello", "world"]),
        ("hello 12345 world", ["hello", "12345", "world"]),
        ("enable 24h format", ["enable", "24", "h", "format"]),
        ("tooLegit2Quit", ["too", "Legit", "2", "Quit"]),
        ("xhr2Request", ["xhr", "2", "Request"]),
        ("foo😀bar", ["foo", "😀", "bar"]),
        ("😀😀", ["😀", "😀"]),
        ("a👍🏽b", ["a", "👍🏽", "b"]),
        ("x🇮🇳y", ["x", "🇮🇳", "y"]),
        ("a👨‍👩‍👧b", ["a", "👨‍👩‍👧", "b"]),
        ("1😀", ["1", "😀"]),
        (" ", []),
        ("", []),
        (None, []),
    ],
)
def test_words(case, expected):
    assert _.words(case) == expected


@parametrize(
    "function,expected",
    [
        (_.camel_case, "foo😀Bar"),
        (_.kebab_case, "foo-😀-bar"),
        (_.snake_case, "foo_😀_bar"),
        (_.start_case, "Foo 😀 Bar"),
        (_.lower_case, "foo 😀 bar"),
        (_.upper_case, "FOO 😀 BAR"),
    ],
)
def test_case_functions_split_an_emoji(function, expected):
    assert function("foo😀bar") == expected


@parametrize(
    "case,expected",
    [
        ("enable 24h format", "enable24HFormat"),
    ],
)
def test_word_cycle(case, expected):
    actual = _.chain(case).camel_case().kebab_case().snake_case().start_case().camel_case().value()

    assert actual == expected


@parametrize(
    "function,text,delimiter,expected",
    [
        (_.substr_left_end, "prefix", "pre", ""),
        (_.substr_left_end, "same", "same", ""),
        (_.substr_right, "suffix", "fix", ""),
        (_.substr_right, "same", "same", ""),
        (_.substr_left_end, "pre-middle-pre", "pre", "pre-middle-"),
        (_.substr_right, "fix-middle-fix", "fix", "-middle-fix"),
        (_.substr_left_end, "text", "missing", "text"),
        (_.substr_right, "text", "missing", "text"),
    ],
)
def test_substr_preserves_empty_matches(function, text, delimiter, expected):
    assert function(text, delimiter) == expected


@parametrize(
    "text,pattern,expected",
    [
        ("one\ntwo", "/^two/m", ["two"]),
        ("one\ntwo", r"/^\w+/gm", ["one", "two"]),
        ("one\nTWO", "/^two/im", ["TWO"]),
        ("a\nb", "/a.b/s", ["a\nb"]),
        ("a\nb a\nb", "/a.b/gs", ["a\nb", "a\nb"]),
        ("one\ntwo", "/^two/", []),
        ("a\nb", "/a.b/", []),
    ],
)
def test_js_regex_line_flags(text, pattern, expected):
    assert _.reg_exp_js_match(text, pattern) == expected
    assert _.words(text, pattern) == expected


def test_js_regex_line_flags_in_replacement():
    assert _.reg_exp_js_replace("one\ntwo", "/^two/m", "X") == "one\nX"
    assert _.reg_exp_js_replace("a\nb", "/a.b/s", "X") == "X"


@parametrize(
    "text,pattern,expected",
    [
        ("ab ab", "/(a)b/g", ["ab", "ab"]),
        ("ab ab", "/(a)(b)/g", ["ab", "ab"]),
        ("ab b", "/(a)?b/g", ["ab", "b"]),
        ("ab ab", "/(?:a)b/g", ["ab", "ab"]),
        ("ab", "/(z)/g", []),
    ],
)
def test_global_js_regex_returns_complete_matches(text, pattern, expected):
    assert _.reg_exp_js_match(text, pattern) == expected
    assert _.words(text, pattern) == expected


@parametrize("replace_func", [_.replace, _.replace_start, _.replace_end])
def test_replace_compiled_pattern_ignore_case(replace_func):
    pattern = re.compile("a.b", re.DOTALL)
    assert replace_func("A\nB", pattern, "matched", ignore_case=True) == "matched"
    assert replace_func("A\nB", pattern, "matched") == "A\nB"
    assert pattern.flags & re.IGNORECASE == 0


@parametrize("ignore_case", [False, True])
def test_replace_reuses_compiled_flags(ignore_case, capsys):
    pattern = re.compile("a.b", re.DEBUG | re.IGNORECASE)
    capsys.readouterr()
    original_flags = pattern.flags
    assert _.replace("A B", pattern, "matched", ignore_case=ignore_case) == "matched"
    assert capsys.readouterr().out == ""
    assert pattern.flags == original_flags


# lodash truncates a fractional position or length with toInteger
@parametrize(
    "func,args,expected",
    [
        (_.starts_with, ("abcde", "c", 2.5), True),
        (_.starts_with, ("abcde", "a", 0.5), True),
        (_.ends_with, ("abcde", "c", 3.5), True),
        (_.ends_with, ("abcde", "e", 4.9), False),
        (_.truncate, ("hello world foo", 8.5), "hello..."),
        (_.truncate, ("hello", 5.5), "hello"),
    ],
)
def test_fractional_position_or_length_is_truncated(func, args, expected):
    assert func(*args) == expected
