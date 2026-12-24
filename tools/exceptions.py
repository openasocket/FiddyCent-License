"""Keep a private local register of written §9 decisions by evidence reference."""

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import stat
import sys
from uuid import uuid4


DEFAULT_REGISTER = Path.home() / ".fiddycent-private" / "exceptions.json"
MAX_BYTES = 4 * 1024 * 1024
MAX_DECISIONS = 1000
APPROVAL = ("release", "recipient", "scope", "approval_ref", "issued_at", "starts_at", "ends_at")
NOTICE = ("notice_ref", "effective_at")
TIMESTAMP = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)",
    re.ASCII,
)
DECISION_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}")


def timestamp(value):
    if not TIMESTAMP.fullmatch(value):
        raise ValueError("use a timestamp with seconds and an explicit UTC offset")
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def validate_fields(data, fields):
    if not isinstance(data, dict) or data.keys() != set(fields):
        raise ValueError("expected fields " + ", ".join(fields))
    for value in data.values():
        if not isinstance(value, str) or not value.strip():
            raise ValueError("each field must be a nonempty string")
    return {
        field: timestamp(value).isoformat() if field.endswith("_at") else value
        for field, value in data.items()
    }


def approval(data):
    value = validate_fields(data, APPROVAL)
    if value["starts_at"] >= value["ends_at"]:
        raise ValueError("ends_at must be later than starts_at")
    return value


def decision_id(value):
    if not DECISION_ID.fullmatch(value):
        raise ValueError("use a decision ID of 1 to 80 letters, digits, dots, underscores or hyphens")
    return value


def unique_object(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate JSON field")
    return data


def read_json(source):
    content = source.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ValueError("JSON exceeds the 4 MiB limit")
    return json.loads(content.decode("utf-8"), object_pairs_hook=unique_object)


def require_private(info, expected_type):
    if stat.S_IFMT(info.st_mode) != expected_type or info.st_uid != os.getuid():
        raise ValueError("use a private directory and regular file you own")
    if info.st_mode & 0o077:
        raise ValueError("remove group and other permissions from the register and its directory")


@contextmanager
def register_directory(path, create=False):
    import fcntl

    if not path.name or path.name == "..":
        raise ValueError("provide a register filename")
    directory = path.parent.resolve()
    if any(os.path.lexists(parent / ".git") for parent in (directory, *directory.parents)):
        raise ValueError("choose a register directory outside Git worktrees")
    if create:
        directory.mkdir(mode=0o700, exist_ok=True)
    try:
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except FileNotFoundError:
        raise ValueError("register directory is missing. Run init first") from None
    try:
        require_private(os.fstat(fd), stat.S_IFDIR)
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield fd
    finally:
        os.close(fd)


def load_register(directory, name):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(name, flags, dir_fd=directory), "rb") as source:
        info = os.fstat(source.fileno())
        require_private(info, stat.S_IFREG)
        if info.st_nlink != 1:
            raise ValueError("the register must have a single hard link")
        data = read_json(source)
    if not isinstance(data, dict) or len(data) > MAX_DECISIONS:
        raise ValueError("invalid register contents")
    for key, entry in data.items():
        decision_id(key)
        if not isinstance(entry, dict):
            raise ValueError("invalid decision")
        fields = {field: value for field, value in entry.items() if field != "revocation"}
        normalized = approval(fields)
        if "revocation" in entry:
            normalized["revocation"] = validate_fields(entry["revocation"], NOTICE)
        data[key] = normalized
    return data


def save_register(directory, name, data):
    content = (json.dumps(data, indent=2, sort_keys=True) + "\n").encode("utf-8")
    if len(content) > MAX_BYTES or len(data) > MAX_DECISIONS:
        raise ValueError("register capacity reached")
    temporary = ".exceptions-" + uuid4().hex
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
    fd = os.open(temporary, flags, 0o600, dir_fd=directory)
    try:
        with os.fdopen(fd, "wb") as output:
            output.write(content)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, name, src_dir_fd=directory, dst_dir_fd=directory)
    except BaseException:
        os.unlink(temporary, dir_fd=directory)
        raise


def status(entry, at):
    end = timestamp(entry["ends_at"])
    notice = entry.get("revocation")
    if notice:
        revoked = timestamp(notice["effective_at"])
        if revoked <= at and revoked <= end:
            return "revoked"
    if end <= at:
        return "expired"
    if timestamp(entry["starts_at"]) > at:
        return "scheduled"
    return "within-window"


def list_decisions(data, at):
    return [
        {"id": key, "release": entry["release"], "ends_at": entry["ends_at"],
         "status": status(entry, at)}
        for key, entry in sorted(data.items())
    ]


def record_decision(data, key, value):
    if key in data:
        existing = {field: data[key][field] for field in APPROVAL}
        if existing != value:
            raise ValueError("decision ID already has different approval details")
        return False
    data[key] = value
    return True


def revoke_decision(data, key, notice):
    entry = get_decision(data, key)
    if entry.get("revocation") == notice:
        return False
    if "revocation" in entry:
        raise ValueError("decision ID already has a different revocation notice")
    entry["revocation"] = notice
    return True


def get_decision(data, key):
    try:
        return data[key]
    except KeyError:
        raise ValueError("unknown decision ID") from None


def apply_command(directory, args, payload):
    name = args.register.name
    try:
        data = load_register(directory, name)
    except FileNotFoundError:
        if args.command != "init":
            raise ValueError("register is missing. Run init first") from None
        save_register(directory, name, {})
        return
    if args.command == "init":
        return
    if args.command == "record" and record_decision(data, args.id, payload):
        save_register(directory, name, data)
    if args.command == "revoke" and revoke_decision(data, args.id, payload):
        save_register(directory, name, data)
    if args.command == "list":
        return list_decisions(data, args.at)
    if args.command == "show":
        entry = get_decision(data, args.id)
        return {"id": args.id, **entry, "status": status(entry, args.at)}
    return None


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--register", type=Path, default=DEFAULT_REGISTER,
                        help="path to the register JSON in a private directory outside Git")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="initialize the register")
    commands.add_parser("record", help="record an issued approval from JSON on standard input")
    commands.add_parser("revoke", help="record written revocation from JSON on standard input")
    commands.add_parser("list", help="list decisions with their recorded status")
    commands.add_parser("show", help="show a decision and its evidence references")
    for command in ("record", "revoke", "show"):
        commands.choices[command].add_argument("id", help="decision ID")
    for command in ("list", "show"):
        commands.choices[command].add_argument("--at", help="timestamp for evaluating status")
    return parser.parse_args(argv)


def main(argv=None):
    if os.name != "posix":
        print("exceptions: a POSIX system with private file permissions is required", file=sys.stderr)
        return 1
    args = parse_args(argv)
    try:
        args.register = args.register.expanduser()
        payload = None
        if hasattr(args, "id"):
            decision_id(args.id)
        if hasattr(args, "at"):
            args.at = timestamp(args.at) if args.at is not None else datetime.now(timezone.utc)
        if args.command == "record":
            payload = approval(read_json(sys.stdin.buffer))
        if args.command == "revoke":
            payload = validate_fields(read_json(sys.stdin.buffer), NOTICE)
        with register_directory(args.register, create=args.command == "init") as directory:
            result = apply_command(directory, args, payload)
        if result is not None:
            print(json.dumps(result, indent=2))
    except (OSError, RuntimeError, ValueError, OverflowError) as error:
        print(f"exceptions: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
