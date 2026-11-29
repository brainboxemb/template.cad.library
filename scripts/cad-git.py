from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys
import venv


TOOL_REF = "0781c3d489705c74b6a03e15aeb6583f978a1327"
TOOL_REPOSITORY = "https://github.com/brainboxemb/tool.cad.git-project.git"


def repository_root() -> Path:
    return Path(__file__).resolve().parents[1]


def cache_root(root: Path) -> Path:
    return root / ".cache" / "cad-git"


def venv_python(venv_root: Path) -> Path:
    if sys.platform == "win32":
        return venv_root / "Scripts" / "python.exe"
    return venv_root / "bin" / "python"


def ensure_tool(root: Path) -> Path:
    cache = cache_root(root)
    environment = cache / "venv"
    marker = cache / "tool-ref.txt"
    python = venv_python(environment)

    current = marker.read_text(encoding="utf-8").strip() if marker.is_file() else ""
    if current == TOOL_REF and python.is_file():
        return python

    if environment.exists():
        shutil.rmtree(environment)

    cache.mkdir(parents=True, exist_ok=True)
    venv.EnvBuilder(with_pip=True).create(environment)
    python = venv_python(environment)

    specification = f"git+{TOOL_REPOSITORY}@{TOOL_REF}"
    subprocess.run(
        [
            str(python),
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            specification,
        ],
        cwd=root,
        check=True,
    )
    marker.write_text(TOOL_REF + "\n", encoding="utf-8")
    return python


def main(argv: list[str] | None = None) -> int:
    root = repository_root()
    python = ensure_tool(root)
    command = [
        str(python),
        "-m",
        "cad_git",
        "--repo",
        str(root),
        *(sys.argv[1:] if argv is None else argv),
    ]
    return subprocess.run(command, cwd=root).returncode


if __name__ == "__main__":
    raise SystemExit(main())
