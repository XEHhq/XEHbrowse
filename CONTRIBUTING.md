# Contributing to XEHbrowse

Thanks for contributing to XEHbrowse.

## How this project is built and tested

XEHbrowse is a Linux port. All building and testing happens in GitHub Actions
(`.github/workflows/ci.yml`). Do not run builds, tests, or other heavy or
long-running tasks locally — see [RULES.md](RULES.md).

## Branch flow

1. Create a feature branch from `dev`.
2. Open a pull request against `dev`.
3. When CI (build and test) passes on `dev`, the change may be pushed to
   `pre-prod`.
4. Pushing to `prod` requires explicit human confirmation.

## Code style

Keep changes small and focused. One file per concern. No new dependencies
without discussion. Never commit secrets, tokens, or personal emails.

## Pull requests

- Describe what the change does and why.
- Reference any related issue.
- Make sure CI passes on `dev` before asking for review.
- A maintainer reviews and merges.

## Security

Found a security problem? Report it privately as described in
[SECURITY.md](SECURITY.md).

## License

Contributions are accepted under the XEH Product License (see LICENSE). The
initial code is derived from MIT-licensed Search (Office Commun), attributed in
CREDITS.md.
