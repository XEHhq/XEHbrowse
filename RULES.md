# XEHbrowse workspace rules

These rules apply to everyone working on this repository. They are enforced by
continuous integration, not by local tooling.

## No local builds, tests, or heavy/long-running tasks

Do NOT run builds, test suites, or other heavy or long-running tasks on your
local machine. All building and testing happens in GitHub Actions
(`.github/workflows/ci.yml`). A local machine is for editing code, reviewing
diff, and committing only.

Reason: the project targets Linux and is verified in CI so every change is built
and tested in the same clean environment for every contributor.

## Branch flow

- All feature work goes on the `dev` branch.
- Push to `dev` first.
- When CI passes on `dev`, promote to `pre-prod` only after human verification.
- Push to `prod` only when explicitly authorized by the user. Never push to
  `prod` unilaterally.

## Releases

- CI creates a release on every push to `dev`, `pre-prod`, and `prod`.
- `dev` → `alpha-<version>-<date>-<sha>` tag, `pre-prod` → `beta-<version>-<date>-<sha>` tag, `prod` → `stable-<version>-<date>-<sha>` tag.
- Every release gets a unique tag; old releases are never deleted.
- The installer fetches release tarballs via HTTP/curl from GitHub releases, not via the `gh` CLI.
- Releases must exist on `dev` and `pre-prod` so the installer can download alpha and beta builds.

## Search engine

- The omnibox uses Google (`https://www.google.com/search?q=...`) as the
  default search engine for text that is not a navigable URL.

## Repository visibility

This repository is private for now. Repository visibility is controlled on
GitHub (repo settings), not in git. When creating the GitHub repository, set it
to private. Do not make it public without a decision from the XEHHQ team.

## License

XEHbrowse is released under the XEH Product License (see LICENSE). The initial
code is derived from MIT-licensed Search (Office Commun), attributed in
CREDITS.md. Do not change the license without explicit authorization.

## Secrets

Never commit tokens, passwords, or personal emails. Configure required values
through `.env.example` (copy to a local, untracked `.env` for development) and
GitHub Secrets for CI. See credential handling before any push.
