from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
from pathlib import Path
import subprocess
import tempfile
import tomllib
import unittest

from cad_git.cli import main as cad_git_main


REPO = Path(__file__).resolve().parents[3]
TOOL_REF = "7cfd929990019027621dfd7cdf4c9b6e4a91e2a7"


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        text=True,
        capture_output=True,
        check=True,
    )


class DeveloperWorkflowTests(unittest.TestCase):
    def test_root_consumer_policy_matches_library_branch_model(self):
        with (REPO / "cad-git.toml").open("rb") as stream:
            config = tomllib.load(stream)

        self.assertEqual(config["schema_version"], 1)
        self.assertEqual(config["work"]["default_base"], "dev")
        self.assertEqual(
            config["work"]["permanent_branches"],
            ["main", "dev", "exp"],
        )
        self.assertEqual(config["work"]["branch_template"], "issue/{issue}")
        self.assertEqual(config["focus"]["branch_file"], "build.yml")
        self.assertEqual(config["focus"]["kind"], "cad-library-v1")
        self.assertEqual(
            config["save"]["forbidden_prefixes"],
            ["build/", ".cache/"],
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

    def test_start_focus_save_publishes_work_branch(self):
        work, remote = self._fixture()

        with redirect_stdout(StringIO()):
            self.assertEqual(
                cad_git_main(["--repo", str(work), "start", "126"]),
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
        output = StringIO()
        with redirect_stdout(output):
            result = cad_git_main(
                [
                    "--repo",
                    str(work),
                    "save",
                    "test: save template issue",
                ]
            )

        self.assertEqual(result, 0)
        self.assertIn("build.yml", output.getvalue())
        self.assertIn("notes.txt", output.getvalue())
        self.assertIn("Created commit.", output.getvalue())
        self.assertEqual(
            git(work, "status", "--porcelain").stdout.strip(),
            "",
        )
        self.assertEqual(
            git(
                work,
                "rev-parse",
                "--abbrev-ref",
                "--symbolic-full-name",
                "@{u}",
            ).stdout.strip(),
            "origin/issue/126",
        )
        self.assertEqual(
            git(work, "log", "-1", "--format=%s").stdout.strip(),
            "test: save template issue",
        )
        remote_head = subprocess.run(
            [
                "git",
                "--git-dir",
                str(remote),
                "rev-parse",
                "refs/heads/issue/126",
            ],
            text=True,
            capture_output=True,
            check=True,
        ).stdout.strip()
        self.assertEqual(
            remote_head,
            git(work, "rev-parse", "HEAD").stdout.strip(),
        )

    def test_save_refuses_permanent_branch(self):
        work, remote = self._fixture()
        (work / "notes.txt").write_text("wrong lane\n", encoding="utf-8")
        error = StringIO()

        with redirect_stderr(error):
            result = cad_git_main(
                [
                    "--repo",
                    str(work),
                    "save",
                    "bad permanent save",
                ]
            )

        self.assertEqual(result, 2)
        self.assertIn("short-lived", error.getvalue())
        self.assertFalse(
            self._remote_branch_exists(remote, "issue/126")
        )

    def test_save_refuses_visible_generated_path(self):
        work, remote = self._fixture()
        with redirect_stdout(StringIO()):
            self.assertEqual(
                cad_git_main(["--repo", str(work), "start", "126"]),
                0,
            )

        (work / "build").mkdir()
        (work / "build" / "output.txt").write_text(
            "generated\n",
            encoding="utf-8",
        )
        error = StringIO()

        with redirect_stderr(error):
            result = cad_git_main(
                [
                    "--repo",
                    str(work),
                    "save",
                    "bad generated save",
                ]
            )

        self.assertEqual(result, 2)
        self.assertIn("forbidden", error.getvalue())
        self.assertFalse(
            self._remote_branch_exists(remote, "issue/126")
        )

    def _fixture(self) -> tuple[Path, Path]:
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
        return work, remote

    def _remote_branch_exists(self, remote: Path, branch: str) -> bool:
        result = subprocess.run(
            [
                "git",
                "--git-dir",
                str(remote),
                "show-ref",
                "--verify",
                "--quiet",
                f"refs/heads/{branch}",
            ],
            text=True,
            capture_output=True,
        )
        return result.returncode == 0


if __name__ == "__main__":
    unittest.main()
