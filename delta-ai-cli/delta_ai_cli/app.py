"""Interactive local-first CLI. No arbitrary shell execution."""
from __future__ import annotations

import argparse
import json
import shlex
import sqlite3
import sys

from . import __version__
from .diagnostics import collect, export_report
from .storage import (
    add_knowledge_item, backup_database, data_dir, delete_knowledge_item,
    event_count, get_knowledge_item, list_knowledge_items, record_event,
    restore_database, search_knowledge_items,
)

BANNER = r"""
 ____       _ _          _    ___
|  _ \  ___| | |_ __ _  / \  |_ _|
| | | |/ _ \ | __/ _` |/ _ \  | |
| |_| |  __/ | || (_| / ___ \ | |
|____/ \___|_|\__\__,_/_/   \___|
       LOCAL MOBILE & CYBERSECURITY ASSISTANT
"""

HELP = """Available commands:
  help       Show this help
  status     Show version, platform and local data location
  doctor     Run read-only environment diagnostics
  db         Show database status; use 'db backup PATH' or 'db restore BACKUP PATH'
  knowledge  Manage local notes: add, list, search, show, delete
  exit       Exit Delta AI

Knowledge is stored locally in SQLite. Deletion requires confirmation.
Safety: diagnostics are read-only. External commands and device operations
are not executed automatically and require a later approval-controlled adapter.
"""


def print_status() -> None:
    info = collect()
    print("Delta AI", __version__)
    print("Platform :", info["environment"]["runtime"])
    print("OS       : {0} {1}".format(info["os"], info["release"]))
    print("Machine  : {0} ({1})".format(info["machine"], info["python_bits"]))
    print("Python   :", info["python"])
    print("Data     :", data_dir())


def print_doctor() -> None:
    info = collect()
    environment = info["environment"]
    print("Read-only environment report")
    for key in ("os", "release", "machine", "python", "python_bits"):
        print("{0:12}: {1}".format(key, info[key]))
    print("\nRuntime environment:")
    print("  Runtime          :", environment["runtime"])
    print("  Distribution     :", environment["distribution_name"])
    print("  Effective UID    :", environment["effective_uid"])
    print("  UID is zero here :", environment["uid_is_zero"])
    print("  UID scope        :", environment["uid_scope"])
    print("  Termux path seen :", environment["termux_prefix_visible"])
    print("  USB access       :", environment["usb_access"])
    print("\nCapabilities:")
    for name, state in info["capabilities"].items():
        print("  {0:26} {1}".format(name, state))
    print("\nOptional tools (presence only; none are executed):")
    for name, path in info["available_tools"].items():
        print("  {0:10} {1}".format(name, path or "not installed"))
    print("\nUSB note:", info["usb_note"])


def dispatch(command: str) -> bool:
    normalized = command.strip().lower()
    if not normalized:
        return True
    try:
        parts = shlex.split(command)
    except ValueError as error:
        print("Invalid command syntax:", error)
        return True
    if normalized in ("exit", "quit", "q", "خروج"):
        print("Delta AI: session ended.")
        return False
    if normalized in ("help", "مساعدة", "?"):
        print(HELP)
    elif normalized in ("status", "حالة"):
        print_status()
        record_event("status")
    elif normalized in ("doctor", "تشخيص"):
        print_doctor()
        record_event("doctor", "read-only host diagnostics")
    elif parts and parts[0].lower() in ("knowledge", "k"):
        action = parts[1].lower() if len(parts) > 1 else "help"
        try:
            if action == "add" and len(parts) in (4, 5):
                item_type = parts[4] if len(parts) == 5 else "note"
                item_id = add_knowledge_item(parts[2], parts[3], item_type)
                print("Knowledge item added. ID:", item_id)
            elif action == "list" and len(parts) in (2, 3):
                limit = int(parts[2]) if len(parts) == 3 else 20
                items = list_knowledge_items(limit)
                if not items:
                    print("Knowledge base is empty.")
                for item in items:
                    print("#{id} [{item_type}] {title}".format(**item))
            elif action == "search" and len(parts) == 3:
                items = search_knowledge_items(parts[2])
                if not items:
                    print("No matching knowledge items.")
                for item in items:
                    print("#{id} [{item_type}] {title}".format(**item))
            elif action == "show" and len(parts) == 3:
                item = get_knowledge_item(int(parts[2]))
                if item is None:
                    print("Knowledge item not found.")
                else:
                    print("#{id} [{item_type}] {title}".format(**item))
                    print("Created:", item["created_at"])
                    print("\n" + item["content"])
            elif action == "delete" and len(parts) == 3:
                item_id = int(parts[2])
                item = get_knowledge_item(item_id)
                if item is None:
                    print("Knowledge item not found.")
                else:
                    answer = input("Delete knowledge item #{0} ({1})? [y/N] ".format(
                        item_id, item["title"]
                    )).strip().lower()
                    if answer in ("y", "yes"):
                        if delete_knowledge_item(item_id):
                            print("Knowledge item deleted.")
                        else:
                            print("Knowledge item no longer exists.")
                    else:
                        print("Deletion cancelled.")
            else:
                print("Knowledge commands:")
                print('  knowledge add "TITLE" "CONTENT" [TYPE]')
                print("  knowledge list [LIMIT]")
                print('  knowledge search "QUERY"')
                print("  knowledge show ID")
                print("  knowledge delete ID")
        except (ValueError, sqlite3.Error) as error:
            print("Knowledge command failed:", error)
    elif parts and parts[0].lower() in ("db", "database"):
        action = parts[1].lower() if len(parts) > 1 else "status"
        if action == "status" and len(parts) <= 2:
            print("Database:", data_dir() / "delta-ai-cli.sqlite3")
            print("Audit events:", event_count())
        elif action == "backup" and len(parts) == 3:
            try:
                destination = backup_database(parts[2])
                print("Database backup created:", destination)
            except (OSError, sqlite3.Error, RuntimeError) as error:
                print("Database backup failed:", error)
        elif action == "restore" and len(parts) == 4:
            try:
                destination = restore_database(parts[2], parts[3])
                print("Backup restored to a separate database file:", destination)
                print("The active database was not replaced.")
            except (OSError, sqlite3.Error, RuntimeError) as error:
                print("Database restore failed:", error)
        else:
            print("Usage:")
            print("  db status")
            print('  db backup "PATH"')
            print('  db restore "BACKUP_PATH" "NEW_DATABASE_PATH"')
    else:
        print("Unknown command. Type 'help'.")
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="delta-ai", description="Delta AI local CLI")
    parser.add_argument("--version", action="version", version="Delta AI {0}".format(__version__))
    parser.add_argument("--doctor", action="store_true", help="run read-only diagnostics and exit")
    parser.add_argument("--json", action="store_true", help="with --doctor, emit JSON")
    parser.add_argument(
        "--export-diagnostics",
        metavar="PATH",
        help="with --doctor, create a JSON report at PATH (refuses to overwrite)",
    )
    args = parser.parse_args(argv)
    if args.export_diagnostics and not args.doctor:
        parser.error("--export-diagnostics requires --doctor")
    if args.json and args.export_diagnostics:
        parser.error("--json and --export-diagnostics cannot be combined")
    if args.doctor:
        result = collect()
        if args.export_diagnostics:
            try:
                destination = export_report(args.export_diagnostics, result)
            except OSError as error:
                print("Could not export diagnostics: {0}".format(error), file=sys.stderr)
                return 1
            print("Diagnostics exported:", destination)
            record_event("doctor_export", str(destination))
        elif args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
            record_event("doctor", "one-shot")
        else:
            print_doctor()
            record_event("doctor", "one-shot")
        return 0

    print(BANNER)
    print("Version:", __version__, "| Data:", data_dir())
    print("Type 'help' for commands. Diagnostics are read-only.\n")
    while True:
        try:
            command = input("DELTA > ")
        except (EOFError, KeyboardInterrupt):
            print("\nDelta AI: session ended.")
            return 0
        if not dispatch(command):
            return 0


if __name__ == "__main__":
    sys.exit(main())
