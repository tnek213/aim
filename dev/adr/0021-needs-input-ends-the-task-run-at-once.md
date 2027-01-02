# Needs input ends the task run at once

An **Attempt** whose **Agent** needs input ends the **Task run** as needs
input at once. The remaining **Agent setups** get no attempt, and the result
leaves them out. Giving up and every failure still fall through (ADR 0005,
ADR 0017).

Needs input is already kept for questions with no safe **Assumption** (ADR
0013), so another agent would most likely meet the same question. Only a
human can answer it, and a follow-up task run carries the answer (ADR 0015).

## Considered options

- Falling through first, and ending as needs input only when no agent setup
  is left. Rejected: it spends **Quota** on agents that cannot answer either,
  and delays the question to the human.
