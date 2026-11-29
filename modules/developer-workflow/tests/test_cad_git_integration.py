from __future__ import annotations

from contextlib import redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
from pathlib import Path
import subprocess
import tempfile
import tomllib
import unittest
from unittest.mock import patch

from cad_git.cli import main as cad_git_main
from cad_git.github import GitHubIssue, PullRequest, PullRequestCheck


REPO = Path(__file__).resolve().parents[3]
TOOL_REF = "0781c3d489705c74b6a03e15aeb6583f978a1327"


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        text=True,
        capture_output=True,
        check=True,
    )


class FakeGitHub:
    def __init__(self):
        self.prs = ()
        self.created = []
        self.comments = []
        self.detail = None
        self.check_list = ()

    def list_prs(self, branch):
        return self.prs

    def issue(self, number):
        return GitHubIssue(number, "Template issue title", "OPEN")

    def create_pr(self, **kwargs):
        self.created.append(kwargs)
        return "https://example.invalid/pr/127"

    def pr(self, number):
        return self.detail

    def checks(self, number):
        return self.check_list

    def comment(self, number, body):
        self.comments.append((number, body))


class DeveloperWorkflowTests(unittest.TestCase):
    def test_root_consumer_policy_matches_library_branch_model(self):
        with (REPO / "cad-git.toml").open("rb") as stream:
            config = tomllib.load(stream)

        self.assertEqual(config["work"]["default_base"], "dev")
        self.assertEqual(
            config["work"]["permanent_branches"],
            ["main", "dev", "exp"],
        )
        self.assertEqual(config["focus"]["kind"], "cad-library-v1")
        self.assertEqual(
            config["save"]["forbidden_prefixes"],
            ["build/", ".cache/"],
        )
        self.assertEqual(
            config["github"]["integration_comment"],
            "/merge",
        )

    def test_launcher_pins_the_accepted_tool_revision(self):
        path = REPO / "scripts" / "cad-git.py"
        spec = spec_from_file_location("template_cad_git_launcher", path)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = module_from_spec(spec)
        spec.loader.exec_module(module)

        self.assertEqual(module.TOOL_REF, TOOL_REF)
        self.assertEqual(module.repository_root(), REPO)

    def test_pr_and_finish_use_dev_and_merge_policy(self):
        work = self._saved_issue_branch(127)
        fake = FakeGitHub()

        output = StringIO()
        with patch("cad_git.cli.GitHubCli", return_value=fake):
            with redirect_stdout(output):
                result = cad_git_main(["--repo", str(work), "pr"])
        self.assertEqual(result, 0)
        self.assertEqual(
            fake.created,
            [
                {
                    "base": "dev",
                    "head": "issue/127",
                    "title": "Template issue title",
                    "body": "Closes #127",
                }
            ],
        )

        pr = PullRequest(
            127,
            "https://example.invalid/pr/127",
            "OPEN",
            "dev",
            "issue/127",
            "MERGEABLE",
        )
        fake.prs = (pr,)
        fake.detail = pr
        fake.check_list = (
            PullRequestCheck("ci", "pass", "SUCCESS"),
            PullRequestCheck("build", "skipping", "SKIPPED"),
        )

        output = StringIO()
        with patch("cad_git.cli.GitHubCli", return_value=fake):
            with redirect_stdout(output):
                result = cad_git_main(["--repo", str(work), "finish"])
        self.assertEqual(result, 0)
        self.assertEqual(fake.comments, [(127, "/merge")])
        self.assertIn("policy-owned integration", output.getvalue())

    def _saved_issue_branch(self, issue: int) -> Path:
        work = self._fixture()

        with redirect_stdout(StringIO()):
            self.assertEqual(
                cad_git_main(
                    ["--repo", str(work), "start", str(issue)]
                ),
                0,
            )
            self.assertEqual(
                cad_git_main(
                    [
                        "--repo",
                        str(work),
                        "focus",
                        "--module",
                        "developer-workflow",
                    ]
                ),
                0,
            )

        (work / "notes.txt").write_text(
            "saved template work\n",
            encoding="utf-8",
        )
        with redirect_stdout(StringIO()):
            self.assertEqual(
                cad_git_main(
                    [
                        "--repo",
                        str(work),
                        "save",
                        f"test: issue {issue}",
                    ]
                ),
                0,
            )
        return work

    def _fixture(self) -> Path:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        remote = root / "remote.git"
        seed = root / "seed"
        work = root / "work"

        subprocess.run(
            ["git", "init", "--bare", str(remote)],
            text=True,
            capture_output=True,
            check=True,
        )
        subprocess.run(
            ["git", "init", str(seed)],
            text=True,
            capture_output=True,
            check=True,
        )
        git(seed, "config", "user.email", "test@example.com")
        git(seed, "config", "user.name", "CAD library workflow test")

        (seed / "cad-git.toml").write_text(
            (REPO / "cad-git.toml").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        (seed / "build.yml").write_text(
            "schema: 1\nbranch: issue/old\n",
            encoding="utf-8",
        )
        (seed / "modules" / "developer-workflow").mkdir(parents=True)
        (seed / "modules" / "developer-workflow" / "ci.yml").write_text(
            "schema: 1\n",
            encoding="utf-8",
        )

        git(seed, "add", ".")
        git(seed, "commit", "-m", "fixture")
        git(seed, "branch", "-M", "main")
        git(seed, "remote", "add", "origin", str(remote))
        git(seed, "push", "-u", "origin", "main")
        git(seed, "switch", "-c", "dev")
        git(seed, "push", "-u", "origin", "dev")
        git(seed, "switch", "-c", "exp")
        git(seed, "push", "-u", "origin", "exp")

        subprocess.run(
            ["git", "clone", "-b", "main", str(remote), str(work)],
            text=True,
            capture_output=True,
            check=True,
        )
        git(work, "config", "user.email", "test@example.com")
        git(work, "config", "user.name", "CAD library workflow test")
        return work


if __name__ == "__main__":
    unittest.main()
