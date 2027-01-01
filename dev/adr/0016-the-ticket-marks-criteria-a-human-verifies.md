# The ticket marks criteria a human verifies

Some criteria only a human can judge, such as whether a game feels better to
play. The **Ticket** marks each criterion for an **Agent** or a human, which
amends ADR 0008's agent-or-human ticket. The agent prepares a human's
criterion and checks the rest. Its **Evidence** may leave only criteria marked
for a human to a human, else the **Attempt** fails. A task run with such
criteria ends as awaiting verification, not done.

## Considered options

- The agent decides what a human checks. Rejected: it could dodge a check.
- Done with the human checks listed. Rejected: finished work and work waiting
  for a human would look the same.
