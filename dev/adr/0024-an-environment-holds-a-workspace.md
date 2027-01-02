# An environment holds a workspace

An **Environment** is a folder that holds the **Workspace**, where the
**Agent** works, and AIM's own folders beside it. The workspace holds only the
work's own files, from the **Starting point**. AIM's files for the agent, such
as the earlier **Attempt**'s transcript for a next agent after a crash (ADR
0010), go beside it, and the **Instructions** say where. Changed files are
listed for the workspace alone, and a fresh environment for an agent that
starts over gets a fresh workspace.

The name follows CI servers such as Jenkins and GitHub Actions, which call a
job's folder its workspace.

## Considered options

- The transcript inline in the instructions, cut to fit. Rejected: the agent
  loses its start, and long transcripts crowd out the **Brief**.
- A hidden folder inside the workspace, left out of the changed files.
  Rejected: the agent's folder would hold more than the work, and tools the
  agent runs there would see it.
