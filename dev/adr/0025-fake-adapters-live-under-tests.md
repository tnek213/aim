# Fake adapters live under tests

The fake adapters and their fixture scripts live under `tests/fakes/`, not in
the `aim` package as ADR 0011 had it. The package ships only real adapters, so
nothing a user installs can run a scripted agent by mistake.

Until the real adapters exist, the front ends still import the fakes from
`tests/fakes/`. Each such import carries a `TODO(skeleton)` comment and goes
once the front end wires the real adapters. Meanwhile the front ends run only
from the repo, not from an installed package.

## Considered options

- Fakes in `aim.runner.adapters`, chosen by a flag in the front ends.
  Rejected: test code would ship to users and be one flag away from a real
  run.
