# Security policy

aim is in early development and has no release yet. It is made with AI, and it
runs AI coding agents on your machine with your credentials.

There is no support promise. A vulnerability report gets its first answer
within 14 days. A fix has no fixed time.

## Supported versions

Only the `main` branch, until the first release.

## Automated security checks

- Semgrep CE scans the repo with community rules on every pull request and
  every push to main. A finding fails the check.
- Dependabot proposes weekly version updates for npm and GitHub Actions and
  opens security updates for vulnerable dependencies. A version update waits a
  week after a release, while security updates come at once.
- GitHub Actions workflows pin external actions to commit SHAs so an upstream
  tag change cannot alter the code they run.

## Reporting a vulnerability

Report it privately through GitHub's private vulnerability reporting:
<https://github.com/tnek213/aim/security/advisories/new>

Never report a vulnerability in a public issue or a pull request.

Never put secrets, tokens or credentials in a report. Describe them instead,
and say which commit you ran.

## How a report is handled

A report gets its first answer within 14 days. The maintainer confirms the
vulnerability in a draft security advisory, which only the maintainers and the
reporter see. The advisory is published with the fix and names its severity,
the versions it affects and the version that fixes it.
