import json

from delta_ai_cli import __version__
from delta_ai_cli.app import dispatch, main
from delta_ai_cli.platform_info import detect_environment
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
    assert "Runtime environment:" in output
    assert "UID scope" in output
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
    assert data["environment"]["usb_access"] == "not_tested"
    assert "does not imply Android host privileges" in data["environment"]["uid_scope"]
    assert event_count() == 1


def test_detects_ubuntu_proot_even_with_inherited_termux_prefix():
    result = detect_environment(
        env={
            "PREFIX": "/data/data/com.termux/files/usr",
            "PROOT_DISTRO": "ubuntu",
        },
        os_release={"ID": "ubuntu", "PRETTY_NAME": "Ubuntu 24.04.5 LTS"},
        kernel_release="6.17.0-PRoot-Distro",
    )
    assert result["runtime"] == "ubuntu-proot"
    assert result["distribution"] == "ubuntu"
    assert result["termux_prefix_visible"] is True
    assert result["usb_access"] == "not_tested"
    assert "does not imply Android host privileges" in result["uid_scope"]


def test_detects_termux_tools_in_path_without_prefix_variable():
    result = detect_environment(
        env={
            "PATH": "/usr/local/bin:/data/data/com.termux/files/usr/bin:/usr/bin",
            "PROOT_DISTRO": "ubuntu",
        },
        os_release={"ID": "ubuntu", "PRETTY_NAME": "Ubuntu 24.04.5 LTS"},
        kernel_release="6.17.0-PRoot-Distro",
    )
    assert result["runtime"] == "ubuntu-proot"
    assert result["termux_prefix_visible"] is True


def test_detects_native_termux():
    result = detect_environment(
        env={"TERMUX_VERSION": "0.119.0", "PREFIX": "/data/data/com.termux/files/usr"},
        os_release={},
        kernel_release="5.10.0-android",
    )
    assert result["runtime"] == "termux"
    assert result["termux_prefix_visible"] is True


def test_detects_regular_ubuntu():
    result = detect_environment(
        env={},
        os_release={"ID": "ubuntu", "PRETTY_NAME": "Ubuntu 24.04 LTS"},
        kernel_release="6.8.0-generic",
    )
    assert result["runtime"] == "ubuntu"
    assert result["distribution"] == "ubuntu"
