# Tests use only public interfaces

A test reaches a **Component** the way other code does: through its interface
and its adapters, never through a private module or name. A test that pulls a
private part out ties the component's inside to the tests, so the part can no
longer change freely, and the abstraction leaks one test at a time. What only
crosses a port is tested with a fake adapter that records it.

`check` enforces it in every Python file with `scripts/private-parts.py`. It
fails any import of a private part, also one used only in annotations, any
string that names one, such as a monkeypatch target, and any private member
used outside its class, with Ruff's SLF001. Ruff runs isolated and ignores
noqa comments, so no setting, inline script block or comment can switch the
check off. A package may still use its own private parts.

An exception is for a part too hard to test any other way, and only when the
user approves it. The test then lives directly in `tests/private/` and is
named in `[tool.aim.private-tests]` of `pyproject.toml`, with the reason and
the pull request where the user approved it. The check fails on a file there
that is not named, and on a name that is not such a file, so an exception
never covers a folder or a file elsewhere.

## Considered options

- A noqa comment per import. Rejected: anyone can add one unnoticed.
- Ruff's own rules and per-file ignores. Rejected: many settings and inline
  script blocks can switch them off, and PLC2701 lets an import used only in
  annotations through.
- No exceptions. Rejected: a rare part may be too hard to reach through its
  interface, and a reviewed exception is better than a worse test.
