# Version control behind a Source trait, with git, Mercurial and plain folders in release 1

aim does not hard code git. Preparing a working copy, recording a Change,
diffing, resetting, combining and landing all go through a Source trait, and
release 1 ships three kinds: `git`, `mercurial` and `none` (a plain folder). git
alone would have been simpler, since it is what almost every User and Forge
uses. Mercurial is in release 1 to prove the trait is not shaped by git. `none`
lets aim work on folders without version control: aim keeps a private git repo
inside the Workspace that the Agent never sees, so Changes, diffs, Anchors and
reset still work.

## Consequences

- Nothing outside the Source adapters may call git directly, not even for diffs
  at a review Gate or for Anchors.
- Landing is either proposing (a PR, pushed branch or bookmark that the User
  merges) or applying (writing into a folder after the User clicks Land),
  declared by each kind.
- More kinds, such as Subversion or synced folders, plug in later without
  changing the core.

Decided in [Where does Run state live, and how does a Run
resume?](https://github.com/tnek213/aim/issues/17) and
[How does a Run's work land as a PR?](https://github.com/tnek213/aim/issues/18).
