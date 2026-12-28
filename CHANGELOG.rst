.. _changelog:

Changelog
=========

Unreleased
----------

- Check the items of a tuple, or of another sequence such as a ``deque``, in ``is_increasing``, ``is_decreasing``, ``is_strictly_increasing``, ``is_strictly_decreasing`` and ``is_monotone``. Only a list was looked into and anything else counted as a single value, so ``is_increasing((3, 1, 2))`` returned ``True``.
- Keep a list as a list in ``pick`` and ``pick_by`` when a path has its index as a plain number. ``pick({"a": [{"b": 1}]}, "a.0.b")`` returned ``{"a": {"0": {"b": 1}}}`` instead of ``{"a": [{"b": 1}]}``, which ``"a[0].b"`` already gave.
- Keep the integer keys of a dict in ``pick`` and ``pick_by``. ``pick({"a": {1: "x"}}, "a.1")`` returned ``{"a": {"1": "x"}}``, and ``"a[1]"`` returned ``{"a": [None, "x"]}``, a list padded up to the key. Both now return ``{"a": {1: "x"}}``.
- Stop matching an empty property value such as ``[]`` or ``{}`` with ``None``, a string or a number in ``is_match``, ``is_match_with``, ``matches``, ``matches_property`` and object predicates, as in lodash. ``filter_([{"tags": None}, {"tags": []}], {"tags": []})`` returned both records.
- Sample from the values of a mapping in ``sample`` and ``sample_size``, as ``shuffle`` does, instead of raising ``KeyError`` or ``TypeError``. Sets and other non-sequence iterables are sampled from their elements as well.
- Speed up ``set_`` and the other path writers. ``constant`` no longer makes each call inspect its signature, and the next container type is read from the path token instead of through ``get``.
- Speed up ``difference`` and ``intersection`` of long lists of strings and integers by looking values up in a set. ``difference`` of two lists of 4000 integers took seconds.
- Write and remove through the integer key that ``get`` reads in ``set_``, ``set_with``, ``update``, ``update_with`` and ``unset``. ``update({"a": {1: 5}}, "a.1", lambda v: v + 1)`` added a ``"1"`` key next to ``1``, ``set_({1: {"x": 0}}, "1.y", 2)`` left the same dict under both keys, and ``unset({1: 5}, "1")`` returned ``False``.
- Truncate a fractional position, index or length in ``starts_with``, ``ends_with``, ``includes``, ``index_of`` and ``truncate``, as lodash does, instead of raising ``TypeError``. ``starts_with("abcde", "c", 2.5)`` now returns ``True`` and ``truncate("hello world foo", 8.5)`` returns ``"hello..."``.
- Truncate a fractional size, count or index in ``chunk``, ``fill``, ``slice_``, ``sample_size`` and ``times``, as lodash does, instead of raising ``TypeError``. ``chunk([1, 2, 3, 4, 5], 2.5)`` now returns ``[[1, 2], [3, 4], [5]]``.
- Truncate a fractional depth in ``flatten_depth``, as lodash does. The depth was counted down by one per level and never reached zero, so ``flatten_depth([1, [2, [3]]], 1.5)`` flattened every level and returned ``[1, 2, 3]`` instead of ``[1, 2, [3]]``.
- Truncate a fractional precision in ``round_``, ``floor`` and ``ceil``, as lodash does. The value was scaled by a fractional power of ten, so ``floor(1.2345, 2.5)`` returned ``1.2332882874656679`` instead of ``1.23``.
- Pad to the next whole character for a fractional length in ``pad_start`` and ``pad_end``, as ``pad`` already does, instead of raising ``TypeError``. ``pad_start("abc", 5.5, "xy")`` and ``pad_end("abc", 5.5, "xy")`` now return ``"yxyabc"`` and ``"abcxyx"``. A ``Decimal`` length works in all three functions.
- Truncate a fractional count in ``take`` and ``drop``, as ``take_right`` and ``drop_right`` already do. ``take([1, 2, 3], 1.5)`` returned ``[1, 2]`` and ``drop([1, 2, 3], 1.5)`` returned ``[3]``, rounding the count up instead of down to one element.
- Compare independently constructed cyclic containers in ``is_equal`` and ``is_equal_with`` instead of raising ``RecursionError``. Two separate self-referential lists or dicts with matching values now compare equal, while differing values elsewhere in the cycle still compare unequal.
- Pass only the element to text and conversion functions with options, such as ``trim``, ``slugify`` and ``parse_int``, when they are used as iteratees. The index was read as the first option, so ``map_(["10", "10", "10"], parse_int)`` returned ``[10, None, 2]`` and ``map_([" a "], trim)`` raised ``TypeError``.
- Pass both values to ``round_``, ``floor`` and ``ceil`` in ``zip_with`` and the reduce functions, so ``zip_with([1.234], [1], round_)`` rounds to one decimal place.
- Resolve a deep path in ``result``, as ``get`` does, instead of only looking up a single key. ``result({"a": [{"b": {"c": lambda: 3}}]}, "a[0].b.c")`` returned ``None`` instead of ``3``, and a list path such as ``["a", 0, "b", "c"]`` raised ``TypeError``. A key that is present as-is, such as a dotted dict key, still wins over reading it as a path. A callable is invoked at every step of the path, as in lodash, so ``result({"a": lambda: {"b": 1}}, "a.b")`` is ``1``, and an empty path gives the default instead of the object itself.
- Return ``None`` from ``sample`` for an empty collection, as ``head``, ``last`` and ``nth`` do for missing elements, instead of raising ``IndexError`` from ``random.choice``.
- Remove the requested items when ``omit`` or ``omit_by`` is given several paths into the same nested list. Each removal shifted the indexes of the next one, so ``omit({"a": [1, 2, 3]}, "a[0]", "a[1]")`` returned ``{"a": [2]}`` instead of ``{"a": [3]}``.
- Insert a replacement as it is in ``replace``, ``replace_start`` and ``replace_end`` when ``pattern`` is escaped. Its backslashes were read as regular expression escapes, so ``replace("a/b", "/", "\\")`` raised ``re.error``. Pass ``escape=False`` or a compiled pattern to use escapes and group references.
- Report the signed infinity for a downward vertical line in ``slope`` and ``NaN`` for identical points, instead of ``inf`` for every pair of points that share an x coordinate. ``slope((0, 10), (0, 0))`` returned ``inf`` and ``slope((1, 1), (1, 1))`` returned ``inf`` instead of ``nan``.
- Return exact multiples from ``ceil``, ``floor`` and ``round_`` for integers at a negative precision, and from ``round_`` for floats. ``ceil(600000, -5)`` returned ``700000.0`` and ``floor(10**11, -11)`` returned ``0.0``.
- Preserve the case of path segments that contain a colon in ``url``, so ``url("/wiki", "Category:Physics")`` no longer returns ``"/wiki/category:Physics"``.
- Return ``False`` from ``includes`` for incompatible targets and out-of-range byte values in ``bytes`` and ``bytearray``.
- Compare equal primitives by value in ``eq`` instead of by identity alone, so runtime-built values such as ``int("1000")`` and ``float("nan")`` compare equal to themselves. Containers still compare by identity and cross-type comparisons such as ``eq(1, True)`` remain ``False``.
- Treat ``None`` as ``0`` in ``add``, as ``subtract``, ``multiply`` and ``divide`` already treat it as their identity default, instead of raising ``TypeError``. Numeric strings are converted to numbers instead of being concatenated.
- Pass the original parent object as the third argument to nested ``clone_deep_with`` customizers, consistent with ``clone_with``.
- Compare identical builtin containers without recursing in ``is_equal``, so self-referential containers and shared cyclic children no longer raise ``RecursionError``.
- Avoid converting integer widths to floats in ``pad``, so an empty padding pattern still returns the input unchanged at widths larger than the float range.
- Group and index the values of a mapping in ``group_by``, ``key_by`` and ``nest``, as other collection functions such as ``count_by`` do. They iterated over its keys. (**breaking change**)
- Speed up ``escape`` on plain strings by replacing each kind of HTML character in bulk.
- Create a ``dict`` instead of raising ``IndexError`` when ``set_`` or ``update_with`` is given a negative bracket index into a missing value, such as ``set_({}, "a[-1]", 5)``.
- Sort in descending order for a ``"desc"`` entry in the ``orders`` of ``order_by``. It was read as true, so the key was sorted in ascending order.
- Keep the arguments of a ``memoize`` call alive while its result is cached. The default cache key contains the address of an object without its own ``repr``, so a new object at a reused address got the result of a different one.
- Let ``join`` consume iterables without testing their truth value.
- Recover finite ``mean_by`` results when summing finite values returned by an iteratee overflows, without evaluating the iteratee again.
- Clarify ``scale``'s proportional formula, signed-input behavior, and input requirements. A positive ``maximum`` is not an upper bound for all-negative inputs.
- Compare two sets by their elements in ``is_match`` and ``is_match_with``, including when filtering collections with object predicates. A nonempty set never matched, not even an equal one.
- Accept ``Decimal`` numbers in ``zscore`` instead of raising ``TypeError``.
- Skip a ``None`` source in ``assign``, ``assign_with`` and ``defaults``, as ``merge`` does, instead of raising an error.
- Return a large float unchanged from ``round_`` at a positive precision when it has nothing to round. The result was scaled by a power of ten and back, so ``round_(1e21, 2)`` returned ``9.999999999999999e+20``.
- Return ``True`` from ``is_nan`` for NaN itself, both as ``float`` and as ``Decimal``. Only values without a numeric type were recognized.
- Remove the entire tag in ``strip_tags`` when a quoted attribute contains ``>``.
- Avoid copying the remaining text in positioned ``starts_with`` checks when both the text and nonempty prefix are plain strings.
- Return ``False`` from ``includes`` when the target is not a string and the collection is a string, instead of raising ``TypeError``.
- Drop the minus sign from ``number_format`` when a negative number rounds to zero, so ``number_format(-0.4)`` returns ``'0'`` instead of ``'-0'``.
- Remove a whole HTML comment in ``strip_tags``. A comment with a ``>`` or a tag in it left its text and ``-->`` behind.
- Avoid copying the bounded prefix of a plain string in ``ends_with``.
- Return ``lower`` from ``clamp`` for every number when the bounds are reversed, instead of a result that depends on the number.
- Recover finite ``scale`` results when mixed integer/float arithmetic overflows while converting an integer.
- Keep collection iteratee arguments out of keyword-only and keyword-bound parameters in ``curry`` and ``curry_right``.
- Truncate fractional and exponential strings in ``to_integer`` without rounding their integer part through a float.
- Split an emoji from the words around it in ``words`` and the case functions built on it, such as ``kebab_case`` and ``start_case``, as Lodash does. Emoji were not recognized, so ``foo😀bar`` was one word.
- Keep the letters of an ordinal such as ``1st`` or ``2nd`` in lower case in ``camel_case``.
- Evaluate long lazy chains without reaching Python's recursion limit.
- Preserve positional-only callback arguments when ``partial`` or ``partial_right`` binds a keyword with the same name through ``**kwargs``.
- Convert all mapping values to a list in ``to_list``, consistently with plain dictionaries.
- Keep existing lazy chains independent when a saved chain method is called again.
- Accept iterable values in the ``zip_object`` type signature and sequence values in ``zip_object_deep``, including their chaining signatures.
- Return ``"/"`` from ``url`` when every path is the root, such as ``url("/", "/")``, instead of an empty string.
- Preserve finite ``zscore`` results when subtracting the mean overflows.
- Round finite floats at extreme precision without scale overflow or division by zero.
- Recover finite ``scale`` results when the intermediate ratio overflows or underflows.
- Preserve tiny standard deviations when squared deviations underflow.
- Accept sized collections without a boolean truth value in ``variance`` and ``std_deviation``.
- Preserve finite ``mean`` and default ``mean_by`` results when summing finite floats overflows.
- Support negative rounding precision for ``Decimal`` values in ``ceil``, ``floor``, and ``round_``.
- Avoid context-dependent scaling of ``Decimal`` values at zero and positive rounding precision.
- Recover representable ``std_deviation`` results when intermediate squared deviations overflow for finite built-in numbers.
- Accept source mappings without a ``copy`` method in ``assign`` and ``assign_with``.
- Forward keyword arguments named ``self`` through function wrappers instead of colliding with the wrapper's receiver.
- Search integer values in ``last_index_of`` ranges arithmetically and support lengths larger than ``sys.maxsize``.
- Include every input array's element type in the result annotations of ``union_with``.
- Preserve finite values in ``to_number`` when scaling for rounding would overflow.
- Preserve exact multiples when ``to_number`` rounds down at a negative precision.
- Keep an escaped backslash (``\\``) that comes right before a ``.`` path delimiter as part of the key in ``to_path`` and deep path functions such as ``get`` and ``set_``, instead of dropping it.
- Require literal mapping keys in partial matches instead of matching missing numeric strings against integer keys, including when filtering collections with object predicates.
- Limit temporary strings in ``pad``, ``pad_start``, and ``pad_end`` to the needed padding.
- Avoid intermediate floating-point overflow in ``slope`` for finite coordinates.
- Include iterables and mapping values in the ``std_deviation`` type signature.
- Infer the positional arity of callable instances and class constructors correctly in ``curry`` and ``curry_right`` without counting an implicit receiver.
- Stop consuming iterables in ``nth`` once a nonnegative index has been reached.
- Transliterate letters like ``ß``, ``æ``, ``ø`` and ``Ł`` in ``slugify`` through ``deburr`` instead of dropping them.
- Search values in generic mappings with ``includes`` and respect the start offset.
- Support ``deque`` inputs in ``includes`` with positive and negative start offsets.
- Support ``range`` objects in ``index_of``, including when a start index is supplied.
- Merge nested mutable mappings in place instead of replacing their existing contents, including ``UserDict`` and ``ChainMap``, and apply deep defaults and customizers to their entries.
- Allow sort directions in ``order_by`` to be iterables without a truth value.
- Stop ``partial`` and ``partial_right`` wrappers from accepting a positional iteratee argument in a slot that a keyword argument already binds, so ``map_`` passes the element instead of an index into the bound parameter.
- Forward keyword arguments unchanged through ``over_args``.
- Fix bug in ``random`` where float bounds spanning more than the maximum finite float (e.g. ``random(-1e308, 1e308)``) could return ``inf`` or ``nan`` instead of a value within the bounds.
- Convert Latin Extended-A letters and remove combining diacritical marks in ``deburr`` to match lodash behavior.
- Reject nonpositive window sizes in ``moving_mean`` with a ``ValueError``.
- Treat non-callable ``items`` and ``iteritems`` attributes as data when iterating over objects.
- Avoid rewriting immutable parent entries in ``clone_deep_with`` when the customizer delegates to default copying.
- Preserve literal mapping keys in ``map_values_deep`` callback paths and parse the optional path prefix only once.
- Return the original collection from ``nest`` when the grouping property list is empty.
- Keep negative ``ary`` limits uncapped under Python optimization.
- Stop evaluating the ``drop_while`` predicate after the first retained item.
- Keep numeric strings and integer keys distinct when merging or assigning deep defaults.
- Leave the object unchanged when setting, updating, or unsetting an empty path.
- Preserve exact integer digits in ``number_format`` without conversion through floating point.
- Evaluate ``find_last_key`` predicates from right to left and stop at the first match.
- Keep ``debounce`` maximum waits and ``throttle`` intervals stable across system clock changes.
- Type ``unzip_with`` without an iteratee as returning variable-length column tuples.
- Allow empty ``flow`` and ``flow_right`` pipelines to be used as iteratees without raising ``IndexError`` during argument inspection.
- Keep top-level iterator criteria reusable in ``matches`` and ``matches_property`` predicates without consuming them eagerly.
- Fix ``to_list`` swallowing ``TypeError`` raised while consuming an iterable rather than propagating the original failure.
- Pass only the element to builtin methods such as ``str.strip``, ``str.split``, and ``str.splitlines`` used as iteratees instead of filling their optional arguments with the index, key, or collection.
- Serialize overlapping ``once`` calls across threads while preserving exception retries.
- Fix ``unzip`` tuple overloads and generated chain signatures to describe variable-length columns rather than input row shapes.
- Preserve character order in multi-character number_format grouping separators.
- Honor custom ``intersection_with`` comparisons when distinct inputs compare equal under ordinary equality.
- Use logarithmic key evaluation in ``sorted_index_by`` and ``sorted_last_index_by`` instead of copying and sorting all keys. Inputs must be sorted by the iteratee.
- Preserve z-score translation invariance for large integer observations.
- Preserve arithmetic result types in mean, mean_by, and moving_mean.
- Accept distinct uniqueness criterion types in ``sorted_uniq_by`` and its chain wrapper.
- Return an empty single-item ``slice_`` for negative indexes before the start of a sequence.
- Fixed float-list ``power`` exponent types for direct and chained calls.
- Pass both the accumulator and the value to builtin reducers such as ``operator.add``, ``max``, and ``math.gcd`` in ``reduce_``, ``reduce_right``, ``reductions``, ``reductions_right``, ``zip_with``, and ``unzip_with``.
- Compare literal dictionary keys in ``is_equal_with`` instead of interpreting them as paths.
- Scale extreme finite values without overflowing or underflowing the scale factor.
- Preserve original sequence indexes in ``reduce_right`` and ``reductions_right`` callbacks instead of numbering the reversed values again.
- Preserve repeated argument indexes in ``rearg`` instead of silently dropping duplicates.
- Avoid an infinite median when adding two finite floating-point middle values overflows.
- Preserve numeric return types, including Decimal, in median and its chain wrapper.
- Apply clone customizations to object attributes without requiring item assignment.
- Preserve leaf values in ``map_values_deep`` when its optional iteratee is omitted or ``None``.
- Keep positional iteratee arguments when partials bind keyword-only or variable keyword arguments.
- Infer callable return types in ``invoke_map`` and its chain wrapper.
- Deduplicate single-array ``xor_with`` results using positional or keyword comparators.
- Honor multiline and dot-all flags in JavaScript-style regex matching and replacement.
- Pass each element to ``partial`` and ``partial_right`` wrappers of ``round_``, ``floor``, and ``ceil`` when they are used as iteratees.
- Preserve custom removal criteria throughout ``pull_all_by`` and ``pull_all_with``.
- Return complete global JavaScript-style regex matches when capture groups are present.
- Use zero as the other bound when ``random`` receives a single bound, as documented.
- Invoke false-valued ``retry`` exception callbacks instead of silently skipping them.
- Process many arrays in ``xor``, ``xor_by``, and ``xor_with`` without exceeding the Python recursion limit.
- Deduplicate single-array results in ``intersection``, ``intersection_by``, and ``intersection_with``, honoring positional and keyword comparison rules.
- Preserve digits and uncased letters at word boundaries in ``prune`` (#349).
- Keep all arrays in ``zip_with`` when no optional iteratee is supplied.
- Compute ``chunk`` counts with exact integer arithmetic for large sizes and sequences.
- Propagate customizer exceptions from nested ``is_match_with`` comparisons instead of silently reporting a nonmatch.
- Return ``True`` when ``is_equal_with`` falls back to comparing equal empty containers, including empty containers nested in other values.
- Deduplicate ``xor_with`` results with the supplied comparator.
- Honor positive and negative ``from_index`` offsets in ``includes`` for dictionaries.
- Use generic mapping values in ``sort_by``, ``max_by``, and ``min_by``.
- Keep ``clone_deep_with`` customizations inside the copied graph, preserving the input, shared mutable children, cycles, and deep-copied mapping keys.
- Honor false-valued callable customizers in ``assign_with``, ``set_with``, and ``update_with`` instead of testing their truth value.
- Treat empty source sequences as no-ops in ``assign`` and ``assign_with`` instead of raising ``IndexError``.
- Remove the complete delimiter in ``unquote`` so it round-trips multi-character and string-coercible delimiters accepted by ``quote``.
- Allow debounced callbacks to start another burst without deadlocking or resetting that burst's timer and maximum-wait deadline.
- Return ``None`` for infinite numeric inputs to ``parse_int`` instead of leaking ``OverflowError``.
- Preserve arguments without a corresponding transform in ``over_args`` instead of raising ``IndexError``.
- Fix ``every`` and ``some`` ignoring predicate index/key and collection arguments, iterating over mapping keys instead of values, and ignoring false-valued predicates.
- Sort values rather than keys in ``order_by`` for generic mappings.
- Preserve empty matched results in ``substr_left_end`` and ``substr_right``.
- Fix ``sort`` ignoring false-valued comparators and accepting both a comparator and a key when either callable is false-valued.
- Check literal property keys in ``conforms`` and ``conforms_to`` without interpreting them as paths.
- Preserve literal property keys in ``pick_by`` when using a callable or the default predicate.
- Fix ``reduce_right`` and ``reductions_right`` traversing mappings in the wrong order or reducing keys.
- Fix anchored string replacements applying anchors to only one regular-expression alternative.
- Fix ``shuffle`` returning keys instead of values for generic mappings.
- Fix ``matches_property`` matching absent paths against ``None`` or empty patterns.
- Honor custom comparisons and iteratees in difference helpers when input values compare equal.
- Fix ``xor`` returning duplicate values for one array and ``xor_by`` deduplicating without its iteratee.
- Preserve large integer values in ``to_integer`` and return ``0`` for infinite inputs.
- Fix ``range_`` and ``range_right`` losing precision or overflowing for large integer bounds.
- Honor false-valued iteratees in ``sorted_index_by`` and ``sorted_last_index_by``.
- Fix ``reduce_`` rejecting mappings when no initial accumulator is provided.
- Fix ``intersection_with`` returning duplicates when distinct values match under its comparator.
- Fix ``truncate`` dropping an extra character when the string separator is not found.
- Fix ``throttle`` dropping calls during the wait period: invoke once on the trailing edge with the latest arguments. Trailing invocations run in a daemon timer thread.
- Fix ``nth`` returning ``None`` for iterables that are not sequences, such as generators, sets and ``zip`` objects, despite being annotated to accept any iterable.
- Fix ``splice`` deletion and insertion positions for negative and out-of-range start indexes.
- Fix ``xor``, ``xor_by``, and ``xor_with`` rejecting declared iterable inputs such as generators and tuples. Thanks MbappeWU_!
- Fix ``number_format`` inserting an order separator after the minus sign for negative numbers whose integer digit count is a multiple of 3 (e.g. ``-999`` became ``-,999``).
- Fix ``retry`` accumulating ``jitter`` into the base delay so that it compounded and was scaled on later attempts. Jitter is now applied only to each individual sleep.
- Fix ``retry`` raising a ``scale`` error message for an invalid ``max_delay``.
- Fix ``floor`` and ``ceil`` returning off-by-one-unit results for float inputs when ``precision`` is given, due to float error when scaling by a power of 10 (e.g. ``floor(0.29, 2)`` returned ``0.28`` and ``ceil(1.1, 2)`` returned ``1.11``).
- Prevent access to object paths that leak module globals.
- ``parse_int`` now defaults to base 10 instead of inferring base 16 for any hex-parseable string (e.g. ``parse_int("10")`` now returns ``10``, not ``16``). Base 16 is inferred only for strings that aren't valid decimal, such as ``"0x1f"`` or ``"ff"``. (**breaking change**)
- Keep text such as ``a < b > c`` in ``strip_tags``. A ``<`` that is not followed by a letter, ``/``, ``!`` or ``?`` does not start a tag, but everything from it to the next ``>`` was removed.


v8.1.0 (2026-08-29)
-------------------

- Support iterables in ``take_while`` and ``drop_while``. Thanks ``Sai Asish Y``!
- Guard all dunder-path access on objects. Thanks gaoflow_!
- Fix flattening nested iterables. Thanks gaoflow_!
- Fix ``StopIteration`` leak in ``iterintersperse`` on empty iterable. Thanks gaoflow_!
- Fix ``in_range`` to support reversed ranges where ``start`` is greater than ``end`` by swapping the bounds, matching lodash's documented ``_.inRange`` behavior (e.g. ``in_range(-3, -2, -6)`` now returns ``True``). Thanks gaoflow_!
- Round large finite floating-point values without overflowing during decimal scaling.
- Fix ``floor``, ``ceil``, and ``round_`` passing index as precision when used as iteratees. Thanks gaoflow_!
- Fix ``debounce`` to delay execution until after ``wait`` milliseconds of quiet instead of invoking immediately on the first call. Thanks SeaStarDeng_!
- Fix ``to_list`` returning a ``dict_values`` view instead of a list for dicts. Thanks HarperZ9_!
- Fix ``chunk`` to return empty list when size is less than 1. Thanks santhreal_!
- Fix mishandling of out-of-range indexes in ``pull_at``. Thanks santhreal_!
- Fix ``mean``, ``mean_by``, and ``median`` to return ``NaN`` on empty collections. Thanks santhreal_!
- Fix ``last_index_of`` missing a match at index 0. Thanks uttam12331_!
- Fix empty key handling in deep paths. Thanks CodingFeng101_!


v8.0.6 (2026-01-17)
-------------------

- Prevent access to object paths containing ``__globals__`` or ``__builtins__`` in ``invoke()``. Attempting to access these keys will raise a ``KeyError``.


v8.0.5 (2025-01-17)
-------------------

- Fix bug that could result in passing too many arguments to callback functions when the callback contained a var-keyword or keyword-only arguments.


v8.0.4 (2024-11-04)
-------------------

- Fix bug in ``zip_object`` and ``zip_object_deep`` where an empty list for keys/values would cause an exception instead of returning an empty dict.


v8.0.3 (2024-07-22)
-------------------

- Specify explicit type parameters for all type annotations. Thanks DeviousStoat_!


v8.0.2 (2024-07-21)
-------------------

- Fix typing issue in ``map_`` for compatability with ``chain``. Thanks DeviousStoat_!


v8.0.1 (2024-04-26)
-------------------

- Fix issue where too many arguments were passed to stdlib's ``operator.attrgetter``, ``operator.itemgetter``, and ``operator.methodcaller`` when instances of those classes were used as callbacks to functions like ``map_``, ``filter_``, etc. due to a bug introduced in Python 3.12.3 and 3.11.9 that reported an incorrect signature for those ``operator`` class instances.


v8.0.0 (2024-03-26)
-------------------

- Add functions (Thanks DeviousStoat_!):

  - ``apply`` (previously named ``thru``)
  - ``apply_catch``
  - ``apply_if``
  - ``apply_if_not_none``
  - ``eq_cmp``
  - ``gt_cmp``
  - ``gte_cmp``
  - ``in_range_cmp``
  - ``is_equal_cmp``
  - ``is_equal_with_cmp``
  - ``is_instance_of_cmp``
  - ``is_match_cmp``
  - ``is_match_with_cmp``
  - ``is_monotone_cmp``
  - ``lt_cmp``
  - ``lte_cmp``

- Rename function ``thru`` to ``apply``. Thanks DeviousStoat_! (**breaking change**)
- Changed ``zip_``, ``unzip``, ``zip_with``, ``unzip_with`` and ``to_pairs`` to accept iterables of tuples instead of lists and return lists of tuples instead of lists of lists. Thanks DeviousStoat_! (**breaking change**)
- Fixed bug in ``divide``, ``multiply``, and ``subtract`` that returned the wrong result when ``0`` was used as one of the operation values. Thanks DeviousStoat_!


v7.0.7 (2024-01-27)
-------------------

- Fix bug in function wrappers that incorrectly computed the number of arguments the wrapped function could handle. Thanks DeviousStoat_!
- Fix bug in ``set_`` where the incorrect object type, list instead of dict, was initialized on class attributes. Thanks DeviousStoat_!
- Drop support for Python 3.7.


v7.0.6 (2023-07-29)
-------------------

- Fix typing for chaining interface for methods that use varargs. Thanks DeviousStoat_!


v7.0.5 (2023-07-06)
-------------------

- Fix typing for ``find_index`` and ``find_last_index`` by allowing ``predicate`` argument to be callback shorthand values. Thanks DeviousStoat_!


v7.0.4 (2023-06-02)
-------------------

- Exclude incompatible ``typing-extensions`` version ``4.6.0`` from install requirements. Incompatibility was fixed in ``4.6.1``.


v7.0.3 (2023-05-04)
-------------------

- Fix typing for ``difference_by``, ``intersection_by``, ``union_by``, ``uniq_by``, and ``xor_by`` by allowing ``iteratee`` argument to be `Any`. Thanks DeviousStoat_!


v7.0.2 (2023-04-27)
-------------------

- Fix issue where using ``pyright`` as a type checker with ``reportPrivateUsage=true`` would report errors that objects are not exported from ``pydash``. Thanks DeviousStoat_!


v7.0.1 (2023-04-13)
-------------------

- Fix missing install dependency, ``typing-extensions``, for package.


v7.0.0 (2023-04-11)
-------------------

- Add type annotations to package. Raise an issue for any typing issues at https://github.com/dgilland/pydash/issues. Thanks DeviousStoat_! (**breaking change**)
- Change behavior of ``to_dict`` to not using ``dict()`` internally. Previous behavior would be for something like ``to_dict([["k", "v"], ["x", "y"]])`` to return ``{"k": "v", "x": "y"}`` (equivalent to calling ``dict(...)``) but ``to_dict([["k"], ["v"], ["x"], ["y"]])`` would return ``{0: ["x"], 1: ["v"], 2: ["x"], 3: ["y"]}``. The new behavior is to always return iterables as dictionaries with their indexes as keys like ``{0: ["k", "v"], 1: ["x", "y"]}``. This is consistent with how iterable objects are iterated over and means that ``to_dict`` will have more reliable output. (**breaking change**)
- Change behavior of ``slugify`` to remove single-quotes from output. Instead of ``slugify("the cat's meow") == "the-cat's-meow"``, the new behavior is to return ``"the-cats-meow"``. (**breaking change**)
- Add support for negative indexes in ``get`` path keys. Thanks bl4ckst0ne_!


v6.0.2 (2023-02-23)
-------------------

- Only prevent access to object paths containing ``__globals__`` or ``__builtins__`` instead of all dunder-methods for non-dict/list objects.


v6.0.1 (2023-02-20)
-------------------

- Fix exception raised due to mishandling of non-string keys in functions like ``get()`` for non-dict/list objects that used integer index references like ``"[0]"``.


v6.0.0 (2023-01-28)
-------------------

- Prevent access to object paths containing dunder-methods in functions like ``get()`` for non-dict/list objects. Attempting to access dunder-methods using get-path keys will raise a ``KeyError`` (e.g. ``get(SomeClass(), '__init__'`` will raise). Access to dict keys are unaffected (e.g. ``get({"__init__": True}, "__init__")`` will return ``True``). (**breaking change**)
- Add support for Python 3.11.
- Drop support for Python 3.6 (**breaking change**)


v5.1.2 (2022-11-30)
-------------------

- Remove unnecessary type check and conversion for ``exceptions`` argument in ``pydash.retry``.


v5.1.1 (2022-09-23)
-------------------

- Add support for Python 3.10.
- Fix timing assertion issue in test for ``pydash.delay`` where it could fail on certain environments.


v5.1.0 (2021-10-02)
-------------------

- Support matches-style callbacks on non-dictionary objects that are compatible with ``pydash.get`` in functions like ``pydash.find``.


v5.0.2 (2021-07-15)
-------------------

- Fix compatibility issue between ``pydash.py_`` / ``pydash._`` and ``typing.Protocol`` + ``typing.runtime_checkable`` that caused an exception to be raised for ``isinstance(py_, SomeRuntimeCheckableProtocol)``.


v5.0.1 (2021-06-27)
-------------------

- Fix bug in ``merge_with`` that prevented custom iteratee from being used when recursively merging. Thanks weineel_!


v5.0.0 (2021-03-29)
-------------------

- Drop support for Python 2.7. (**breaking change**)
- Improve Unicode word splitting in string functions to be inline with Lodash. Thanks mervynlee94_! (**breaking change**)

  - ``camel_case``
  - ``human_case``
  - ``kebab_case``
  - ``lower_case``
  - ``pascal_case``
  - ``separator_case``
  - ``slugify``
  - ``snake_case``
  - ``start_case``
  - ``upper_case``

- Optimize regular expression constants used in ``pydash.strings`` by pre-compiling them to regular expression pattern objects.


v4.9.3 (2021-03-03)
-------------------

- Fix regression introduced in ``v4.8.0`` that caused ``merge`` and ``merge_with`` to raise an exception when passing ``None`` as the first argument.


v4.9.2 (2020-12-24)
-------------------

- Fix regression introduced in ``v4.9.1`` that broke ``pydash.get`` for dictionaries and dot-delimited keys that reference integer dict-keys.


v4.9.1 (2020-12-14)
-------------------

- Fix bug in ``get/has`` that caused ``defaultdict`` objects to get populated on key access.


v4.9.0 (2020-10-27)
-------------------

- Add ``default_to_any``. Thanks gonzalonaveira_!
- Fix mishandling of key names containing ``\.`` in ``set_``, ``set_with``, and ``update_with`` where the ``.`` was not treated as a literal value within the key name. Thanks zhaowb_!


v4.8.0 (2020-06-13)
-------------------

- Support attribute based setters like ``argparse.Namespace`` in ``set_``, ``set_with``, ``update``, and ``update_with``.
- Fix exception in ``order_by`` when ``None`` used as a sort key. Thanks elijose55_!
- Fix behavior of ``pick_by`` to return the passed in argument when only one argument given. Previously, an empty dictionary was returned. Thanks elijose55_!
- Officially support Python 3.8.


v4.7.6 (2019-11-20)
-------------------

Bug Fixes
+++++++++

- Fix handling of ``Sequence``, ``Mapping``, and ``namedtuple`` types in ``get`` so that their attributes aren't accessed during look-up. Thanks jwilson8767_!


v4.7.5 (2019-05-21)
-------------------

Bug Fixes
+++++++++

- Fix handling of string and byte values in ``clone_with`` and ``clone_deep_with`` when a customizer is used.
- Fix handling of non-indexable iterables in ``find`` and ``find_last``.


v4.7.4 (2018-11-14)
-------------------

Bug Fixes
+++++++++

- Raise an explicit exception in ``set_``, ``set_with``, ``update``, and ``update_with`` when an object cannot be updated due to that object or one of its nested objects not being subscriptable.


v4.7.3 (2018-08-07)
-------------------

Bug Fixes
+++++++++

- Fix bug in ``spread`` where arguments were not being passed to wrapped function properly.


v4.7.1 (2018-08-03)
-------------------

New Features
++++++++++++

- Modify ``to_dict`` to first try to convert using ``dict()`` before falling back to using ``pydash.helpers.iterator()``.


v4.7.0 (2018-07-26)
-------------------

Misc
++++

- Internal code optimizations.


v4.6.1 (2018-07-16)
-------------------

Misc
++++

- Support Python 3.7.


v4.6.0 (2018-07-10)
-------------------

Misc
++++

- Improve performance of the following functions for large datasets:

  - ``duplicates``
  - ``sorted_uniq``
  - ``sorted_uniq_by``
  - ``union``
  - ``union_by``
  - ``union_with``
  - ``uniq``
  - ``uniq_by``
  - ``uniq_with``
  - ``xor``
  - ``xor_by``
  - ``xor_with``


v4.5.0 (2018-03-20)
-------------------

New Features
++++++++++++

- Add ``jitter`` argument to ``retry``.


v4.4.1 (2018-03-14)
-------------------

New Features
++++++++++++

- Add ``attempt`` argument to ``on_exception`` callback in ``retry``. New function signature is ``on_exception(exc, attempt)`` (previously was ``on_exception(exc)``). All arguments to ``on_exception`` callback are now optional.


v4.4.0 (2018-03-13)
-------------------

New Features
++++++++++++

- Add ``retry`` decorator that will retry a function multiple times if the function raises an exception.


v4.3.3 (2018-03-02)
-------------------

Bug Fixes
+++++++++

- Fix regression in ``v4.3.2`` introduced by the support added for callable class callbacks that changed the handling of callbacks that could not be inspected. Prior to ``v4.3.2``, these callbacks would default to being passed a single callback argument, but with ``v4.3.2`` these callbacks would be passed the full set of callback arguments which could result an exception being raised due to the callback not supporting that many arguments.


v4.3.2 (2018-02-06)
-------------------

Bug Fixes
+++++++++

- Fix issue in ``defaults_deep`` where sources with non-dict values would raise an exception due to assumption that object was always a dict.
- Fix issue in ``curry`` where too many arguments would be passed to the curried function when evaluating function if too many arguments used in last function call.
- Workaround issue in Python 2.7 where callable classes used as callbacks were always passed the full count of arguments even when the callable class only accept a subset of arguments.


v4.3.1 (2017-12-19)
-------------------

Bug Fixes
+++++++++

- Fix ``set_with`` so that callable values are not called when being set. This bug also impacted the following functions by proxy:

  - ``pick``
  - ``pick_by``
  - ``set_``
  - ``transpose``
  - ``zip_object_deep``


v4.3.0 (2017-11-22)
-------------------

New Features
++++++++++++

- Add ``nest``.
- Wrap non-iterables in a list in ``to_list`` instead of raising an exception. Thanks efenka_!
- Add ``split_strings`` argument to ``to_list`` to control whether strings are coverted to a list (``split_strings=True``) or wrapped in a list (``split_strings=False``). Default is ``split_strings=True``. Thanks efenka_!


v4.2.1 (2017-09-08)
-------------------

Bug Fixes
+++++++++

- Ensure that ``to_path`` always returns a ``list``.
- Fix ``get`` to work with path values other than just strings, integers, and lists.


v4.2.0 (2017-09-08)
-------------------

New Features
++++++++++++

- Support more iterator "hooks" in ``to_dict`` so non-iterators that expose an ``items()``, ``iteritems()``, or has ``__dict__`` attributes will be converted using those methods.
- Support deep paths in ``omit`` and ``omit_by``. Thanks beck3905_!
- Support deep paths in ``pick`` and ``pick_by``. Thanks beck3905_!

Bug Fixes
+++++++++

- Fix missing argument passing to matched function in ``cond``.
- Support passing a single list of pairs in ``cond`` instead of just pairs as separate arguments.


v4.1.0 (2017-06-09)
-------------------

New Features
++++++++++++

- Officially support Python 3.6.
- Add ``properties`` function that returns list of path values for an object.
- Add ``replace_end``.
- Add ``replace_start``.
- Make ``iteratee`` support ``properties``-style callback when a ``tuple`` is passed.
- Make ``replace`` accept ``from_start`` and ``from_end`` arguments to limit replacement to start and/or end of string.

Bug Fixes
+++++++++

- None


v4.0.4 (2017-05-31)
-------------------

New Features
++++++++++++

- None

Bug Fixes
+++++++++

- Improve performance of ``get``. Thanks shaunpatterson_!


v4.0.3 (2017-04-20)
-------------------

New Features
++++++++++++

- None

Bug Fixes
+++++++++

- Fix regression in ``get`` where ``list`` and ``dict`` objects had attributes returned when a key was missing but the key corresponded to an attribute name. For example, ``pydash.get({}, 'update')`` would return ``{}.update()`` instead of ``None``. Previous behavior was that only item-access was allowed for ``list`` and ``dict`` which has been restored.
- Fix regression in ``invoke``/``invoke_map`` where non-attributes could be invoked. For example, ``pydash.invoke({'items': lambda: 1}, 'items')`` would return ``1`` instead of ``dict_items([('a', 'items')])``. Previous behavior was that only attribute methods could be invoked which has now been restored.


v4.0.2 (2017-04-04)
-------------------

New Features
++++++++++++

- None

Bug Fixes
+++++++++

- Fix regression in ``intersection``, ``intersection_by``, and ``intersection_with`` introduced in ``v4.0.0`` where the a single argument supplied to intersection should return the same argument value instead of an empty list.

Backwards-Incompatibilities
+++++++++++++++++++++++++++

- None


v4.0.1 (2017-04-04)
-------------------

New Features
++++++++++++

- Make ``property_`` work with deep path strings.

Bug Fixes
+++++++++

- Revert removal of ``deep_pluck`` and rename to ``pluck``. Previously, ``deep_pluck`` was removed and ``map_`` was recommended as a replacement. However, ``deep_pluck`` (now defined as ``pluck``) functionality is not supported by ``map_`` so the removal ``pluck`` was reverted.

Backwards-Incompatibilities
+++++++++++++++++++++++++++

- Remove ``property_deep`` (use ``property_``).


.. _changelog-v4.0.0:

v4.0.0 (2017-04-03)
-------------------

New Features
++++++++++++

- Add ``assign_with``.
- Add ``clamp``.
- Add ``clone_deep_with``.
- Add ``clone_with``.
- Add ``cond``. Thanks bharadwajyarlagadda_!
- Add ``conforms``.
- Add ``conforms_to``.
- Add ``default_to``. Thanks bharadwajyarlagadda_!
- Add ``difference_by``.
- Add ``difference_with``.
- Add ``divide``. Thanks bharadwajyarlagadda_!
- Add ``eq``. Thanks bharadwajyarlagadda_!
- Add ``flat_map``.
- Add ``flat_map_deep``.
- Add ``flat_map_depth``.
- Add ``flatten_depth``.
- Add ``flip``. Thanks bharadwajyarlagadda_!
- Add ``from_pairs``. Thanks bharadwajyarlagadda_!
- Add ``intersection_by``.
- Add ``intersection_with``.
- Add ``invert_by``.
- Add ``invoke_map``.
- Add ``is_equal_with``. Thanks bharadwajyarlagadda_!
- Add ``is_match_with``.
- Add ``is_set``. Thanks bharadwajyarlagadda_!
- Add ``lower_case``. Thanks bharadwajyarlagadda_!
- Add ``lower_first``. Thanks bharadwajyarlagadda_!
- Add ``max_by``.
- Add ``mean_by``.
- Add ``merge_with``.
- Add ``min_by``.
- Add ``multiply``. Thanks bharadwajyarlagadda_!
- Add ``nth``. Thanks bharadwajyarlagadda_!
- Add ``nth_arg``. Thanks bharadwajyarlagadda_!
- Add ``omit_by``.
- Add ``over``. Thanks bharadwajyarlagadda_!
- Add ``over_every``. Thanks bharadwajyarlagadda_!
- Add ``over_some``. Thanks bharadwajyarlagadda_!
- Add ``pick_by``.
- Add ``pull_all``. Thanks bharadwajyarlagadda_!
- Add ``pull_all_by``.
- Add ``pull_all_with``.
- Add ``range_right``. Thanks bharadwajyarlagadda_!
- Add ``sample_size``. Thanks bharadwajyarlagadda_!
- Add ``set_with``.
- Add ``sorted_index_by``.
- Add ``sorted_index_of``. Thanks bharadwajyarlagadda_!
- Add ``sorted_last_index_by``.
- Add ``sorted_last_index_of``.
- Add ``sorted_uniq``. Thanks bharadwajyarlagadda_!
- Add ``sorted_uniq_by``.
- Add ``stub_list``. Thanks bharadwajyarlagadda_!
- Add ``stub_dict``. Thanks bharadwajyarlagadda_!
- Add ``stub_false``. Thanks bharadwajyarlagadda_!
- Add ``stub_string``. Thanks bharadwajyarlagadda_!
- Add ``stub_true``. Thanks bharadwajyarlagadda_!
- Add ``subtract``. Thanks bharadwajyarlagadda_!
- Add ``sum_by``.
- Add ``to_integer``.
- Add ``to_lower``. Thanks bharadwajyarlagadda_!
- Add ``to_path``. Thanks bharadwajyarlagadda_!
- Add ``to_upper``. Thanks bharadwajyarlagadda_!
- Add ``unary``.
- Add ``union_by``. Thanks bharadwajyarlagadda_!
- Add ``union_with``. Thanks bharadwajyarlagadda_!
- Add ``uniq_by``.
- Add ``uniq_with``.
- Add ``unset``.
- Add ``update``.
- Add ``update_with``.
- Add ``upper_case``. Thanks bharadwajyarlagadda_!
- Add ``upper_first``. Thanks bharadwajyarlagadda_!
- Add ``xor_by``.
- Add ``xor_with``.
- Add ``zip_object_deep``.
- Make function returned by ``constant`` ignore extra arguments when called.
- Make ``get`` support attribute access within path.
- Make ``iteratee`` treat an integer argument as a string path (i.e. ``iteratee(1)`` is equivalent to ``iteratee('1')`` for creating a path accessor function).
- Make ``intersection`` work with unhashable types.
- Make ``range_`` support decrementing when ``start`` argument is greater than ``stop`` argument.
- Make ``xor`` maintain sort order of supplied arguments.

Bug Fixes
+++++++++

- Fix ``find_last_key`` so that it iterates over object in reverse.

Backwards-Incompatibilities
+++++++++++++++++++++++++++

- Make ``add`` only support two argument addition. (**breaking change**)
- Make ``difference`` return duplicate values from first argument and maintain sort order. (**breaking change**)
- Make ``invoke`` work on objects instead of collections. Use ``invoke_map`` for collections. (**breaking change**)
- Make ``set_`` support mixed ``list``/``dict`` defaults within a single object based on whether key or index path substrings used. (**breaking change**)
- Make ``set_`` modify object in place. (**breaking change**)
- Only use ``merge`` callback result if result is not ``None``. Previously, result from callback (if provided) was used unconditionally. (**breaking change**)
- Remove functions: (**breaking change**)

  - ``deep_pluck`` (no alternative) [**UPDATE:** ``deep_pluck`` functionality restored as ``pluck`` in ``v4.0.1``]
  - ``mapiter`` (no alternative)
  - ``pluck`` (use ``map_``)
  - ``update_path`` (use ``update`` or ``update_with``)
  - ``set_path`` (use ``set_`` or ``set_with``)

- Remove aliases: (**breaking change**)

  - ``all_`` (use ``every``)
  - ``any_`` (use ``some``)
  - ``append`` (use ``push``)
  - ``average`` and ``avg`` (use ``mean`` or ``mean_by``)
  - ``callback`` (use ``iteratee``)
  - ``cat`` (use ``concat``)
  - ``collect`` (use ``map_``)
  - ``contains`` (use ``includes``)
  - ``curve`` (use ``round_``)
  - ``deep_get`` and ``get_path`` (use ``get``)
  - ``deep_has`` and ``has_path`` (use ``has``)
  - ``deep_prop`` (use ``property_deep``)
  - ``deep_set`` (use ``set_``)
  - ``detect`` and ``find_where`` (use ``find``)
  - ``each`` (use ``for_each``)
  - ``each_right`` (use ``for_each_right``)
  - ``escape_re`` (use ``escape_reg_exp``)
  - ``explode`` (use ``split``)
  - ``extend`` (use ``assign``)
  - ``first`` (use ``head``)
  - ``foldl`` (use ``reduce``)
  - ``foldr`` (use ``reduce_right``)
  - ``for_own`` (use ``for_each``)
  - ``for_own_right`` (use ``for_each_right``)
  - ``implode`` (use ``join``)
  - ``is_bool`` (use ``is_boolean``)
  - ``is_int`` (use ``is_integer``)
  - ``is_native`` (use ``is_builtin``)
  - ``is_num`` (use ``is_number``)
  - ``is_plain_object`` (use ``is_dict``)
  - ``is_re`` (use ``is_reg_exp``)
  - ``js_match`` (use ``reg_exp_js_match``)
  - ``js_replace`` (use ``reg_exp_js_replace``)
  - ``keys_in`` (use ``keys``)
  - ``moving_average`` and ``moving_avg`` (use ``moving_mean``)
  - ``object_`` (use ``zip_object``)
  - ``pad_left`` (use ``pad_start``)
  - ``pad_right`` (use ``pad_end``)
  - ``pipe`` (use ``flow``)
  - ``pipe_right`` and ``compose`` (use ``flow_right``)
  - ``prop`` (use ``property_``)
  - ``prop_of`` (use ``property_of``)
  - ``pow_`` (use ``power``)
  - ``re_replace`` (use ``reg_exp_replace``)
  - ``rest`` (use ``tail``)
  - ``select`` (use ``filter_``)
  - ``sigma`` (use ``std_deviation``)
  - ``sort_by_all`` and ``sort_by_order`` (use ``order_by``)
  - ``trim_left`` (use ``trim_start``)
  - ``trim_right`` (use ``trim_right``)
  - ``trunc`` (use ``truncate``)
  - ``underscore_case`` (use ``snake_case``)
  - ``unique`` (use ``uniq``)
  - ``values_in`` (use ``values``)
  - ``where`` (use ``filter_``)

- Rename functions: (**breaking change**)

  - ``deep_map_values`` to ``map_values_deep``
  - ``deep_property`` to ``property_deep``
  - ``include`` to ``includes``
  - ``index_by`` to ``key_by``
  - ``mod_args`` to ``over_args``
  - ``moving_average`` to ``moving_mean``
  - ``pairs`` to ``to_pairs``

- Remove ``callback`` argument from: (**breaking change**)

  - ``assign``. Moved to ``assign_with``.
  - ``clone`` and ``clone_deep``. Moved to ``clone_with`` and ``clone_deep_with``.
  - ``is_match``. Moved to ``is_match_with``.
  - ``max_`` and ``min_``. Moved to ``max_by`` and ``min_by``.
  - ``omit``. Moved to ``omit_by``.
  - ``pick``. Moved to ``pick_by``.
  - ``sorted_index``. Moved to ``sorted_index_by``.
  - ``sum_``. Moved to ``sum_by``.
  - ``uniq``/``unique``. Moved to ``uniq_by``.

- Renamed ``callback`` argument to ``predicate``: (**breaking change**)

  - ``drop_right_while``
  - ``drop_while``
  - ``every``
  - ``filter_``
  - ``find``
  - ``find_key``
  - ``find_last``
  - ``find_index``
  - ``find_last_index``
  - ``find_last_key``
  - ``partition``
  - ``reject``
  - ``remove``
  - ``some``
  - ``take_right_while``
  - ``take_while``

- Renamed ``callback`` argument to ``iteratee``: (**breaking change**)

  - ``count_by``
  - ``duplicates``
  - ``for_each``
  - ``for_each_right``
  - ``for_in``
  - ``for_in_right``
  - ``group_by``
  - ``key_by``
  - ``map_``
  - ``map_keys``
  - ``map_values``
  - ``map_values_deep``
  - ``mapcat``
  - ``median``
  - ``reduce_``
  - ``reduce_right``
  - ``reductions``
  - ``reductions_right``
  - ``sort_by``
  - ``times``
  - ``transform``
  - ``unzip_with``
  - ``zip_with``
  - ``zscore``

- Rename ``comparison`` argument in ``sort`` to ``comparator``.
- Rename ``index`` and ``how_many`` arguments in ``splice`` to ``start`` and ``count``.
- Remove ``multivalue`` argument from ``invert``. Feature moved to ``invert_by``. (**breaking change**)


v3.4.8 (2017-01-05)
-------------------

- Make internal function inspection methods work with Python 3 annotations. Thanks tgriesser_!


v3.4.7 (2016-11-01)
-------------------

- Fix bug in ``get`` where an iterable default was iterated over instead of being returned when an object path wasn't found. Thanks urbnjamesmi1_!


v3.4.6 (2016-10-31)
-------------------

- Fix bug in ``get`` where casting a string key to integer resulted in an uncaught exception instead of the default value being returned instead. Thanks urbnjamesmi1_!


v3.4.5 (2016-10-16)
-------------------

- Add optional ``default`` parameter to ``min_`` and ``max_`` functions that is used when provided iterable is empty.
- Fix bug in ``is_match`` where comparison between an empty ``source`` argument returned ``None`` instead of ``True``.


v3.4.4 (2016-09-06)
-------------------

- Shallow copy each source in ``assign``/``extend`` instead of deep copying.
- Call ``copy.deepcopy`` in ``merge`` instead of the more resource intensive ``clone_deep``.


v3.4.3 (2016-04-07)
-------------------

- Fix minor issue in deep path string parsing so that list indexing in paths can be specified as ``foo[0][1].bar`` instead of ``foo.[0].[1].bar``. Both formats are now supported.


v3.4.2 (2016-03-24)
-------------------

- Fix bug in ``start_case`` where capitalized characters after the first character of a word where mistakenly cast to lower case.


v3.4.1 (2015-11-03)
-------------------

- Fix Python 3.5, inspect, and  pytest compatibility issue with ``py_`` chaining object when doctest run on ``pydash.__init__.py``.


v3.4.0 (2015-09-22)
-------------------

- Optimize callback system for performance.

  - Explicitly store arg count on callback for ``pydash`` generated callbacks where the arg count is known. This avoids the costly ``inspect.getargspec`` call.
  - Eliminate usage of costly ``guess_builtin_argcount`` which parsed docstrings, and instead only ever pass a single argument to a builtin callback function.

- Optimize ``get``/``set`` so that regex parsing is only done when special characters are contained in the path key whereas before, all string paths were parsed.
- Optimize ``is_builtin`` by checking for ``BuiltinFunctionType`` instance and then using ``dict`` look up table instead of a ``list`` look up.
- Optimize ``is_match`` by replacing call to ``has`` with a ``try/except`` block.
- Optimize ``push``/``append`` by using a native loop instead of callback mapping.


v3.3.0 (2015-07-23)
-------------------

- Add ``ceil``.
- Add ``defaults_deep``.
- Add ``floor``.
- Add ``get``.
- Add ``gt``.
- Add ``gte``.
- Add ``is_iterable``.
- Add ``lt``.
- Add ``lte``.
- Add ``map_keys``.
- Add ``method``.
- Add ``method_of``.
- Add ``mod_args``.
- Add ``set_``.
- Add ``unzip_with``.
- Add ``zip_with``.
- Make ``add`` support adding two numbers if passed in positionally.
- Make ``get`` main definition and ``get_path`` its alias.
- Make ``set_`` main definition and ``deep_set`` its alias.


v3.2.2 (2015-04-29)
-------------------

- Catch ``AttributeError`` in ``helpers.get_item`` and return default value if set.


v3.2.1 (2015-04-29)
-------------------

- Fix bug in ``reduce_right`` where collection was not reversed correctly.


v3.2.0 (2015-03-03)
-------------------

- Add ``sort_by_order`` as alias of ``sort_by_all``.
- Fix ``is_match`` to not compare ``obj`` and ``source`` types using ``type`` and instead use ``isinstance`` comparisons exclusively.
- Make ``sort_by_all`` accept an ``orders`` argument for specifying the sort order of each key via boolean ``True`` (for ascending) and ``False`` (for descending).
- Make ``words`` accept a ``pattern`` argument to override the default regex used for splitting words.
- Make ``words`` handle single character words better.


v3.1.0 (2015-02-28)
-------------------

- Add ``fill``.
- Add ``in_range``.
- Add ``matches_property``.
- Add ``spread``.
- Add ``start_case``.
- Make callbacks support ``matches_property`` style as ``[key, value]`` or ``(key, value)``.
- Make callbacks support shallow ``property`` style callbacks as ``[key]`` or ``(key,)``.


.. _changelog-v3.0.0:

v3.0.0 (2015-02-25)
-------------------

- Add ``ary``.
- Add ``chars``.
- Add ``chop``.
- Add ``chop_right``.
- Add ``clean``.
- Add ``commit`` method to ``chain`` that returns a new chain with the computed ``chain.value()`` as the initial value of the chain.
- Add ``count_substr``.
- Add ``decapitalize``.
- Add ``duplicates``.
- Add ``has_substr``.
- Add ``human_case``.
- Add ``insert_substr``.
- Add ``is_blank``.
- Add ``is_bool`` as alias of ``is_boolean``.
- Add ``is_builtin``, ``is_native``.
- Add ``is_dict`` as alias of ``is_plain_object``.
- Add ``is_int`` as alias of ``is_integer``.
- Add ``is_match``.
- Add ``is_num`` as alias of ``is_number``.
- Add ``is_tuple``.
- Add ``join`` as alias of ``implode``.
- Add ``lines``.
- Add ``number_format``.
- Add ``pascal_case``.
- Add ``plant`` method to ``chain`` that returns a cloned chain with a new initial value.
- Add ``predecessor``.
- Add ``property_of``, ``prop_of``.
- Add ``prune``.
- Add ``re_replace``.
- Add ``rearg``.
- Add ``replace``.
- Add ``run`` as alias of ``chain.value``.
- Add ``separator_case``.
- Add ``series_phrase``.
- Add ``series_phrase_serial``.
- Add ``slugify``.
- Add ``sort_by_all``.
- Add ``strip_tags``.
- Add ``substr_left``.
- Add ``substr_left_end``.
- Add ``substr_right``.
- Add ``substr_right_end``.
- Add ``successor``.
- Add ``swap_case``.
- Add ``title_case``.
- Add ``truncate`` as alias of ``trunc``.
- Add ``to_boolean``.
- Add ``to_dict``, ``to_plain_object``.
- Add ``to_number``.
- Add ``underscore_case`` as alias of ``snake_case``.
- Add ``unquote``.
- Fix ``deep_has`` to return ``False`` when ``ValueError`` raised during path checking.
- Fix ``pad`` so that it doesn't over pad beyond provided length.
- Fix ``trunc``/``truncate`` so that they handle texts shorter than the max string length correctly.
- Make the following functions work with empty strings and ``None``: (**breaking change**) Thanks k7sleeper_!

  - ``camel_case``
  - ``capitalize``
  - ``chars``
  - ``chop``
  - ``chop_right``
  - ``class_case``
  - ``clean``
  - ``count_substr``
  - ``decapitalize``
  - ``ends_with``
  - ``join``
  - ``js_replace``
  - ``kebab_case``
  - ``lines``
  - ``quote``
  - ``re_replace``
  - ``replace``
  - ``series_phrase``
  - ``series_phrase_serial``
  - ``starts_with``
  - ``surround``

- Make callback invocation have better support for builtin functions and methods. Previously, if one wanted to pass a builtin function or method as a callback, it had to be wrapped in a lambda which limited the number of arguments that would be passed it. For example, ``_.each([1, 2, 3], array.append)`` would fail and would need to be converted to ``_.each([1, 2, 3], lambda item: array.append(item)``. That is no longer the case as the non-wrapped method is now supported.
- Make ``capitalize`` accept ``strict`` argument to control whether to convert the rest of the string to lower case or not. Defaults to ``True``.
- Make ``chain`` support late passing of initial ``value`` argument.
- Make ``chain`` not store computed ``value()``. (**breaking change**)
- Make ``drop``, ``drop_right``, ``take``, and ``take_right`` have default ``n=1``.
- Make ``is_indexed`` return ``True`` for tuples.
- Make ``partial`` and ``partial_right`` accept keyword arguments.
- Make ``pluck`` style callbacks support deep paths. (**breaking change**)
- Make ``re_replace`` accept non-string arguments.
- Make ``sort_by`` accept ``reverse`` parameter.
- Make ``splice`` work with strings.
- Make ``to_string`` convert ``None`` to empty string. (**breaking change**)
- Move ``arrays.join`` to ``strings.join``. (**breaking change**)
- Rename ``join``/``implode``'s second parameter from ``delimiter`` to ``separator``. (**breaking change**)
- Rename ``split``/``explode``'s second parameter from ``delimiter`` to ``separator``. (**breaking change**)
- Reorder function arguments for ``after`` from ``(n, func)`` to ``(func, n)``. (**breaking change**)
- Reorder function arguments for ``before`` from ``(n, func)`` to ``(func, n)``. (**breaking change**)
- Reorder function arguments for ``times`` from ``(n, callback)`` to ``(callback, n)``. (**breaking change**)
- Reorder function arguments for ``js_match`` from ``(reg_exp, text)`` to ``(text, reg_exp)``. (**breaking change**)
- Reorder function arguments for ``js_replace`` from ``(reg_exp, text, repl)`` to ``(text, reg_exp, repl)``. (**breaking change**)
- Support iteration over class instance properties for non-list, non-dict, and non-iterable objects.


v2.4.2 (2015-02-03)
-------------------

- Fix ``remove`` so that array is modified after callback iteration.


v2.4.1 (2015-01-11)
-------------------

- Fix ``kebab_case`` so that it casts string to lower case.


v2.4.0 (2015-01-07)
-------------------

- Add ``ensure_ends_with``. Thanks k7sleeper_!
- Add ``ensure_starts_with``. Thanks k7sleeper_!
- Add ``quote``. Thanks k7sleeper_!
- Add ``surround``. Thanks k7sleeper_!


v2.3.2 (2014-12-10)
-------------------

- Fix ``merge`` and ``assign``/``extend`` so they apply ``clone_deep`` to source values before assigning to destination object.
- Make ``merge`` accept a callback as a positional argument if it is last.


v2.3.1 (2014-12-07)
-------------------

- Add ``pipe`` and ``pipe_right`` as aliases of ``flow`` and ``flow_right``.
- Fix ``merge`` so that trailing ``{}`` or ``[]`` don't overwrite previous source values.
- Make ``py_`` an alias for ``_``.


v2.3.0 (2014-11-10)
-------------------

- Support ``type`` callbacks (e.g. ``int``, ``float``, ``str``, etc.) by only passing a single callback argument when invoking the callback.
- Drop official support for Python 3.2. Too many testing dependencies no longer work on it.


v2.2.0 (2014-10-28)
-------------------

- Add ``append``.
- Add ``deep_get``.
- Add ``deep_has``.
- Add ``deep_map_values``.
- Add ``deep_set``.
- Add ``deep_pluck``.
- Add ``deep_property``.
- Add ``join``.
- Add ``pop``.
- Add ``push``.
- Add ``reverse``.
- Add ``shift``.
- Add ``sort``.
- Add ``splice``.
- Add ``unshift``.
- Add ``url``.
- Fix bug in ``snake_case`` that resulted in returned string not being converted to lower case.
- Fix bug in chaining method access test which skipped the actual test.
- Make ``_`` instance alias method access to methods with a trailing underscore in their name. For example, ``_.map()`` becomes an alias for ``map_()``.
- Make ``deep_prop`` an alias of ``deep_property``.
- Make ``has`` work with deep paths.
- Make ``has_path`` an alias of ``deep_has``.
- Make ``get_path`` handle escaping the ``.`` delimiter for string keys.
- Make ``get_path`` handle list indexing using strings such as ``'0.1.2'`` to access ``'value'`` in ``[[0, [0, 0, 'value']]]``.
- Make ``concat`` an alias of ``cat``.


v2.1.0 (2014-09-17)
-------------------

- Add ``add``, ``sum_``.
- Add ``average``, ``avg``, ``mean``.
- Add ``mapiter``.
- Add ``median``.
- Add ``moving_average``, ``moving_avg``.
- Add ``power``, ``pow_``.
- Add ``round_``, ``curve``.
- Add ``scale``.
- Add ``slope``.
- Add ``std_deviation``, ``sigma``.
- Add ``transpose``.
- Add ``variance``.
- Add ``zscore``.


.. _changelog-v2.0.0:

v2.0.0 (2014-09-11)
-------------------

- Add ``_`` instance that supports both method chaining and module method calling.
- Add ``cat``.
- Add ``conjoin``.
- Add ``deburr``.
- Add ``disjoin``.
- Add ``explode``.
- Add ``flatten_deep``.
- Add ``flow``.
- Add ``flow_right``.
- Add ``get_path``.
- Add ``has_path``.
- Add ``implode``.
- Add ``intercalate``.
- Add ``interleave``.
- Add ``intersperse``.
- Add ``is_associative``.
- Add ``is_even``.
- Add ``is_float``.
- Add ``is_decreasing``.
- Add ``is_increasing``.
- Add ``is_indexed``.
- Add ``is_instance_of``.
- Add ``is_integer``.
- Add ``is_json``.
- Add ``is_monotone``.
- Add ``is_negative``.
- Add ``is_odd``.
- Add ``is_positive``.
- Add ``is_strictly_decreasing``.
- Add ``is_strictly_increasing``.
- Add ``is_zero``.
- Add ``iterated``.
- Add ``js_match``.
- Add ``js_replace``.
- Add ``juxtapose``.
- Add ``mapcat``.
- Add ``reductions``.
- Add ``reductions_right``.
- Add ``rename_keys``.
- Add ``set_path``.
- Add ``split_at``.
- Add ``thru``.
- Add ``to_string``.
- Add ``update_path``.
- Add ``words``.
- Make callback function calling adapt to argspec of given callback function. If, for example, the full callback signature is ``(item, index, obj)`` but the passed in callback only supports ``(item)``, then only ``item`` will be passed in when callback is invoked. Previously, callbacks had to support all arguments or implement star-args.
- Make ``chain`` lazy and only compute the final value when ``value`` called.
- Make ``compose`` an alias of ``flow_right``.
- Make ``flatten`` shallow by default, remove callback option, and add ``is_deep`` option. (**breaking change**)
- Make ``is_number`` return ``False`` for boolean ``True`` and ``False``. (**breaking change**)
- Make ``invert`` accept ``multivalue`` argument.
- Make ``result`` accept ``default`` argument.
- Make ``slice_`` accept optional ``start`` and ``end`` arguments.
- Move files in ``pydash/api/`` to ``pydash/``. (**breaking change**)
- Move predicate functions from ``pydash.api.objects`` to ``pydash.api.predicates``. (**breaking change**)
- Rename ``create_callback`` to ``iteratee``. (**breaking change**)
- Rename ``functions`` to ``callables`` in order to allow ``functions.py`` to exist at the root of the pydash module folder. (**breaking change**)
- Rename *private* utility function ``_iter_callback`` to ``itercallback``. (**breaking change**)
- Rename *private* utility function ``_iter_list_callback`` to ``iterlist_callback``. (**breaking change**)
- Rename *private* utility function ``_iter_dict_callback`` to ``iterdict_callback``. (**breaking change**)
- Rename *private* utility function ``_iterate`` to ``iterator``. (**breaking change**)
- Rename *private* utility function ``_iter_dict`` to ``iterdict``. (**breaking change**)
- Rename *private* utility function ``_iter_list`` to ``iterlist``. (**breaking change**)
- Rename *private* utility function ``_iter_unique`` to ``iterunique``. (**breaking change**)
- Rename *private* utility function ``_get_item`` to ``getitem``. (**breaking change**)
- Rename *private* utility function ``_set_item`` to ``setitem``. (**breaking change**)
- Rename *private* utility function ``_deprecated`` to ``deprecated``. (**breaking change**)
- Undeprecate ``tail`` and make alias of ``rest``.


v1.1.0 (2014-08-19)
-------------------

- Add ``attempt``.
- Add ``before``.
- Add ``camel_case``.
- Add ``capitalize``.
- Add ``chunk``.
- Add ``curry_right``.
- Add ``drop_right``.
- Add ``drop_right_while``.
- Add ``drop_while``.
- Add ``ends_with``.
- Add ``escape_reg_exp`` and ``escape_re``.
- Add ``is_error``.
- Add ``is_reg_exp`` and ``is_re``.
- Add ``kebab_case``.
- Add ``keys_in`` as alias of ``keys``.
- Add ``negate``.
- Add ``pad``.
- Add ``pad_left``.
- Add ``pad_right``.
- Add ``partition``.
- Add ``pull_at``.
- Add ``repeat``.
- Add ``slice_``.
- Add ``snake_case``.
- Add ``sorted_last_index``.
- Add ``starts_with``.
- Add ``take_right``.
- Add ``take_right_while``.
- Add ``take_while``.
- Add ``trim``.
- Add ``trim_left``.
- Add ``trim_right``.
- Add ``trunc``.
- Add ``values_in`` as alias of ``values``.
- Create ``pydash.api.strings`` module.
- Deprecate ``tail``.
- Modify ``drop`` to accept ``n`` argument and remove as alias of ``rest``.
- Modify ``take`` to accept ``n`` argument and remove as alias of ``first``.
- Move ``escape`` and ``unescape`` from ``pydash.api.utilities`` to ``pydash.api.strings``. (**breaking change**)
- Move ``range_`` from ``pydash.api.arrays`` to ``pydash.api.utilities``. (**breaking change**)


.. _changelog-v1.0.0:

v1.0.0 (2014-08-05)
-------------------

- Add Python 2.6 and Python 3 support.
- Add ``after``.
- Add ``assign`` and ``extend``. Thanks nathancahill_!
- Add ``callback`` and ``create_callback``.
- Add ``chain``.
- Add ``clone``.
- Add ``clone_deep``.
- Add ``compose``.
- Add ``constant``.
- Add ``count_by``. Thanks nathancahill_!
- Add ``curry``.
- Add ``debounce``.
- Add ``defaults``. Thanks nathancahill_!
- Add ``delay``.
- Add ``escape``.
- Add ``find_key``. Thanks nathancahill_!
- Add ``find_last``. Thanks nathancahill_!
- Add ``find_last_index``. Thanks nathancahill_!
- Add ``find_last_key``. Thanks nathancahill_!
- Add ``for_each``. Thanks nathancahill_!
- Add ``for_each_right``. Thanks nathancahill_!
- Add ``for_in``. Thanks nathancahill_!
- Add ``for_in_right``. Thanks nathancahill_!
- Add ``for_own``. Thanks nathancahill_!
- Add ``for_own_right``. Thanks nathancahill_!
- Add ``functions_`` and ``methods``. Thanks nathancahill_!
- Add ``group_by``. Thanks nathancahill_!
- Add ``has``. Thanks nathancahill_!
- Add ``index_by``. Thanks nathancahill_!
- Add ``identity``.
- Add ``inject``.
- Add ``invert``.
- Add ``invoke``. Thanks nathancahill_!
- Add ``is_list``. Thanks nathancahill_!
- Add ``is_boolean``. Thanks nathancahill_!
- Add ``is_empty``. Thanks nathancahill_!
- Add ``is_equal``.
- Add ``is_function``. Thanks nathancahill_!
- Add ``is_none``. Thanks nathancahill_!
- Add ``is_number``. Thanks nathancahill_!
- Add ``is_object``.
- Add ``is_plain_object``.
- Add ``is_string``. Thanks nathancahill_!
- Add ``keys``.
- Add ``map_values``.
- Add ``matches``.
- Add ``max_``. Thanks nathancahill_!
- Add ``memoize``.
- Add ``merge``.
- Add ``min_``. Thanks nathancahill_!
- Add ``noop``.
- Add ``now``.
- Add ``omit``.
- Add ``once``.
- Add ``pairs``.
- Add ``parse_int``.
- Add ``partial``.
- Add ``partial_right``.
- Add ``pick``.
- Add ``property_`` and ``prop``.
- Add ``pull``. Thanks nathancahill_!
- Add ``random``.
- Add ``reduce_`` and ``foldl``.
- Add ``reduce_right`` and ``foldr``.
- Add ``reject``. Thanks nathancahill_!
- Add ``remove``.
- Add ``result``.
- Add ``sample``.
- Add ``shuffle``.
- Add ``size``.
- Add ``sort_by``. Thanks nathancahill_!
- Add ``tap``.
- Add ``throttle``.
- Add ``times``.
- Add ``transform``.
- Add ``to_list``. Thanks nathancahill_!
- Add ``unescape``.
- Add ``unique_id``.
- Add ``values``.
- Add ``wrap``.
- Add ``xor``.


.. _changelog-v0.0.0:

v0.0.0 (2014-07-22)
-------------------

- Add ``all_``.
- Add ``any_``.
- Add ``at``.
- Add ``bisect_left``.
- Add ``collect``.
- Add ``collections``.
- Add ``compact``.
- Add ``contains``.
- Add ``detect``.
- Add ``difference``.
- Add ``drop``.
- Add ``each``.
- Add ``each_right``.
- Add ``every``.
- Add ``filter_``.
- Add ``find``.
- Add ``find_index``.
- Add ``find_where``.
- Add ``first``.
- Add ``flatten``.
- Add ``head``.
- Add ``include``.
- Add ``index_of``.
- Add ``initial``.
- Add ``intersection``.
- Add ``last``.
- Add ``last_index_of``.
- Add ``map_``.
- Add ``object_``.
- Add ``pluck``.
- Add ``range_``.
- Add ``rest``.
- Add ``select``.
- Add ``some``.
- Add ``sorted_index``.
- Add ``tail``.
- Add ``take``.
- Add ``union``.
- Add ``uniq``.
- Add ``unique``.
- Add ``unzip``.
- Add ``where``.
- Add ``without``.
- Add ``zip_``.
- Add ``zip_object``.


.. _nathancahill: https://github.com/nathancahill
.. _k7sleeper: https://github.com/k7sleeper
.. _bharadwajyarlagadda: https://github.com/bharadwajyarlagadda
.. _urbnjamesmi1: https://github.com/urbnjamesmi1
.. _tgriesser: https://github.com/tgriesser
.. _shaunpatterson: https://github.com/shaunpatterson
.. _beck3905: https://github.com/beck3905
.. _efenka: https://github.com/efenka
.. _jwilson8767: https://github.com/jwilson8767
.. _elijose55: https://github.com/elijose55
.. _gonzalonaveira: https://github.com/gonzalonaveira
.. _zhaowb: https://github.com/zhaowb
.. _mervynlee94: https://github.com/mervynlee94
.. _weineel: https://github.com/weineel
.. _bl4ckst0ne: https://github.com/bl4ckst0ne
.. _DeviousStoat: https://github.com/DeviousStoat
.. _SeaStarDeng: https://github.com/DSeaStar
.. _CodingFeng101: https://github.com/CodingFeng101
.. _uttam12331: https://github.com/uttam12331
.. _santhreal: https://github.com/santhreal
.. _gaoflow: https://github.com/gaoflow
.. _HarperZ9: https://github.com/HarperZ9
.. _MbappeWU: https://github.com/MbappeWU
