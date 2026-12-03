"""Smart version numbering for XEHbrowse.

Semantic Versioning (Major.Minor.Patch) with release-channel pre-release
tags. The version is derived from git tags plus the number of commits since
the last tag, so a new version is produced automatically on every CI build
without hand-editing a version file.

Channels:

- stable (prod):   1.2.3
- beta   (pre-prod): 1.2.3-beta.4
- alpha  (dev):    1.2.3-alpha.5

The base version is the most recent annotated tag. If no tag exists, the base
is 0.1.0. The pre-release number counts commits since that base (including the
current commit), so every push to dev / pre-prod / prod produces a distinct,
ascending version.

Read from git at CI time via `python -m xeHbrowse.version --channel alpha`.
Print only the version string to stdout so it can be captured by shell.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass


@dataclass(frozen=True)
class Version:
    major: int
    minor: int
    patch: int
    channel: str | None = None  # "alpha" | "beta" | None
    pre: int | None = None

    @property
    def base(self) -> str:
        return f"{self.major}.{self.minor}.{self.patch}"

    def __str__(self) -> str:
        if self.channel is None:
            return self.base
        return f"{self.base}-{self.channel}.{self.pre}"


def _run(args: list[str]) -> str:
    result = subprocess.run(
        args, capture_output=True, text=True, check=False
    )
    return result.stdout.strip()


def _latest_tag() -> str | None:
    """Most recent tag reachable from HEAD, annotated or lightweight."""
    out = _run(["git", "describe", "--tags", "--abbrev=0"])
    return out or None


def _parse_tag(tag: str) -> tuple[int, int, int]:
    """Parse a tag like 'v1.2.3' or '1.2.3' into (major, minor, patch)."""
    text = tag.lstrip("vV")
    parts = text.split(".")
    major = int(parts[0]) if len(parts) > 0 else 0
    minor = int(parts[1]) if len(parts) > 1 else 0
    patch = int(parts[2]) if len(parts) > 2 else 0
    return major, minor, patch


def is_newer(candidate: str, current: str) -> bool:
    """Return True if candidate version is strictly greater than current."""
    return _parse_tag(candidate) > _parse_tag(current)


def _commits_since(tag: str | None) -> int:
    """Count commits since the given tag (or total commits if no tag)."""
    if tag is None:
        out = _run(["git", "rev-list", "--count", "HEAD"])
        return int(out) if out.isdigit() else 0
    out = _run(["git", "rev-list", "--count", f"{tag}..HEAD"])
    return int(out) if out.isdigit() else 0


def resolve(channel: str | None = None) -> Version:
    """Resolve the current version for the given release channel.

    channel: "alpha", "beta", or None (stable).
    """
    tag = _latest_tag()
    base = _parse_tag(tag) if tag else (0, 1, 0)
    pre = _commits_since(tag)

    # A version is only distinct when there is at least one commit beyond the
    # tagged base. Keep pre at 0 for the base commit itself.
    pre = max(pre, 0)

    return Version(major=base[0], minor=base[1], patch=base[2],
                   channel=channel, pre=pre if channel else None)


def main(argv: list[str] | None = None) -> int:
    import sys

    argv = sys.argv[1:] if argv is None else argv
    channel: str | None = None
    for arg in argv:
        if arg == "--channel":
            # consumed below
            continue
        if arg in ("alpha", "beta", "stable"):
            channel = None if arg == "stable" else arg

    # Simpler: accept --channel <name>
    channel = None
    i = 0
    while i < len(argv):
        if argv[i] == "--channel" and i + 1 < len(argv):
            name = argv[i + 1]
            i += 2
            if name == "stable":
                channel = None
            elif name in ("alpha", "beta"):
                channel = name
            else:
                print(f"unknown channel: {name}", file=sys.stderr)
                return 2
        else:
            i += 1

    print(resolve(channel))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
