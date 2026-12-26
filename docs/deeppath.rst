.. _deeppath:

Deep Path Strings
=================

.. testsetup::

    import pydash


A deep path string is used to access a nested data structure of arbitrary length. Each level is separated by a ``"."`` and can be used on both dictionaries and lists. If a ``"."`` is contained in one of the dictionary keys, then it can be escaped using ``"\"``. For accessing a dictionary key that is a number, it can be wrapped in brackets like ``"[1]"``.

Examples:


.. doctest::

    >>> data = {'a': {'b': {'c': [0, 0, {'d': [0, {1: 2}]}]}}}
    >>> pydash.get(data, 'a.b.c.2.d.1.[1]')
    2

    >>> data = {'a': {'b.c.d': 2}}
    >>> pydash.get(data, r'a.b\.c\.d')
    2


Pydash's callback system supports the deep property style callback using deep path strings.


Paths as Lists
--------------

Functions such as :func:`pydash.objects.get` also accept a list of path components.
Use this form when a key contains a literal dot or brackets, so that the key does
not need to be escaped or parsed as a path string. Integer components can be used
to select list elements or integer dictionary keys.

.. doctest::

    >>> data = {'settings': {'api.version': {'ports[0]': [8000, 8001]}}}
    >>> pydash.get(data, ['settings', 'api.version', 'ports[0]', 1])
    8001

List components also let you distinguish a string dictionary key from an integer
dictionary key. In a string path, brackets convert a numeric component to an
integer:

.. doctest::

    >>> data = {'ports': {'1': 'string key', 1: 'integer key'}}
    >>> pydash.get(data, ['ports', '1'])
    'string key'
    >>> pydash.get(data, ['ports', 1])
    'integer key'
    >>> pydash.get(data, 'ports[1]')
    'integer key'


Missing Paths and Defaults
--------------------------

:func:`pydash.objects.get` returns ``None`` when a path does not exist. Pass a
``default`` to return a different value for a missing key or an out-of-range list
index. An existing value of ``None`` is returned unchanged, even when a default
is supplied.

.. doctest::

    >>> data = {'users': [{'name': None}]}
    >>> pydash.get(data, 'users[0].email', default='unknown')
    'unknown'
    >>> pydash.get(data, 'users[1].name', default='unknown')
    'unknown'
    >>> pydash.get(data, 'users[0].name', default='unknown') is None
    True

Use :func:`pydash.objects.has` to check whether a path exists independently of
the value stored at that path:

.. doctest::

    >>> pydash.has(data, 'users[0].name')
    True
    >>> pydash.has(data, 'users[0].email')
    False
