# One database for all users

All of AIM's state is in one SQLite database, transcripts included,
compressed. One file is easy to back up, move and inspect. SQLite's
write-ahead log lets the CLI and the REST server use it at once, as ADR 0004
requires. Transcripts move out of it only if size becomes a problem.

One AIM serves several **Users**. Each user has their own **Accounts**,
**Agent setups**, **Ticket sources** and **Plans**. **Hosts** and
**Environment setups** may be shared. The agent runner never sees a user: it is
given agent setups and writes records, and its caller decides whose they are.
The CLI acts as one user, set locally. How users sign in to the REST server is
left for later.

## Considered options

- Records in the database and transcripts as files beside it. Rejected for
  now: two things to keep in step and back up.
- JSON files with file locks. Rejected: harder to query and to keep
  consistent between two processes.
- One AIM per person, with no users inside it. Rejected: several people should
  be able to share hosts and environment setups.
- Teams with roles. Rejected for now: more than is needed yet.
