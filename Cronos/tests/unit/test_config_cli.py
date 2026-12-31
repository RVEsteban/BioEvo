"""Pruebas mínimas de rutas y CLI para Ola 0."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from cronos import __version__
from cronos.cli import main
from cronos.config import load_paths


def test_version_flag(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_paths_command_outputs_valid_json(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    data_dir = tmp_path / "data"
    snap_dir = tmp_path / "snapshots"
    monkeypatch.setenv("CRONOS_DATA_DIR", str(data_dir))
    monkeypatch.setenv("CRONOS_SNAPSHOTS_DIR", str(snap_dir))

    exit_code = main(["paths"])
    assert exit_code == 0

    payload = json.loads(capsys.readouterr().out)
    assert Path(payload["data_dir"]) == data_dir.resolve()
    assert Path(payload["journal_db"]) == (data_dir / "journal.db").resolve()
    assert Path(payload["journal_head"]) == (data_dir / "journal.head").resolve()
    assert Path(payload["snapshots_dir"]) == snap_dir.resolve()
    assert payload["frozen"] is False


def test_load_paths_detects_frozen_binary(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    fake_exe = tmp_path / "ProgramFiles" / "Cronos" / "cronos.exe"
    fake_exe.parent.mkdir(parents=True)
    fake_exe.touch()
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(fake_exe))

    paths = load_paths()
    assert paths.frozen is True
    assert paths.install_root == fake_exe.parent.resolve()
    assert paths.ps_dir == (fake_exe.parent / "ps").resolve()