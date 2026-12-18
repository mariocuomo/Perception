"""Check PR paths against a trusted, base-branch contributor access policy."""

import argparse
import json
import re
import subprocess
from pathlib import Path

from validate import unique_keys


def load_policy(path):
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    if not isinstance(data, dict) or set(data) != {"maintainers", "contributors"}:
        raise ValueError("policy must contain maintainers and contributors")
    maintainers = data["maintainers"]
    contributors = data["contributors"]
    if not isinstance(maintainers, list) or not isinstance(contributors, dict):
        raise ValueError("maintainers must be an array; contributors must be an object")
    users = maintainers + list(contributors)
    if any(
        not isinstance(user, str)
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*(?:\[bot\])?", user)
        for user in users
    ):
        raise ValueError("policy contains an invalid GitHub login")
    if len({user.lower() for user in users}) != len(users):
        raise ValueError("policy logins must be unique, ignoring case")
    for folders in contributors.values():
        if not isinstance(folders, list) or not folders:
            raise ValueError("each contributor needs a nonempty array of folders")
        for folder in folders:
            if (
                not isinstance(folder, str)
                or not folder.endswith("/")
                or any(part in ("", ".", "..") for part in folder[:-1].split("/"))
                or any(char in folder for char in "\\*?[]:")
                or any(
                    folder.startswith(protected) or protected.startswith(folder)
                    for protected in (".github/", "tools/validation/", ".githooks/")
                )
            ):
                raise ValueError(
                    "allowed folders must be literal repository-relative directories "
                    "ending in /, outside the repository control directories"
                )
    return data


def scope_errors(policy, author, paths):
    author = author.lower()
    if author in {user.lower() for user in policy["maintainers"]}:
        return []
    folders = next(
        (folders for user, folders in policy["contributors"].items()
         if user.lower() == author),
        None,
    )
    if folders is None:
        return [f"{author} has no folder assignment in the base-branch access policy"]
    return [
        f"outside assigned folders: {path!r}"
        for path in paths
        if not any(path.startswith(folder) for folder in folders)
    ]


def changed_paths(base, head, root=None):
    result = subprocess.run(
        ["git", "diff", "--no-ext-diff", "--no-renames", "--name-only", "-z",
         f"{base}...{head}", "--"],
        check=True, stdout=subprocess.PIPE, cwd=root,
    )
    return [
        path.decode("utf-8", errors="surrogateescape")
        for path in result.stdout.split(b"\0") if path
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--author", help="PR author, not workflow actor")
    parser.add_argument("--base")
    parser.add_argument("--head")
    parser.add_argument("--validate-policy", action="store_true")
    parser.add_argument(
        "--policy", type=Path,
        default=Path(__file__).resolve().parents[2] / ".github" / "contributor-access.json",
    )
    args = parser.parse_args()
    if not args.validate_policy and not all((args.author, args.base, args.head)):
        parser.error("--author, --base and --head are required for scope checks")
    try:
        policy = load_policy(args.policy)
        if args.validate_policy:
            print("Contributor access policy syntax checks passed.")
            return 0
        errors = scope_errors(policy, args.author, changed_paths(args.base, args.head))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: cannot validate contributor scope: {exc}")
        return 1
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        return 1
    print("Contributor folder access checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
