# AIM holds no provider credentials

AIM never stores an API key, a token or a password for a **Provider**. Each
**Harness** keeps its own login, as its own CLI sets it up, and an **Account**
in AIM only points to that login: the harness's config folder, or the name of
an environment variable the harness reads. A harness adapter is given the
configured accounts, typed at the edge, and lists an **Agent setup** as
available only when the login it points to works. The front ends read the
accounts from a local config file for now. Where they are kept for each
**User** later is left open.

## Considered options

- AIM stores the keys, encrypted in its database, and hands them to each
  harness. Rejected: a secret store is a large attack surface for a public
  project, and subscription logins are made by each harness's own flow, which
  AIM would have to copy.
- Accounts stored for each user in the database now. Rejected for now: the
  runner never sees a user (ADR 0012), and a config file is enough until the
  front ends manage users.
