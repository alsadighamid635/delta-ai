import json
from pathlib import Path

from delta_ai_cli import __version__
from delta_ai_cli.app import dispatch, main
from delta_ai_cli.storage import data_dir, event_count


def test_version_is_semver():
    assert __version__ == "0.1.0"


def test_data_directory_uses_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path / "state"))
    assert data_dir() == tmp_path / "state"


def test_status_and_doctor_write_audit_events(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path))
    assert dispatch("status") is True
    assert dispatch("doctor") is True
    output = capsys.readouterr().out
    assert "Delta AI" in output
    assert "Read-only environment report" in output
    assert event_count() == 2


def test_exit_command(capsys):
    assert dispatch("exit") is False
    assert "session ended" in capsys.readouterr().out


def test_one_shot_json_doctor(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path))
    assert main(["--doctor", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert "machine" in data
    assert "available_tools" in data
    assert event_count() == 1
