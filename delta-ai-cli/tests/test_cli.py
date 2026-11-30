import json
import os

from delta_ai_cli import __version__
from delta_ai_cli.app import dispatch, main
from delta_ai_cli.diagnostics import collect
from delta_ai_cli.platform_info import detect_environment
from delta_ai_cli.storage import (
    SCHEMA_VERSION,
    add_knowledge_item,
    backup_database,
    connect,
    data_dir,
    delete_knowledge_item,
    event_count,
    get_knowledge_item,
    list_knowledge_items,
    restore_database,
    search_knowledge_items,
)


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
    assert data["schema_version"] == 1
    assert data["capabilities"]["platform_detection"] == "available"
    assert data["capabilities"]["external_tool_execution"] == "disabled"
    assert data["capabilities"]["usb_access"] == "not_tested"
    assert data["environment"]["usb_access"] == "not_tested"
    assert "does not imply Android host privileges" in data["environment"]["uid_scope"]
    assert event_count() == 1


def test_diagnostics_export_creates_new_json_file(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path / "state"))
    destination = tmp_path / "report.json"
    assert main(["--doctor", "--export-diagnostics", str(destination)]) == 0
    report = json.loads(destination.read_text(encoding="utf-8"))
    assert report["schema_version"] == 1
    assert report["capabilities"]["usb_access"] == "not_tested"
    assert "Diagnostics exported:" in capsys.readouterr().out
    assert event_count() == 1


def test_diagnostics_export_refuses_to_overwrite(tmp_path, capsys):
    destination = tmp_path / "existing.json"
    destination.write_text("keep this", encoding="utf-8")
    assert main(["--doctor", "--export-diagnostics", str(destination)]) == 1
    assert destination.read_text(encoding="utf-8") == "keep this"
    assert "Could not export diagnostics" in capsys.readouterr().err


def test_export_requires_doctor():
    try:
        main(["--export-diagnostics", "report.json"])
    except SystemExit as error:
        assert error.code == 2
    else:
        raise AssertionError("expected argparse to reject export without --doctor")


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


def test_database_migrates_existing_audit_log_without_losing_events(monkeypatch, tmp_path):
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path))
    legacy = tmp_path / "delta-ai-cli.sqlite3"
    import sqlite3

    with sqlite3.connect(legacy) as connection:
        connection.execute(
            "CREATE TABLE audit_log ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, event TEXT NOT NULL, "
            "details TEXT NOT NULL DEFAULT '', "
            "created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
        )
        connection.execute(
            "INSERT INTO audit_log(event, details) VALUES ('before_migration', 'preserve me')"
        )

    with connect() as connection:
        assert connection.execute("PRAGMA user_version").fetchone()[0] == SCHEMA_VERSION
        assert connection.execute(
            "SELECT event, details FROM audit_log"
        ).fetchone() == ("before_migration", "preserve me")
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
    assert {"knowledge_items", "knowledge_sources", "knowledge_tags", "knowledge_item_tags"} <= tables


def test_database_backup_and_restore_preserve_data(monkeypatch, tmp_path):
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path / "live"))
    with connect() as connection:
        connection.execute(
            "INSERT INTO audit_log(event, details) VALUES ('backup_test', 'retained')"
        )
        connection.execute(
            "INSERT INTO knowledge_items(title, content) VALUES ('Local note', 'Example content')"
        )

    backup = backup_database(tmp_path / "backup.sqlite3")
    restored = restore_database(backup, tmp_path / "restored.sqlite3")

    with connect() as live:
        assert live.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0] == 1
    import sqlite3

    with sqlite3.connect(restored) as recovered:
        assert recovered.execute(
            "SELECT event, details FROM audit_log"
        ).fetchone() == ("backup_test", "retained")
        assert recovered.execute(
            "SELECT title, content FROM knowledge_items"
        ).fetchone() == ("Local note", "Example content")
        assert recovered.execute("PRAGMA integrity_check").fetchone()[0] == "ok"


def test_backup_refuses_to_overwrite_existing_file(monkeypatch, tmp_path):
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path / "live"))
    destination = tmp_path / "existing.sqlite3"
    destination.write_bytes(b"keep this")
    try:
        backup_database(destination)
    except FileExistsError:
        pass
    else:
        raise AssertionError("backup must not overwrite an existing file")
    assert destination.read_bytes() == b"keep this"


def test_restore_refuses_to_overwrite_existing_database(monkeypatch, tmp_path):
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path / "live"))
    backup = backup_database(tmp_path / "backup.sqlite3")
    destination = tmp_path / "existing.sqlite3"
    destination.write_bytes(b"keep this")
    try:
        restore_database(backup, destination)
    except FileExistsError:
        pass
    else:
        raise AssertionError("restore must not overwrite an existing file")
    assert destination.read_bytes() == b"keep this"


def test_restore_rejects_invalid_backup_without_creating_target(tmp_path):
    source = tmp_path / "invalid.sqlite3"
    source.write_bytes(b"not a sqlite database")
    destination = tmp_path / "restored.sqlite3"
    try:
        restore_database(source, destination)
    except Exception:
        pass
    else:
        raise AssertionError("invalid backup must be rejected")
    assert not destination.exists()


def test_database_and_backup_permissions_are_private(monkeypatch, tmp_path):
    if os.name != "posix":
        return
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path / "private-state"))
    with connect():
        pass
    database = data_dir() / "delta-ai-cli.sqlite3"
    backup = backup_database(tmp_path / "private-backup.sqlite3")
    assert database.stat().st_mode & 0o777 == 0o600
    assert data_dir().stat().st_mode & 0o777 == 0o700
    assert backup.stat().st_mode & 0o777 == 0o600


def test_interactive_db_backup_and_restore_commands(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path / "live"))
    backup = tmp_path / "cli-backup.sqlite3"
    restored = tmp_path / "cli-restored.sqlite3"
    assert dispatch('db backup "{0}"'.format(backup)) is True
    assert dispatch('db restore "{0}" "{1}"'.format(backup, restored)) is True
    output = capsys.readouterr().out
    assert "Database backup created:" in output
    assert "Backup restored to a separate database file:" in output
    assert "The active database was not replaced." in output
    assert restored.is_file()



def test_knowledge_add_show_list_and_search(monkeypatch, tmp_path):
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path))
    item_id = add_knowledge_item("SQLite basics", "SQLite stores local structured data", "lesson")
    assert item_id == 1
    assert get_knowledge_item(item_id)["content"] == "SQLite stores local structured data"
    assert list_knowledge_items()[0]["title"] == "SQLite basics"
    assert search_knowledge_items("structured")[0]["id"] == item_id
    assert event_count() == 1


def test_knowledge_search_treats_wildcards_as_literal_text(monkeypatch, tmp_path):
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path))
    add_knowledge_item("Percent % sign", "An underscore _ is literal")
    assert len(search_knowledge_items("%")) == 1
    assert len(search_knowledge_items("_")) == 1
    assert search_knowledge_items("missing") == []


def test_knowledge_rejects_empty_and_oversized_values(monkeypatch, tmp_path):
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path))
    for values in (("", "content", "note"), ("title", "  ", "note")):
        try:
            add_knowledge_item(*values)
        except ValueError:
            pass
        else:
            raise AssertionError("empty knowledge values must be rejected")
    try:
        add_knowledge_item("x" * 201, "content")
    except ValueError:
        pass
    else:
        raise AssertionError("oversized title must be rejected")


def test_knowledge_delete_returns_false_for_missing_and_audits_success(monkeypatch, tmp_path):
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path))
    item_id = add_knowledge_item("Temporary", "Remove me")
    assert delete_knowledge_item(item_id) is True
    assert delete_knowledge_item(item_id) is False
    assert get_knowledge_item(item_id) is None
    assert event_count() == 2


def test_knowledge_commands_add_list_search_show_and_confirm_delete(
    monkeypatch, tmp_path, capsys
):
    import builtins

    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path))
    assert dispatch('knowledge add "Network note" "Check DNS resolution" reference') is True
    assert dispatch("knowledge list") is True
    assert dispatch('knowledge search "DNS"') is True
    assert dispatch("knowledge show 1") is True
    monkeypatch.setattr(builtins, "input", lambda prompt: "no")
    assert dispatch("knowledge delete 1") is True
    assert get_knowledge_item(1) is not None
    monkeypatch.setattr(builtins, "input", lambda prompt: "yes")
    assert dispatch("knowledge delete 1") is True
    assert get_knowledge_item(1) is None
    output = capsys.readouterr().out
    assert "Knowledge item added. ID: 1" in output
    assert "Network note" in output
    assert "Check DNS resolution" in output
    assert "Deletion cancelled." in output
    assert "Knowledge item deleted." in output


def test_knowledge_list_limit_is_bounded(monkeypatch, tmp_path):
    monkeypatch.setenv("DELTA_AI_DATA_DIR", str(tmp_path))
    for number in range(3):
        add_knowledge_item("Item {0}".format(number), "Content")
    assert len(list_knowledge_items(2)) == 2
    try:
        list_knowledge_items(101)
    except ValueError:
        pass
    else:
        raise AssertionError("list limit above 100 must be rejected")


def test_cli_accepts_english_commands_and_rejects_arabic_aliases(capsys):
    assert dispatch("help") is True
    assert "Available commands:" in capsys.readouterr().out
    for command in ("مساعدة", "حالة", "تشخيص", "خروج"):
        assert dispatch(command) is True
        assert "Unknown command" in capsys.readouterr().out
