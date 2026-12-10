# /// script
# requires-python = ">=3.14"
# ///
"""Own every write to the git repository in the projects directory.

The working tree is live session data, so nothing here moves it: commits are
built from the index, and a purge rebuilds history through a temporary index.
Exit codes: 0 done, 1 refused, 3 a decision is needed and nothing changed.
"""

# ruff: noqa: N818, S603, S607, TC003

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path

import secret_scan

LIMIT = 100 * 1024 * 1024
REFUSED = 1
DECIDE = 3
SETTINGS = "code-projects"
COPIED = ("vault.py", "secret_scan.py")
ZERO = "0" * 40
IGNORE_DEFAULTS = ("*.dreamgit/", ".DS_Store", "*.tmp")


class Refused(Exception):
    """An operation the safety rules do not allow."""


def root() -> Path:
    """Return the projects root.

    Returns:
        `CODE_PROJECTS_ROOT`, or `~/.claude/projects`.

    """
    chosen = os.environ.get("CODE_PROJECTS_ROOT")
    return Path(chosen) if chosen else Path.home() / ".claude" / "projects"


def cache_dir() -> Path:
    """Return the cache directory.

    Returns:
        `CODE_PROJECTS_CACHE`, or `~/.cache/code-projects`.

    """
    chosen = os.environ.get("CODE_PROJECTS_CACHE")
    return Path(chosen) if chosen else Path.home() / ".cache" / "code-projects"


def run(
    repo: Path,
    *args: str,
    feed: bytes | None = None,
    env: dict | None = None,
) -> subprocess.CompletedProcess:
    """Run git in a repository.

    Args:
        repo: The working tree.
        *args: The git arguments.
        feed: Bytes for standard input.
        env: Extra environment variables.

    Returns:
        The finished process, whatever its exit code.

    """
    identity = (
        "-c",
        f"user.name={SETTINGS}",
        "-c",
        f"user.email={SETTINGS}@localhost",
        "-c",
        "commit.gpgsign=false",
        "-c",
        "core.quotepath=false",
        "-c",
        "core.excludesFile=/dev/null",
    )
    return subprocess.run(
        ["git", "-C", str(repo), *identity, *args],
        input=feed,
        capture_output=True,
        env={**os.environ, **(env or {})},
        check=False,
    )


def git(
    repo: Path,
    *args: str,
    feed: bytes | None = None,
    env: dict | None = None,
) -> bytes:
    """Run git and fail loudly.

    Args:
        repo: The working tree.
        *args: The git arguments.
        feed: Bytes for standard input.
        env: Extra environment variables.

    Returns:
        Standard output.

    Raises:
        Refused: If git exits with an error.

    """
    done = run(repo, *args, feed=feed, env=env)
    if done.returncode:
        message = (done.stderr + done.stdout).decode(errors="replace").strip()
        raise Refused(message)
    return done.stdout


def text(repo: Path, *args: str) -> str:
    """Run git and return its output as stripped text.

    Args:
        repo: The working tree.
        *args: The git arguments.

    Returns:
        The output.

    """
    return git(repo, *args).decode().strip()


def items(output: bytes) -> list[str]:
    """Split NUL-terminated git output.

    Args:
        output: What git printed with `-z`.

    Returns:
        The entries.

    """
    return [p for p in output.decode(errors="surrogateescape").split("\0") if p]


def nul(paths: Iterable[str]) -> bytes:
    """Join paths as NUL-terminated input for git.

    Args:
        paths: The paths.

    Returns:
        The input bytes.

    """
    return b"".join(os.fsencode(p) + b"\0" for p in paths)


def config(repo: Path, key: str) -> list[str]:
    """Read one of the plugin's settings from the local git config.

    Args:
        repo: The working tree.
        key: The setting.

    Returns:
        All its values.

    """
    done = run(repo, "config", "--local", "-z", "--get-all", f"{SETTINGS}.{key}")
    return items(done.stdout)


def set_config(repo: Path, key: str, *values: str) -> None:
    """Replace one of the plugin's settings.

    Args:
        repo: The working tree.
        key: The setting.
        *values: Its new values; none removes it.

    """
    name = f"{SETTINGS}.{key}"
    run(repo, "config", "--local", "--unset-all", name)
    for value in values:
        git(repo, "config", "--local", "--add", name, value)


def repository() -> tuple[Path, str]:
    """Return the initialised repository and its branch.

    Returns:
        The working tree and `mac/<machine-id>`.

    Raises:
        Refused: If `init` has not run.

    """
    repo = root()
    machine = config(repo, "machine") if (repo / ".git").is_dir() else []
    if not machine:
        message = f"{repo} is not set up: run init first"
        raise Refused(message)
    return repo, f"mac/{machine[0]}"


def ignored(repo: Path, paths: Iterable[str]) -> set[str]:
    """Return the paths the ignore rules exclude, tracked or not.

    Args:
        repo: The working tree.
        paths: Paths relative to it.

    Returns:
        The excluded ones.

    """
    done = run(
        repo,
        "check-ignore",
        "--no-index",
        "--stdin",
        "-z",
        feed=nul(paths),
    )
    if done.returncode not in (0, 1):
        raise Refused(done.stderr.decode(errors="replace"))
    return set(items(done.stdout))


def add_ignores(repo: Path, lines: Iterable[str]) -> None:
    """Append lines to the projects `.gitignore` once.

    Args:
        repo: The working tree.
        lines: The lines to add.

    """
    path = repo / ".gitignore"
    held = path.read_text().splitlines() if path.exists() else []
    held.extend(line for line in lines if line not in held)
    path.write_text("".join(f"{line}\n" for line in held))


def ignore_line(relative: str, *, directory: bool) -> str:
    """Write the ignore rule for one path, escaping wildcard characters.

    Args:
        relative: The path from the root.
        directory: Whether it is a directory.

    Returns:
        The rule.

    """
    escaped = re.sub(r"([*?\[\\])", r"\\\1", relative)
    return f"/{escaped}/" if directory else f"/{escaped}"


def accepted(repo: Path) -> set[str]:
    """Return the secret matches the user has accepted.

    Args:
        repo: The working tree.

    Returns:
        Their hashes.

    """
    return set(config(repo, "accepted"))


def violations(repo: Path, entries: list[tuple[str, str]]) -> list[str]:
    """Check blobs against the exclusion list, the size limit and the scan.

    Args:
        repo: The working tree.
        entries: Pairs of blob id and path.

    Returns:
        One line per violation, naming the file and never the secret.

    """
    if not entries:
        return []
    problems = [
        f"{p}: excluded" for p in sorted(ignored(repo, {p for _, p in entries}))
    ]
    shas = list(dict.fromkeys(sha for sha, _ in entries))
    listing = git(
        repo,
        "cat-file",
        "--batch-check",
        feed="\n".join(shas).encode() + b"\n",
    )
    sizes = {f[0]: int(f[2]) for f in map(str.split, listing.decode().splitlines())}
    allow = accepted(repo)
    scanned: dict[str, list[str]] = {}
    for sha, path in dict.fromkeys(entries):
        if sizes[sha] > LIMIT:
            problems.append(f"{path}: larger than 100 MiB")
            continue
        if sha not in scanned:
            content = git(repo, "cat-file", "blob", sha)
            scanned[sha] = secret_scan.matches(content)
        problems.extend(
            f"{path}: possible secret {match}"
            for match in scanned[sha]
            if match not in allow
        )
    return problems


def staged(repo: Path) -> list[tuple[str, str]]:
    """List the blobs a commit would add or change.

    Args:
        repo: The working tree.

    Returns:
        Pairs of blob id and path.

    """
    fields = items(
        git(repo, "diff", "--cached", "--raw", "--no-abbrev", "--no-renames", "-z"),
    )
    return [
        (meta.split()[3], path)
        for meta, path in zip(fields[::2], fields[1::2], strict=True)
        if meta.split()[4] != "D"
    ]


def tree(repo: Path, commit: str) -> list[tuple[str, str]]:
    """List the blobs of a commit.

    Args:
        repo: The working tree.
        commit: The commit.

    Returns:
        Pairs of blob id and path.

    """
    entries = []
    for entry in items(git(repo, "ls-tree", "-r", "-z", "--full-tree", commit)):
        meta, path = entry.split("\t", 1)
        entries.append((meta.split()[2], path))
    return entries


def check_commit() -> None:
    """Refuse a commit that breaks a rule. Runs as the pre-commit hook.

    Raises:
        Refused: Naming each offending file.

    """
    repo = Path(text(Path.cwd(), "rev-parse", "--show-toplevel"))
    problems = violations(repo, staged(repo))
    if problems:
        raise Refused("commit refused:\n" + "\n".join(problems))


def check_push(lines: Iterable[str]) -> None:
    """Refuse a push that breaks a rule. Runs as the pre-push hook.

    Every outgoing commit is read, because an older commit can hold what the
    newest one no longer does.

    Args:
        lines: The ref lines git feeds the hook.

    Raises:
        Refused: Naming each reason.

    """
    repo = Path(text(Path.cwd(), "rev-parse", "--show-toplevel"))
    allowed = f"refs/heads/mac/{config(repo, 'machine')[0]}"
    entries: dict[tuple[str, str], None] = {}
    for line in lines:
        _, local, ref, remote = line.split()
        if ref != allowed or local == ZERO:
            message = f"push refused: only {allowed} may be pushed, not {ref}"
            raise Refused(message)
        if not config(repo, "review"):
            message = "push refused: no exclusion review yet"
            raise Refused(message)
        known = remote != ZERO and not run(repo, "cat-file", "-e", remote).returncode
        span = [local, f"^{remote}"] if known else [local]
        for commit in text(repo, "rev-list", *span).split():
            entries.update(dict.fromkeys(tree(repo, commit)))
    reviewed = set(config(repo, "reviewed"))
    problems = violations(repo, list(entries))
    problems.extend(
        f"{name}: not reviewed, run exclude or backup --include"
        for name in tops(path for _, path in entries if "/" in path)
        if name not in reviewed
    )
    if problems:
        raise Refused("push refused:\n" + "\n".join(problems))


def install_hooks(repo: Path) -> None:
    """Copy the checks into the repository and point git hooks at the copy.

    A plugin update moves the plugin, so the hooks must not run it from there.
    A missing copy or `uv` makes the hook fail.

    Args:
        repo: The working tree.

    Raises:
        Refused: If `uv` is not on the path.

    """
    uv = shutil.which("uv")
    if not uv:
        message = "uv is not on PATH"
        raise Refused(message)
    store = repo / ".git" / SETTINGS
    store.mkdir(exist_ok=True)
    here = Path(__file__).resolve().parent
    if here != store.resolve():
        for name in COPIED:
            shutil.copy2(here / name, store / name)
    hooks = repo / ".git" / "hooks"
    hooks.mkdir(exist_ok=True)
    for stage in ("pre-commit", "pre-push"):
        script = hooks / stage
        script.write_text(
            "#!/bin/sh\n"
            f'exec "{uv}" run -q --no-project --script '
            f'"$(git rev-parse --git-dir)/{SETTINGS}/vault.py" check {stage}\n',
        )
        script.chmod(0o755)
    # A global core.hooksPath would silently bypass both hooks.
    git(repo, "config", "--local", "core.hooksPath", str(hooks.resolve()))


def machine_id() -> str:
    """Name this machine.

    Returns:
        The lowercased LocalHostName, or the host name where there is none.

    """
    name = ""
    if shutil.which("scutil"):
        done = subprocess.run(
            ["scutil", "--get", "LocalHostName"],
            capture_output=True,
            text=True,
            check=False,
        )
        name = done.stdout.strip()
    name = name or os.uname().nodename.split(".")[0]
    return re.sub(r"[^a-z0-9-]+", "-", name.lower()).strip("-")


def init(url: str, machine: str | None) -> None:
    """Create the repository on this machine's branch. Pushes nothing.

    Args:
        url: The remote, stored in the repository's config and nowhere else.
        machine: The machine id, or None to derive it.

    Raises:
        Refused: If a repository exists at or below the root.

    """
    repo = root()
    nested = [
        str(Path(base).relative_to(repo) / ".git")
        for base, folders, files in os.walk(repo)
        if ".git" in folders or ".git" in files
    ]
    if nested:
        message = "init refused, these already exist:\n" + "\n".join(nested)
        raise Refused(message)
    name = machine or machine_id()
    repo.mkdir(parents=True, exist_ok=True)
    git(repo, "init", "-q", "-b", f"mac/{name}")
    git(repo, "remote", "add", "origin", url)
    set_config(repo, "machine", name)
    add_ignores(repo, IGNORE_DEFAULTS)
    install_hooks(repo)
    print(json.dumps({"branch": f"mac/{name}", "root": str(repo)}))


def top_level(repo: Path) -> list[str]:
    """List the project directories of the repository.

    Args:
        repo: The working tree.

    Returns:
        Their names.

    """
    return sorted(p.name for p in repo.iterdir() if p.is_dir() and p.name != ".git")


def excluded_directories(repo: Path) -> set[str]:
    """Return the project directories that are wholly excluded.

    Args:
        repo: The working tree.

    Returns:
        Their names.

    """
    return {d.rstrip("/") for d in ignored(repo, [f"{d}/" for d in top_level(repo)])}


def listing() -> None:
    """Print every project with size, review state and secret matches."""
    repo, _ = repository()
    excluded = excluded_directories(repo)
    reviewed = set(config(repo, "reviewed"))
    allow = accepted(repo)
    projects = []
    for name in top_level(repo):
        size = 0
        secrets = []
        for path in sorted((repo / name).rglob("*")):
            if path.is_symlink() or not path.is_file():
                continue
            length = path.stat().st_size
            size += length
            if length <= LIMIT:
                relative = path.relative_to(repo).as_posix()
                secrets.extend(
                    {"path": relative, "hash": match}
                    for match in secret_scan.matches(path.read_bytes())
                    if match not in allow
                )
        projects.append(
            {
                "directory": name,
                "size_bytes": size,
                "client": "-Clients-" in name,
                "excluded": name in excluded,
                "reviewed": name in reviewed,
                "secrets": secrets,
            },
        )
    print(json.dumps({"projects": projects}, indent=1))


def history(repo: Path) -> list[str]:
    """List the commits of the branch, oldest first.

    Args:
        repo: The working tree.

    Returns:
        Their ids, or none before the first commit.

    """
    done = run(repo, "rev-list", "--reverse", "--topo-order", "HEAD")
    return done.stdout.decode().split() if not done.returncode else []


def held_exclusions(repo: Path) -> list[str]:
    """Return the excluded paths that any commit of the branch holds.

    Args:
        repo: The working tree.

    Returns:
        The paths.

    """
    paths = {path for commit in history(repo) for _, path in tree(repo, commit)}
    return sorted(ignored(repo, paths))


def tops(paths: Iterable[str]) -> list[str]:
    """Reduce paths to their top-level entries.

    Args:
        paths: Paths relative to the root.

    Returns:
        The distinct first components.

    """
    return sorted({p.split("/")[0] for p in paths})


def exclude(names: list[str]) -> None:
    """Add directories to `.gitignore` and record the review.

    Args:
        names: Project directories to exclude.

    Raises:
        Refused: If a name is not a project directory.

    """
    repo, _ = repository()
    unknown = [n for n in names if n not in top_level(repo)]
    if unknown:
        message = "not project directories: " + ", ".join(unknown)
        raise Refused(message)
    add_ignores(repo, (ignore_line(n, directory=True) for n in names))
    # Kept, because history can hold directories that cleanup has since deleted.
    set_config(repo, "reviewed", *sorted({*config(repo, "reviewed"), *top_level(repo)}))
    set_config(repo, "review", dt.datetime.now(dt.UTC).isoformat(timespec="seconds"))
    print(
        json.dumps(
            {
                "excluded": sorted(excluded_directories(repo)),
                "needs_purge": tops(held_exclusions(repo)),
            },
        ),
    )


def rewrite(repo: Path, branch: str) -> None:
    """Rebuild the branch without the excluded paths.

    Commits that end up empty are dropped. The working tree is not read.

    Args:
        repo: The working tree.
        branch: The branch to move.

    Raises:
        Refused: If no commit would be left.

    """
    scratch = repo / ".git" / f"{SETTINGS}-index"
    env = {"GIT_INDEX_FILE": str(scratch)}
    old = text(repo, "rev-parse", "HEAD")
    new: dict[str, str | None] = {}
    trees: dict[str, str] = {}
    empty = text(repo, "hash-object", "-t", "tree", "/dev/null")
    try:
        for commit in history(repo):
            git(repo, "read-tree", commit, env=env)
            paths = items(git(repo, "ls-files", "-z", env=env))
            drop = ignored(repo, paths)
            if drop:
                git(
                    repo,
                    "update-index",
                    "--force-remove",
                    "-z",
                    "--stdin",
                    feed=nul(drop),
                    env=env,
                )
            built = git(repo, "write-tree", env=env).decode().strip()
            before = text(repo, "rev-list", "--parents", "-n1", commit).split()[1:]
            parents = list(dict.fromkeys(p for b in before if (p := new[b])))
            if len(parents) <= 1:
                same = trees[parents[0]] if parents else empty
                if built == same:
                    new[commit] = parents[0] if parents else None
                    continue
            fields = text(
                repo,
                "log",
                "-n1",
                "--format=%an%x00%ae%x00%aI%x00%cI%x00%B",
                commit,
            ).split("\0")
            who = {
                "GIT_AUTHOR_NAME": fields[0],
                "GIT_AUTHOR_EMAIL": fields[1],
                "GIT_AUTHOR_DATE": fields[2],
                "GIT_COMMITTER_DATE": fields[3],
            }
            flags = [word for p in parents for word in ("-p", p)]
            made = git(
                repo,
                "commit-tree",
                built,
                *flags,
                feed=fields[4].encode(),
                env=who,
            )
            copy = made.decode().strip()
            new[commit] = copy
            trees[copy] = built
    finally:
        scratch.unlink(missing_ok=True)
    tip = new[old]
    if not tip:
        message = "purge refused: it would leave no commit; delete the branch by hand"
        raise Refused(message)
    git(repo, "update-ref", f"refs/heads/{branch}", tip, old)
    git(repo, "read-tree", tip)


def remote_tip(repo: Path, branch: str) -> str | None:
    """Return the commit the remote holds for the branch.

    Args:
        repo: The working tree.
        branch: The branch.

    Returns:
        The commit, or None when the remote has no such branch.

    """
    out = text(repo, "ls-remote", "origin", f"refs/heads/{branch}")
    return out.split()[0] if out else None


def push(repo: Path, branch: str) -> None:
    """Push the machine branch, forcing only after a purge.

    Args:
        repo: The working tree.
        branch: The branch.

    Raises:
        Refused: If the remote or the pre-push check rejects it.

    """
    install_hooks(repo)
    lease = config(repo, "force")
    flags = [f"--force-with-lease=refs/heads/{branch}:{lease[0]}"] if lease else []
    git(repo, "push", "-q", *flags, "origin", f"HEAD:refs/heads/{branch}")
    set_config(repo, "force")
    state = cache_dir() / "state.json"
    state.parent.mkdir(parents=True, exist_ok=True)
    now = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
    state.write_text(json.dumps({"last_backup": now}))


def purge(*, yes: bool) -> int:
    """Remove excluded paths from every commit, locally and on the remote.

    Args:
        yes: Whether the user agreed.

    Returns:
        The exit code.

    """
    repo, branch = repository()
    held = held_exclusions(repo)
    if not held:
        print(json.dumps({"purged": []}))
        return 0
    if not yes:
        whole = excluded_directories(repo)
        partial = [p for p in held if p.split("/")[0] not in whole]
        print(
            json.dumps(
                {"would_purge": tops(held), "files": len(held), "partial": partial},
            ),
        )
        return DECIDE
    install_hooks(repo)
    pushed = remote_tip(repo, branch)
    # Recorded before the rewrite, so that a failed push is retried by backup.
    if pushed and not config(repo, "force"):
        set_config(repo, "force", pushed)
    rewrite(repo, branch)
    if pushed:
        push(repo, branch)
    # The old commits stay reachable through these until they are dropped.
    git(repo, "reflog", "expire", "--expire=now", "--all")
    run(repo, "update-ref", "-d", "ORIG_HEAD")
    (repo / ".git" / "FETCH_HEAD").unlink(missing_ok=True)
    git(repo, "gc", "-q", "--prune=now")
    print(
        json.dumps(
            {
                "purged": tops(held),
                "note": "GitHub can serve old commits by hash until it collects "
                "them, and a copy imported on the other Mac stays there.",
            },
        ),
    )
    return 0


def large_files(repo: Path) -> list[str]:
    """List the files over the size limit that a commit would take.

    Args:
        repo: The working tree.

    Returns:
        Their paths.

    """
    paths = items(
        git(repo, "ls-files", "-z", "--others", "--modified", "--exclude-standard"),
    )
    return sorted(
        {
            p
            for p in paths
            if (repo / p).is_file() and (repo / p).stat().st_size > LIMIT
        },
    )


def backup(args: argparse.Namespace) -> int:
    """Commit what the review allows and, when asked, push it.

    Args:
        args: The parsed command line.

    Returns:
        The exit code.

    Raises:
        Refused: Without a review, or when a check fails.

    """
    repo, branch = repository()
    if not config(repo, "review"):
        message = "no exclusion review yet: run exclude first"
        raise Refused(message)
    install_hooks(repo)
    reviewed = set(config(repo, "reviewed"))
    if args.include:
        reviewed |= set(args.include)
        set_config(repo, "reviewed", *sorted(reviewed))
    excluded = excluded_directories(repo)
    new = [
        d
        for d in top_level(repo)
        if d not in reviewed | excluded
        and any(p.is_file() for p in (repo / d).rglob("*"))
    ]
    if new and not args.leave_new:
        print(json.dumps({"new_directories": new}))
        return DECIDE
    large = large_files(repo)
    if large and not args.ignore_large:
        print(json.dumps({"large_files": large}))
        return DECIDE
    tracked = items(git(repo, "ls-files", "-z"))
    # Ignoring a committed file would make its history an exclusion to purge, so
    # it keeps its last committed version instead.
    stale = sorted(set(large) & set(tracked))
    unseen = [p for p in large if p not in stale]
    add_ignores(repo, (ignore_line(p, directory=False) for p in unseen))
    dropped = ignored(repo, tracked)
    if dropped:
        git(
            repo,
            "update-index",
            "--force-remove",
            "-z",
            "--stdin",
            feed=nul(dropped),
        )
    skip = [f":(exclude,literal){p}" for p in [*new, *stale]]
    git(repo, "add", "-A", "--", ".", *skip)
    committed = run(repo, "diff", "--cached", "--quiet").returncode != 0
    if committed:
        stamp = dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")
        git(repo, "commit", "-q", "-m", args.message or f"backup: {stamp}")
    git(repo, "fsck", "--no-progress", "--no-dangling")
    if args.push:
        push(repo, branch)
    print(
        json.dumps(
            {
                "committed": committed,
                "pushed": args.push,
                "ignored_large_files": unseen,
                "outdated_large_files": stale,
                "needs_purge": tops(held_exclusions(repo)),
            },
        ),
    )
    return 0


def remote_machines() -> list[str]:
    """List the machines that have a branch on the remote.

    Returns:
        Their ids.

    """
    repo, _ = repository()
    out = text(repo, "ls-remote", "--heads", "origin", "refs/heads/mac/*")
    return [line.split("refs/heads/mac/")[1] for line in out.splitlines()]


def remote_files(machine: str) -> tuple[Path, list[tuple[str, str]]]:
    """Fetch another machine's branch and list its files.

    Args:
        machine: The other machine id.

    Returns:
        The working tree and pairs of blob id and path.

    """
    repo, _ = repository()
    git(repo, "fetch", "-q", "origin", f"refs/heads/mac/{machine}")
    return repo, tree(repo, "FETCH_HEAD")


def blob(repo: Path, sha: str) -> bytes:
    """Read one blob.

    Args:
        repo: The working tree.
        sha: The blob id.

    Returns:
        Its content.

    """
    return git(repo, "cat-file", "blob", sha)


def parse(parser: argparse.ArgumentParser, argv: list[str]) -> argparse.Namespace:
    """Parse arguments whose values may be directory names starting with a hyphen.

    Project directories are encoded paths, so they start with `-`, which
    argparse reads as an option. Every real option here is long.

    Args:
        parser: The parser.
        argv: The raw arguments.

    Returns:
        The namespace with the names restored.

    """
    mark = "\x01"
    hidden = [
        mark + a if a.startswith("-") and not a.startswith("--") else a for a in argv
    ]
    args = parser.parse_args(hidden)
    for key, value in vars(args).items():
        if isinstance(value, str):
            setattr(args, key, value.removeprefix(mark))
        elif isinstance(value, list):
            setattr(args, key, [v.removeprefix(mark) for v in value])
    return args


def arguments() -> argparse.ArgumentParser:
    """Describe the command line.

    Returns:
        The parser.

    """
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("init")
    start.add_argument("url")
    start.add_argument("--machine-id")
    commands.add_parser("list")
    commands.add_parser("exclude").add_argument("directories", nargs="*")
    commands.add_parser("purge").add_argument("--yes", action="store_true")
    save = commands.add_parser("backup")
    save.add_argument("--push", action="store_true")
    save.add_argument("--include", action="extend", nargs="+")
    save.add_argument("--leave-new", action="store_true")
    save.add_argument("--ignore-large", action="store_true")
    save.add_argument("--message")
    commands.add_parser("accept").add_argument("hash")
    commands.add_parser("check").add_argument(
        "stage",
        choices=["pre-commit", "pre-push"],
    )
    return parser


def dispatch(args: argparse.Namespace) -> int:
    """Run one command.

    Args:
        args: The parsed command line.

    Returns:
        The exit code.

    """
    match args.command:
        case "init":
            init(args.url, args.machine_id)
        case "list":
            listing()
        case "exclude":
            exclude(args.directories)
        case "purge":
            return purge(yes=args.yes)
        case "backup":
            return backup(args)
        case "accept":
            repo, _ = repository()
            set_config(repo, "accepted", *sorted(accepted(repo) | {args.hash}))
        case "check" if args.stage == "pre-commit":
            check_commit()
        case "check":
            check_push(sys.stdin)
    return 0


def main() -> None:
    """Run the command line."""
    try:
        sys.exit(dispatch(parse(arguments(), sys.argv[1:])))
    except Refused as error:
        print(error, file=sys.stderr)
        sys.exit(REFUSED)


if __name__ == "__main__":
    main()
