"""Preview or intentionally install a pinned, portable development standard."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SOURCE_DIRECTORY = "development-standard/v1"
FILES = (
    "DELIVERY_PRINCIPLES.md",
    "PLANNING.md",
    "REVIEW.md",
    "README.md",
    "profiles/astro-cloudflare.md",
    "skills/bootstrap/SKILL.md",
    "skills/review-pr/SKILL.md",
    "github/README.md",
    "github/issue.md",
    "github/pull-request.md",
)
STATE = ".development-standard-state.json"
START = "<!-- BEGIN managed development standard -->"
END = "<!-- END managed development standard -->"
SECTION = (
    f"{START}\n\n"
    "## Shared development standard\n\n"
    "Follow the local portable guidance in `.development-standard/`. "
    "Repository-specific instructions, commands, safety rules "
    "and required checks take precedence.\n"
    f"{END}"
)


def digest(content: bytes) -> str:
    # Git may check text files out with CRLF on Windows. Treat line endings as
    # equivalent so an unchanged checkout is not mistaken for a local edit.
    return hashlib.sha256(content.replace(b"\r\n", b"\n")).hexdigest()


def managed_path(root: Path, relative: str) -> Path:
    """Reject symlinks in every path component, including missing-file parents."""
    path = root
    for component in Path(relative).parts:
        if component in ("", ".", ".."):
            raise ValueError(f"unsafe path: {relative}")
        path = path / component
        if path.is_symlink():
            raise ValueError(f"symlink in managed path: {relative}")
    if not path.resolve().is_relative_to(root):
        raise ValueError(f"path escapes target: {relative}")
    return path


def source_files(source: Path, revision: str) -> dict[str, bytes]:
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("revision must be a full lowercase 40-character Git commit ID")
    result = subprocess.run(
        ["git", "-C", str(source), "rev-parse", "--verify", f"{revision}^{{commit}}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode or result.stdout.strip() != revision:
        raise ValueError("revision is not an available commit in the source checkout")
    files = {}
    for name in FILES:
        content = subprocess.run(
            ["git", "-C", str(source), "show", f"{revision}:{SOURCE_DIRECTORY}/{name}"],
            capture_output=True,
            check=False,
        )
        if content.returncode:
            raise ValueError(f"source commit is missing {name}")
        files[f".development-standard/{name}"] = content.stdout
    return files


def split_section(text: str) -> tuple[str, str | None, str]:
    start_count, end_count = text.count(START), text.count(END)
    if start_count == end_count == 0:
        return text, None, ""
    if start_count != 1 or end_count != 1:
        raise ValueError("AGENTS.md has invalid or duplicate managed markers")
    start, end = text.index(START), text.index(END) + len(END)
    if end < start:
        raise ValueError("AGENTS.md managed markers are out of order")
    return text[:start], text[start:end], text[end:]


def calculate(target: Path, revision: str, files: dict[str, bytes]) -> dict[str, bytes]:
    state_path = managed_path(target, STATE)
    agents_path = managed_path(target, "AGENTS.md")
    state = None
    if state_path.exists():
        try:
            state = json.loads(state_path.read_text(encoding="utf-8"))
            if set(state) != {"version", "revision", "files", "section"}:
                raise ValueError("unexpected state fields")
            if state["version"] != 1 or set(state["files"]) != set(files):
                raise ValueError("unexpected managed paths")
        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
            raise ValueError(f"invalid state: {exc}") from exc

    conflicts = []
    for name in files:
        path = managed_path(target, name)
        if state is None:
            if path.exists():
                conflicts.append(f"unmanaged destination exists: {name}")
        elif not path.is_file() or digest(path.read_bytes()) != state["files"][name]:
            conflicts.append(f"managed file missing or modified: {name}")

    if conflicts:
        raise ValueError("conflicts: " + "; ".join(conflicts))

    original = agents_path.read_bytes().decode("utf-8") if agents_path.exists() else ""
    before, section, after = split_section(original)
    if state is None:
        if section is not None:
            raise ValueError("managed AGENTS.md markers exist without state")
        separator = (
            ""
            if not before or before.endswith("\n\n")
            else "\n"
            if before.endswith("\n")
            else "\n\n"
        )
        new_agents = before + separator + SECTION + "\n"
    else:
        if section is None or digest(section.encode()) != state["section"]:
            raise ValueError("managed AGENTS.md section missing or modified")
        current_section = (
            section if digest(section.encode()) == digest(SECTION.encode()) else SECTION
        )
        new_agents = before + current_section + after

    new_state = {
        "version": 1,
        "revision": revision,
        "files": {name: digest(value) for name, value in files.items()},
        "section": digest(SECTION.encode()),
    }
    proposed = dict(files)
    proposed["AGENTS.md"] = new_agents.encode("utf-8")
    proposed[STATE] = (json.dumps(new_state, indent=2, sort_keys=True) + "\n").encode()
    return proposed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument(
        "--confirm-local-rules",
        action="store_true",
        help="confirm existing local instructions were reviewed for mandatory-rule conflicts",
    )
    args = parser.parse_args()
    try:
        if args.target.is_symlink() or not args.target.is_dir():
            raise ValueError("target must be an existing, non-symlink directory")
        target = args.target.resolve()
        proposed = calculate(target, args.revision, source_files(args.source, args.revision))
        agents = managed_path(target, "AGENTS.md")
        state = managed_path(target, STATE)
        review_local = not state.exists() and agents.is_file() and bool(agents.read_bytes().strip())
        warnings = (
            ["Review existing AGENTS.md for conflicting mandatory rules before applying."]
            if review_local
            else []
        )
        if args.apply and review_local and not args.confirm_local_rules:
            raise ValueError("review local rules and pass --confirm-local-rules before applying")
        additions, modifications, skips = [], [], []
        for name, value in proposed.items():
            path = managed_path(target, name)
            if not path.exists():
                additions.append(name)
            elif not path.is_file() or digest(path.read_bytes()) != digest(value):
                modifications.append(name)
            else:
                skips.append(name)
        changes = additions + modifications
        print(
            json.dumps(
                {
                    "mode": "apply" if args.apply else "preview",
                    "additions": additions,
                    "modifications": modifications,
                    "skips": skips,
                    "changes": changes,
                    "warnings": warnings,
                }
            )
        )
        if args.apply:
            for name in changes:
                path = managed_path(target, name)
                path.parent.mkdir(parents=True, exist_ok=True)
                with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
                    temporary_name = temporary.name
                    temporary.write(proposed[name])
                try:
                    os.replace(temporary_name, path)
                finally:
                    if os.path.exists(temporary_name):
                        os.unlink(temporary_name)
        return 0
    except (ValueError, OSError, UnicodeError) as exc:
        print(
            f"standard install failed: {exc}; inspect the target before retrying", file=sys.stderr
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
