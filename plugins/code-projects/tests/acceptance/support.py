"""Shared fixtures for the code-projects acceptance tests.

Command-line contract the tests call. Exit codes: 0 done, 1 refused, 3 a decision
is needed and nothing was changed. Every command prints JSON or names the file it
refuses. Paths come from the environment: CODE_PROJECTS_ROOT, CODE_PROJECTS_CACHE
and DREAMING_SNAPSHOTS, each with its real default under HOME.

    report.py --days N

    vault.py init URL [--machine-id ID]
    vault.py list
    vault.py exclude [DIR ...]
    vault.py purge [--yes]
    vault.py backup [--push] [--include DIR ...] [--leave-new] [--ignore-large]
                    [--message TEXT]
    vault.py accept HASH
    vault.py check pre-commit|pre-push

    importer.py list MACHINE
    importer.py import MACHINE SESSION --into DIR
    organise.py junk
    organise.py cleanup [--delete DIR ...] [--exclude DIR ...] [--yes]
    organise.py groups
    organise.py group NAME DIR DIR ...
    retro_state.py due [--limit N]
    retro_state.py record SESSION ...
"""

# ruff: noqa: INP001, PT009, S603, S607

import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2]
SCRIPTS = PLUGIN / "scripts"
MACHINE = "testmac"
BRANCH = f"mac/{MACHINE}"
# Built at run time so that no scanner of this repository reads it as a key.
SECRET = "AKIA" + "QWERTYUIOPASDFGH"
OTHER_SECRET = "AKIA" + "ZXCVBNMLKJHGFDSA"
SONNET = "claude-sonnet-5-5"
OPUS = "claude-opus-5-5"


def uv_dir(*args: str) -> str:
    """Return a uv directory, so that a temporary HOME does not move it."""
    return subprocess.run(
        ["uv", *args],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


UV_ENV = {
    "UV_PYTHON_INSTALL_DIR": uv_dir("python", "dir"),
    "UV_CACHE_DIR": uv_dir("cache", "dir"),
}


def usage(inp: int, out: int, **extra: object) -> dict:
    """Build the usage block of one request."""
    return {
        "input_tokens": inp,
        "output_tokens": out,
        "cache_read_input_tokens": 0,
        "cache_creation_input_tokens": 0,
        "cache_creation": {
            "ephemeral_5m_input_tokens": 0,
            "ephemeral_1h_input_tokens": 0,
        },
        **extra,
    }


def record(
    key: str,
    use: dict,
    *,
    model: str = SONNET,
    cwd: str = "/w/alpha",
    age: int = 1,
) -> dict:
    """Build one assistant line of a transcript, `age` days old."""
    stamp = dt.datetime.now(dt.UTC) - dt.timedelta(days=age)
    return {
        "type": "assistant",
        "cwd": cwd,
        "timestamp": stamp.isoformat().replace("+00:00", "Z"),
        "requestId": f"req-{key}",
        "message": {"id": f"msg-{key}", "model": model, "usage": use},
    }


class Case(unittest.TestCase):
    """A test with its own HOME, projects root, cache and bare remote."""

    def setUp(self) -> None:
        """Create the temporary directories and an isolated environment."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.home = self.tmp / "home"
        self.root = self.home / ".claude" / "projects"
        self.cache = self.home / ".cache" / "code-projects"
        self.snapshots = self.home / ".claude" / "dreaming-snapshots"
        self.remote = self.tmp / "remote.git"
        self.root.mkdir(parents=True)
        self.env = {
            "PATH": os.environ["PATH"],
            "HOME": str(self.home),
            "CODE_PROJECTS_ROOT": str(self.root),
            "CODE_PROJECTS_CACHE": str(self.cache),
            "DREAMING_SNAPSHOTS": str(self.snapshots),
            "GIT_CONFIG_GLOBAL": "/dev/null",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@example.invalid",
            "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@example.invalid",
            **UV_ENV,
        }
        self.git(self.tmp, "init", "-q", "--bare", str(self.remote))

    def run_script(
        self,
        name: str,
        *args: str,
        scripts: Path = SCRIPTS,
    ) -> subprocess.CompletedProcess:
        """Run one plugin script and return the finished process."""
        return subprocess.run(
            [sys.executable, str(scripts / name), *args],
            cwd=self.tmp,
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )

    def ok(self, name: str, *args: str) -> str:
        """Run a script that must succeed and return its output."""
        done = self.run_script(name, *args)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def vault(self, *args: str) -> subprocess.CompletedProcess:
        """Run vault.py."""
        return self.run_script("vault.py", *args)

    def git(self, cwd: Path, *args: str, check: bool = True) -> str:
        """Run git and return its output, or the whole process with check off."""
        done = subprocess.run(
            ["git", "-C", str(cwd), *args],
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        if check and done.returncode:
            self.fail(f"git {' '.join(args)}: {done.stderr}")
        return done.stdout.strip()

    def try_git(self, *args: str) -> subprocess.CompletedProcess:
        """Run git in the projects root and return the finished process."""
        return subprocess.run(
            ["git", "-C", str(self.root), *args],
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )

    def write(self, rel: str, text: str) -> Path:
        """Write a file under the projects root."""
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def transcript(self, rel: str, *records: dict) -> Path:
        """Write a transcript under the projects root."""
        return self.write(rel, "".join(json.dumps(r) + "\n" for r in records))

    def init(self, *, review: bool = True) -> None:
        """Initialise the repository and, unless told not to, record a review."""
        self.ok("vault.py", "init", str(self.remote), "--machine-id", MACHINE)
        if review:
            self.ok("vault.py", "exclude")

    def tracked(self, rev: str = "HEAD", cwd: Path | None = None) -> list[str]:
        """List the files of a commit."""
        out = self.git(cwd or self.root, "ls-tree", "-r", "--name-only", rev)
        return out.splitlines()

    def remote_refs(self) -> list[str]:
        """List the refs of the bare remote."""
        out = self.git(self.remote, "for-each-ref", "--format=%(refname)")
        return out.splitlines()

    def head(self) -> str:
        """Return the commit of the current branch, or an empty string."""
        return self.try_git("rev-parse", "-q", "--verify", "HEAD").stdout.strip()
