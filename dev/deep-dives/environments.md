# Deep dive: environments

Things to think about when we go deeper into **Environment**, **Environment
setup** and **Starting point**. Not a complete list, and not every point may
turn out to matter.

## Work that builds on other work

Each **Task** gets its own **Environment** from its environment setup's
starting point. A task that waits for others needs their work in it: testing
the login form needs the form.

- Where does such a task's starting point come from: the environments of the
  tasks it waits for, or a shared place they hand their work to?
- Tasks that run side by side may change the same files. Who merges their
  work, and when?
- Can that work without version control, as the folder copy does today?

## Limits on running at once

Each environment setup has a capacity, and a task waits when every match is
full.

- Should anything else limit how much runs at once, such as several
  **Agents** sharing one **Account**?
