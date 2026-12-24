"""Prepare conservative license metadata edits without writing any files."""

import json
import re

if __package__:
    from .render import SCHEDULE, unique_fields
else:
    from render import SCHEDULE, unique_fields

NPM_LICENSE = "SEE LICENSE IN LICENSE"
PYTHON_LICENSE = "LicenseRef-FiddyCent"
LICENSE_FILES = ("LICENSE", SCHEDULE, "NOTICE.md")
NEWLINE = re.compile(r"\r\n|\n|\r")


def _invalid_constant(_constant):
    raise ValueError("invalid JSON numeric constant")


def _npm(text):
    data = json.loads(text, object_pairs_hook=unique_fields, parse_constant=_invalid_constant)
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    if "licenses" in data:
        raise ValueError("resolve the legacy licenses field before installing")
    if "license" in data:
        if data["license"] != NPM_LICENSE:
            raise ValueError("the existing license conflicts with FiddyCent")
        return text

    padding = re.match(r"[ \t\r\n]*\{([ \t\r\n]*)", text)
    whitespace = padding[1]
    offset = padding.end()
    entry = f'"license": "{NPM_LICENSE}"'
    if data:
        entry += "," + whitespace
    elif NEWLINE.search(whitespace):
        entry = "  " + entry + whitespace
    return text[:offset] + entry + text[offset:]


def _string_array(table, section, field):
    values = table.get(field, [])
    if not isinstance(values, list) or any(not isinstance(value, str) for value in values):
        raise ValueError(f"{section}.{field} must be an array of strings")
    return values


def _check_classifiers(table, section):
    classifiers = _string_array(table, section, "classifiers")
    if any(value.strip().startswith("License ::") for value in classifiers):
        raise ValueError(f"resolve Python license classifiers in [{section}] before installing")


def _license_patterns(data, project):
    if {"license", "license-files"} & set(_string_array(project, "project", "dynamic")):
        raise ValueError("resolve dynamic license metadata before installing")
    _check_classifiers(project, "project")
    tool = data.get("tool", {})
    for backend, field in (("poetry", "license"), ("setuptools", "license-files")):
        backend_config = tool.get(backend) if isinstance(tool, dict) else None
        if not isinstance(backend_config, dict):
            continue
        if field in backend_config:
            raise ValueError(f"resolve tool.{backend}.{field} before installing")
        if backend == "poetry":
            _check_classifiers(backend_config, "tool.poetry")
    return _string_array(project, "project", "license-files")


def _only_match(pattern, text, message):
    matches = re.finditer(pattern, text, re.MULTILINE)
    match = next(matches, None)
    if match is None or next(matches, None) is not None:
        raise ValueError(message)
    return match


def _extend_patterns(text, section_end, new_patterns, existing, newline):
    body = text[section_end:]
    next_section = re.search(r"^[ \t]*\[", body, re.MULTILINE)
    scope = body[:next_section.start()] if next_section else body
    array = _only_match(
        r"""^([ \t]*)(?:license-files|"license-files"|'license-files')[ \t]*=[ \t]*\[""",
        scope, "cannot locate the existing project.license-files array safely",
    )
    offset = section_end + array.end()
    values = [json.dumps(pattern) for pattern in new_patterns]
    if re.match(r"[ \t]*\r?\n", text[offset:]):
        prefix = newline + array[1] + "    "
        addition = "".join(prefix + value + "," for value in values)
    else:
        addition = ", ".join(values) + (", " if existing else "")
    return text[:offset] + addition + text[offset:]


def _replace_toml(text, section, fields, new_patterns, existing):
    header = _only_match(
        rf"""^[ \t]*\[[ \t]*(?:{section}|"{section}"|'{section}')[ \t]*\][ \t]*(?:#[^\r\n]*)?(\r?\n|\Z)""",
        text, f"cannot locate a unique [{section}] header",
    )
    match = NEWLINE.search(text)
    newline = header[1] or (match[0] if match else "\n")
    offset = header.end()
    if new_patterns:
        text = _extend_patterns(text, offset, new_patterns, existing, newline)
    if fields:
        addition = newline.join(f"{key} = {json.dumps(value)}" for key, value in fields.items())
        if header[1]:
            addition += newline
        else:
            addition = newline + addition
        text = text[:offset] + addition + text[offset:]
    return text


def _toml(filename, text):
    try:
        import tomllib
    except ImportError:
        raise ValueError("TOML metadata edits require Python 3.11 or later") from None

    # Compare the parsed documents even when unrelated TOML floats contain NaN.
    def parse(source):
        return tomllib.loads(source, parse_float=lambda value: (value,))

    data = parse(text)
    cargo = filename == "Cargo.toml"
    section = "package" if cargo else "project"
    package = data.get(section)
    if not isinstance(package, dict):
        raise ValueError(f"expected an existing [{section}] table")
    field, value = ("license-file", "LICENSE") if cargo else ("license", PYTHON_LICENSE)
    if (cargo and "license" in package) or package.get(field, value) != value:
        raise ValueError("the existing license conflicts with FiddyCent")

    fields = {} if field in package else {field: value}
    existing = [] if cargo else _license_patterns(data, package)
    missing = [] if cargo else [path for path in LICENSE_FILES if path not in existing]
    extend = missing if "license-files" in package else []
    if missing and not extend:
        fields["license-files"] = missing
    if not fields and not extend:
        return text

    changed = _replace_toml(text, section, fields, extend, existing)
    package.update(fields)
    if extend:
        package["license-files"] = extend + existing
    if parse(changed) != data:
        raise ValueError("could not safely edit the intended TOML fields")
    return changed


def update(filename: str, text: str) -> str:
    """Return updated manifest text, or raise ValueError if the edit is unsafe."""
    try:
        if filename == "package.json":
            return _npm(text)
        if filename in ("Cargo.toml", "pyproject.toml"):
            return _toml(filename, text)
        raise ValueError("unsupported package manifest")
    except (ValueError, RecursionError) as error:
        detail = "manifest nesting is too deep" if isinstance(error, RecursionError) else str(error)
        raise ValueError(f"{filename}: {detail}") from None
