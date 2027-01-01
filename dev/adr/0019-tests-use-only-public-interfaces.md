# Tests use only public interfaces

A test reaches a **Component** the way other code does: through its interface
and its adapters, never through a private module or name. A test that pulls a
private part out ties the component's inside to the tests, so the part can no
longer change freely, and the abstraction leaks one test at a time. What only
crosses a port is tested with a fake adapter that records it.

`check` enforces it in every file with Ruff's PLC2701 (private imports) and
SLF001 (private members), with noqa comments ignored, so a comment cannot
excuse one.

An exception is for a part too hard to test any other way, and only when the
user approves it. The test then lives in `tests/private/` and is listed by
name in the per-file ignores of `pyproject.toml`, with the reason and the pull
request where the user approved it. A test checks that no exception covers
anything else, such as a folder or a file outside `tests/private/`.

## Considered options

- A noqa comment per import. Rejected: anyone can add one unnoticed.
- No exceptions. Rejected: a rare part may be too hard to reach through its
  interface, and a reviewed exception is better than a worse test.
