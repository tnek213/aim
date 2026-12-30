# Environments are separate from agent setups

The Environment source below is replaced by Environment setups in ADR 0007.

Where an agent works (the **Environment**) is a module of its own, kept apart
from how the agent is set up (the **Agent setup**). Any environment can then be
combined with any agent setup, and the two complexities never mix. Later an
environment will also cover the host, a sandbox (systemd, container or virtual
machine) and how the sandbox reaches the outside world.

An agent run is given an **Environment source**, not a single environment. The
source hands out the current environment, or a fresh one from the same starting
point. The runner never knows how an environment is made.

For now there is one host, the local machine, and an environment is a folder.
The first source copies the starting folder when the agent run starts and makes
fresh environments as new copies of it, which works without version control.
A git worktree source can be added later as a second adapter.

## Considered options

- An environment that can reset itself to its starting state. Rejected: a
  continuing agent may want a fresh environment while the old one is still
  around to inspect.
- Ending the agent run when an agent wants a fresh start and letting the
  caller start a new one. Rejected: it spreads fallback logic over every
  caller.
