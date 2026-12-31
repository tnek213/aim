# Deep dive: users

Things to think about when we go deeper into **Users**. Not a complete list,
and not every point may turn out to matter.

## Signing in

- How does a user sign in to the REST server: passwords, a single sign-on
  service, or tokens made in the CLI?
- How does the CLI know which user it acts as, and may it act as another?

## Sharing

- Who may add, change or remove a shared **Host** or **Environment setup**?
- When two users' tasks wait for the same environment setup, who goes first?
- Can a user lend an **Account** to another, or share a **Plan**?

## Secrets

- Where are an account's credentials kept, and can another user or an admin of
  the same AIM read them?
