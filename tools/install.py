"""Preview or install a FiddyCent release in an existing project directory."""

import argparse
from contextlib import ExitStack, suppress
from dataclasses import dataclass
import fcntl
import json
import os
from pathlib import Path
import re
import stat
import sys
from typing import Optional
from uuid import uuid4

if __package__:
    from . import managed, render
else:
    import managed
    import render


MANIFESTS = ("package.json", "Cargo.toml", "pyproject.toml")
BADGE_SOURCE = Path(__file__).resolve().parents[1] / "assets/badge.svg"
DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
FILE_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
MAX_BYTES = 16 * 1024 * 1024
ALTERNATE_LICENSE = re.compile(
    r"(?:licen[cs]e(?:[-_](?:mit|apache(?:-2\.0)?))?|copying|unlicense)"
    r"(?:\.(?:md|txt|rst|markdown|adoc|html))?",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class File:
    data: bytes
    mode: int
    identity: tuple


@dataclass(frozen=True)
class Change:
    path: str
    before: Optional[File]
    after: bytes
    preview: tuple = ()


def read_bytes(source):
    data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Input file exceeds 16 MiB")
    return data


def read_snapshot(parent, name):
    if parent is None:
        return None
    try:
        fd = os.open(name, FILE_FLAGS, dir_fd=parent)
    except FileNotFoundError:
        return None
    except OSError as error:
        raise ValueError(f"Cannot safely open {name}: {error.strerror}") from error
    return read_regular(fd, name)


def read_regular(fd, name):
    with ExitStack() as opened:
        opened.callback(os.close, fd)
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError(f"Expected a regular file at {name}")
        with os.fdopen(fd, "rb", closefd=False) as source:
            return File(read_bytes(source), stat.S_IMODE(info.st_mode), (info.st_dev, info.st_ino))


class Project:
    def __init__(self, root, opened):
        self.dirs = {"": root}
        self.opened = opened

    def location(self, path, created=None):
        parent, _, name = path.rpartition("/")
        if parent not in self.dirs:
            try:
                fd = os.open(parent, DIRECTORY_FLAGS, dir_fd=self.dirs[""])
            except FileNotFoundError:
                if created is None:
                    return None, name
                os.mkdir(parent, dir_fd=self.dirs[""])
                created.callback(os.rmdir, parent, dir_fd=self.dirs[""])
                fd = os.open(parent, DIRECTORY_FLAGS, dir_fd=self.dirs[""])
            except OSError as error:
                raise ValueError(f"Expected a regular directory at {parent}") from error
            self.opened.callback(os.close, fd)
            self.dirs[parent] = fd
        return self.dirs[parent], name

    def read(self, path):
        return read_snapshot(*self.location(path))


def parse_release(raw):
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=render.unique_fields)
    except RecursionError as error:
        raise ValueError("Release JSON is nested too deeply") from error
    render.validate_release(data)
    return data


def read_release(path):
    # The release input is supplied by the caller and may live outside the project.
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
    return parse_release(read_regular(fd, path).data)


def readme_update(before, snippets, new_snippet, badge):
    text = before.data.decode("utf-8") if before else ""
    end_of_line = "\r\n" if "\r\n" in text and "\n" not in text.replace("\r\n", "") else "\n"
    markers = [list(re.finditer(r"(?m)^" + re.escape(marker) + r"(?=\r?$)", text))
               for marker in (managed.BEGIN, managed.END)]
    if all(text.count(marker) == 0 for marker in (managed.BEGIN, managed.END)):
        separator = ""
        if text and not text.endswith(end_of_line * 2):
            separator = end_of_line * (1 if text.endswith(end_of_line) else 2)
        block = managed.block(new_snippet, badge).replace("\n", end_of_line)
        return text + separator + block + end_of_line, badge
    if any(len(matches) != 1 for matches in markers) or any(
        text.count(marker) != 1 for marker in (managed.BEGIN, managed.END)
    ):
        raise ValueError("README.md has missing, repeated or misplaced FiddyCent markers")
    start = markers[0][0].start()
    end = markers[1][0].end()
    if start >= end:
        raise ValueError("README.md has misplaced FiddyCent markers")
    existing = text[start:end]
    if "\r\n" in existing and "\n" not in existing.replace("\r\n", ""):
        end_of_line = "\r\n"
    existing = existing.replace("\r\n", "\n")
    for installed_badge in (False, True):
        if any(existing == managed.block(snippet, installed_badge) for snippet in snippets):
            badge = badge or installed_badge
            updated = managed.block(new_snippet, badge).replace("\n", end_of_line)
            return text[:start] + updated + text[end:], badge
    raise ValueError("README.md has changes inside the FiddyCent markers")


def canonical_change(path, before, target, prior=None):
    if before and before.data not in (target, prior):
        raise ValueError(f"Conflicting contents at {path}")
    return Change(path, before, target)


def metadata_preview(name, metadata):
    if name == "package.json":
        return (f"license = {json.dumps(metadata.NPM_LICENSE)}",)
    if name == "Cargo.toml":
        return (f"[package] license-file = {json.dumps(metadata.LICENSE_FILES[0])}",)
    return (
        f"[project] license = {json.dumps(metadata.PYTHON_LICENSE)}",
        f"[project] license-files includes {json.dumps(metadata.LICENSE_FILES)}",
    )


def metadata_changes(project):
    changes = []
    for name in MANIFESTS:
        existing = project.read(name)
        if existing is None:
            continue
        if __package__:
            from . import metadata
        else:
            import metadata
        try:
            updated = metadata.update(name, existing.data.decode("utf-8"))
        except ValueError as error:
            raise ValueError(f"{name}: {error}") from error
        changes.append(Change(name, existing, updated.encode("utf-8"), metadata_preview(name, metadata)))
    return changes


def make_plan(project, release, badge, metadata):
    with os.scandir(project.dirs[""]) as entries:
        for entry in entries:
            if entry.name != "LICENSE" and ALTERNATE_LICENSE.fullmatch(entry.name):
                raise ValueError(f"Review the existing alternate license file {entry.name} before installing")
    config = project.read(managed.CONFIG)
    prior_release = parse_release(config.data) if config else None
    if prior_release:
        for field in ("project", "repository"):
            if prior_release[field] != release[field]:
                raise ValueError(f"Release {field} does not match the installed configuration")
        if prior_release != release and prior_release["release"] == release["release"]:
            raise ValueError("Choose a different release identifier to change the release configuration")
    desired = render.documents(render.template_values(release), readme=True)
    prior = render.documents(render.template_values(prior_release), readme=True) if prior_release else {}
    snippet = desired.pop("README-license.md")
    changes = []
    for path, contents in desired.items():
        prior_contents = prior[path].encode("utf-8") if path in prior else None
        changes.append(canonical_change(path, project.read(path), contents.encode("utf-8"), prior_contents))

    readme = project.read("README.md")
    text, badge = readme_update(readme, [snippet, prior.get("README-license.md", snippet)], snippet, badge)
    changes.append(Change("README.md", readme, text.encode("utf-8")))
    if badge:
        changes.append(canonical_change(managed.BADGE, project.read(managed.BADGE), BADGE_SOURCE.read_bytes()))
    if metadata:
        changes.extend(metadata_changes(project))
    encoded = (json.dumps(release, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    changes.append(Change(managed.CONFIG, config, encoded))
    return [change for change in changes if change.before is None or change.before.data != change.after]


def unlink_if_present(name, parent):
    with suppress(FileNotFoundError):
        os.unlink(name, dir_fd=parent)


def clean_backup(backup, parent, retained):
    if backup not in retained:
        unlink_if_present(backup, parent)


def stage(change, parent, name, temporary, retained):
    destination = ".fiddycent-" + uuid4().hex
    fd = os.open(destination, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o666, dir_fd=parent)
    temporary.callback(unlink_if_present, destination, parent)
    with os.fdopen(fd, "wb") as output:
        output.write(change.after)
        if change.before:
            output.flush()
            os.fchmod(fd, change.before.mode)
    backup = None
    if change.before:
        backup = ".fiddycent-" + uuid4().hex
        os.link(name, backup, src_dir_fd=parent, dst_dir_fd=parent, follow_symlinks=False)
        temporary.callback(clean_backup, backup, parent, retained)
        if read_snapshot(parent, backup) != change.before:
            raise ValueError(f"{change.path} changed while preparing the installation")
    return destination, backup, read_snapshot(parent, destination)


def restore(change, parent, name, backup, installed, retained):
    if backup is not None:
        retained.add(backup)
    try:
        if read_snapshot(parent, name) != installed:
            raise ValueError(f"{change.path} changed after it was installed")
        if backup is None:
            os.unlink(name, dir_fd=parent)
        else:
            os.replace(backup, name, src_dir_fd=parent, dst_dir_fd=parent)
            retained.remove(backup)
    except (ValueError, OSError) as error:
        directory = change.path.rpartition("/")[0]
        recovery = f" Original saved at {Path(directory) / backup}." if backup else ""
        raise ValueError(f"Could not restore {change.path}: {error}.{recovery}") from error


def apply_plan(project, changes):
    with ExitStack() as created, ExitStack() as temporary, ExitStack() as rollback:
        retained = set()
        staged = []
        for change in changes:
            parent, name = project.location(change.path, created)
            destination, backup, installed = stage(change, parent, name, temporary, retained)
            staged.append((change, parent, name, destination, backup, installed))
        for change, parent, name, destination, backup, installed in staged:
            if read_snapshot(parent, name) != change.before:
                raise ValueError(f"{change.path} changed while preparing the installation")
            if backup is None:
                os.link(destination, name, src_dir_fd=parent, dst_dir_fd=parent)
            else:
                os.replace(destination, name, src_dir_fd=parent, dst_dir_fd=parent)
            rollback.callback(restore, change, parent, name, backup, installed, retained)
        rollback.pop_all()
        created.pop_all()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("release", type=Path, help="release JSON containing public fields")
    parser.add_argument("directory", type=Path, help="existing project directory")
    parser.add_argument("--apply", action="store_true", help="write the planned changes")
    parser.add_argument("--badge", action="store_true", help="install the local README badge")
    parser.add_argument("--metadata", action="store_true", help="update supported root package manifests")
    args = parser.parse_args()
    try:
        with ExitStack() as opened:
            root = os.open(args.directory, DIRECTORY_FLAGS)
            opened.callback(os.close, root)
            try:
                fcntl.flock(root, (fcntl.LOCK_EX if args.apply else fcntl.LOCK_SH) | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise ValueError("Another installer is using this project directory") from error
            project = Project(root, opened)
            changes = make_plan(project, read_release(args.release), args.badge, args.metadata)
            if args.apply:
                apply_plan(project, changes)
            for change in changes:
                operation = "Update" if change.before else "Create"
                print(f"{operation} {change.path}")
                if not args.apply:
                    for detail in change.preview:
                        print(f"  {detail}")
            if not changes:
                print("Files already match this release.")
            elif not args.apply:
                print("Preview only. Use --apply to write these changes.")
    except (ValueError, OSError) as error:
        print(f"install: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
