# The Executor places each Task in an Environment setup

An **Environment setup** is one complete choice of **Host**, **Sandbox** and
**Starting point**, with a capacity: how many **Environments** it may hold at
once. It mirrors the **Agent setup**, and the two still combine freely. A
**Host** is a computer AIM reaches directly. A virtual machine reached only
through a host is a **Sandbox** on it, like a container or systemd
restrictions, and sandboxes can nest.

The **Planner** gives each **Task** its **Requirements** (operating system,
network access, tools and the weakest **Sandbox** allowed), not an
environment setup. Load and free room are only known at run time, so the
**Executor** picks the environment setup when the task starts. It keeps those
that meet the requirements, have room and where at least one of the task's
**Agent setups** can run, then takes the least busy. When every match is full
the task waits, which can push the critical path. Every **Agent run** of the
task works in that one environment setup. There is no fallback to another.

How busy an environment setup is gets read in a Sandbox adapter per kind of
sandbox: CPU and disk I/O on a host or virtual machine, CPU share in a
container. Each adapter turns its reading into one comparable figure, so the
Executor only compares figures and never judges.

**Harnesses** are installed in a sandbox when needed. The Harness adapter knows
which operating systems its harness runs on and how to install it. An
**Attempt** whose harness cannot run in the chosen environment is recorded as
unavailable there, and the next agent setup is tried, as in ADR 0005.

This replaces the Environment source of ADR 0003. An agent run is given the
**Environment** to work in, and a fresh one comes from the same environment
setup's **Starting point**.

## Considered options

- The **Planner** picks the environment setup for each task. Rejected: load
  and free room change by the minute, and the Planner plans ahead.
- A prioritized list of environment setups per task, like agent setups.
  Rejected for now: one fallback chain per agent run is enough complexity.
- Each environment setup lists the harnesses it has, and nothing is
  installed. Rejected: it multiplies setups for every harness combination.
- The first matching environment setup, in a fixed order. Rejected: it
  piles work on one host while others idle.
- Every virtual machine is a host. Rejected: one that is entered through
  another host needs that host to reach it.
