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
TOOL_REF = "86318e6b6e4c04371ca530557a9030cc19f0d37f"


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

    def test_launcher_pins_the_accepted_tool_revision(self):
        path = REPO / "scripts" / "cad-git.py"
        spec = spec_from_file_location("template_cad_git_launcher", path)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = module_from_spec(spec)
        spec.loader.exec_module(module)

        self.assertEqual(module.TOOL_REF, TOOL_REF)
        self.assertEqual(module.repository_root(), REPO)

    def test_status_start_and_focus_use_template_policy(self):
        work = self._fixture()

        output = StringIO()
        with redirect_stdout(output):
            result = cad_git_main(["--repo", str(work), "status"])
        self.assertEqual(result, 0)
        self.assertIn("Default work base: dev", output.getvalue())
        self.assertIn("focused selection is inactive", output.getvalue())

        output = StringIO()
        with redirect_stdout(output):
            result = cad_git_main(["--repo", str(work), "start", "125"])
        self.assertEqual(result, 0)
        self.assertEqual(
            git(work, "branch", "--show-current").stdout.strip(),
            "issue/125",
        )
        self.assertIn("Base: dev", output.getvalue())

        output = StringIO()
        with redirect_stdout(output):
            result = cad_git_main(
                [
                    "--repo",
                    str(work),
                    "focus",
                    "--module",
                    "developer-workflow",
                    "--library-test",
                    "test_import.py",
                    "--model",
                    "simple-box",
                    "--api-probe",
                    "sample-probe",
                ]
            )
        self.assertEqual(result, 0)
        self.assertEqual(
            (work / "build.yml").read_text(encoding="utf-8"),
            """schema: 1
branch: issue/125
modules: ["developer-workflow"]
library: true
library_tests: ["test_import.py"]
models: ["simple-box"]
api_probes: ["sample-probe"]
tasks: [test]
""",
        )

        output = StringIO()
        with redirect_stdout(output):
            result = cad_git_main(["--repo", str(work), "status"])
        self.assertEqual(result, 0)
        self.assertIn("targets this branch", output.getvalue())

    def test_focus_refuses_permanent_branch(self):
        work = self._fixture()
        error = StringIO()

        with redirect_stderr(error):
            result = cad_git_main(
                [
                    "--repo",
                    str(work),
                    "focus",
                    "--module",
                    "developer-workflow",
                ]
            )

        self.assertEqual(result, 2)
        self.assertIn("short-lived", error.getvalue())

    def test_focus_refuses_locally_modified_build_file(self):
        work = self._fixture()
        with redirect_stdout(StringIO()):
            self.assertEqual(
                cad_git_main(["--repo", str(work), "start", "125"]),
                0,
            )

        (work / "build.yml").write_text(
            "manual local selection\n",
            encoding="utf-8",
        )
        error = StringIO()

        with redirect_stderr(error):
            result = cad_git_main(
                [
                    "--repo",
                    str(work),
                    "focus",
                    "--module",
                    "developer-workflow",
                ]
            )

        self.assertEqual(result, 2)
        self.assertIn("already has local changes", error.getvalue())
        self.assertEqual(
            (work / "build.yml").read_text(encoding="utf-8"),
            "manual local selection\n",
        )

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
        (seed / "models" / "simple-box").mkdir(parents=True)
        (seed / "models" / "simple-box" / "ci.yml").write_text(
            "schema: 1\n",
            encoding="utf-8",
        )
        (seed / "api-probes" / "sample-probe").mkdir(parents=True)
        (seed / "api-probes" / "sample-probe" / "probe.yml").write_text(
            "schema: 1\n",
            encoding="utf-8",
        )
        (seed / "cadlib" / "tests").mkdir(parents=True)
        (seed / "cadlib" / "tests" / "test_import.py").write_text(
            "# fixture\n",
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
        return work


if __name__ == "__main__":
    unittest.main()
