"""Version CLI tests for nlp2uri-mcp and nlp2uri-serve."""

import subprocess
import sys
from pathlib import Path

import pytest

from nlp2uri import __version__
from nlp2uri.integrators import mcp_server, rest_server


@pytest.mark.parametrize(
    ("entrypoint", "prog"),
    [
        (mcp_server, "nlp2uri-mcp"),
        (rest_server, "nlp2uri-serve"),
    ],
)
@pytest.mark.parametrize("flag", ["--version", "-V"])
def test_cli_version_flags(entrypoint, prog, flag, capsys) -> None:
    with pytest.raises(SystemExit) as exc:
        entrypoint.main([flag])
    assert exc.value.code == 0
    assert capsys.readouterr().out == f"{prog} {__version__}\n"


@pytest.mark.parametrize(
    ("module_name", "prog"),
    [
        ("nlp2uri.integrators.mcp_server", "nlp2uri-mcp"),
        ("nlp2uri.integrators.rest_server", "nlp2uri-serve"),
    ],
)
def test_cli_version_subprocess(module_name: str, prog: str) -> None:
    repo_root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, "-B", "-m", module_name, "--version"],
        cwd=repo_root,
        env={"PATH": "", "PYTHONPATH": str(repo_root / "src")},
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout.strip() == f"{prog} {__version__}"
