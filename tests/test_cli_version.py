import os
import subprocess
import sys
import importlib.metadata

import pytest

from paulsha_cortex.cli import main


def test_version_flag_prints_package_version(capsys, monkeypatch) -> None:
    monkeypatch.setattr(importlib.metadata, "version", lambda name: "1.2.3")

    assert main(["--version"]) == 0

    captured = capsys.readouterr()
    assert captured.out == "cortex 1.2.3\n"
    assert captured.err == ""


def test_version_flag_falls_back_when_package_metadata_missing(capsys, monkeypatch) -> None:
    def raise_package_not_found(name: str) -> str:
        raise importlib.metadata.PackageNotFoundError(name)

    monkeypatch.setattr(importlib.metadata, "version", raise_package_not_found)

    assert main(["--version"]) == 0

    captured = capsys.readouterr()
    assert captured.out == "cortex 0.0.0+unknown\n"
    assert captured.err == ""


# Windows opens redirected output with surrogateescape, other hosts with strict.
@pytest.mark.parametrize("encoding", ["cp1252:strict", "cp1252:surrogateescape"])
def test_help_survives_a_code_page_without_chinese(encoding) -> None:
    env = {**os.environ, "PYTHONUTF8": "0", "PYTHONIOENCODING": encoding}
    code = "import sys; from paulsha_cortex.cli import main; sys.exit(main(['--help']))"
    result = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True)
    assert result.returncode == 0, result.stderr.decode("cp1252", "replace")
    assert result.stdout.startswith(b"usage: cortex")
