# Deep dive: accounts and quota

Things to think about when we go deeper into **Account**, **Account kind** and
**Quota**. Not a complete list, and not every point may turn out to matter.

## Free models

Some harnesses offer free models, such as opencode. Free use fits no
**Account kind** today, since an account is either a subscription or an API.

- Is free use a third account kind, an **Agent setup** with no account, or a
  second quota on an existing account?
- A paid subscription may raise the free limits, as opencode Go might. If so,
  free use may belong to that subscription's account rather than stand alone.

## Quota that is never reported

Free opencode models report no quota, but they say when the limit is reached.
That is the estimated case: the **Harness** adapter estimates what is left from
earlier **Agent runs** and corrects itself each time the limit is hit.

- How does an estimate start when there is no history yet?
- How should a "limit reached" message count in the correction, since it says
  only that the limit was passed, not by how much?
