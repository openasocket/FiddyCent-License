# Add package license metadata

Pass `--metadata` to list which existing root manifests would change and which license fields the installer would set. Include `--apply` to write the reviewed changes. The installer uses Python 3.11 or later for TOML manifests and Python 3.9 or later for npm-only metadata.

| Root manifest | Previewed fields |
| --- | --- |
| `package.json` | `"license": "SEE LICENSE IN LICENSE"` |
| `Cargo.toml` | `license-file = "LICENSE"` in `[package]` |
| `pyproject.toml` | `license = "LicenseRef-FiddyCent"` in `[project]` and a `license-files` array covering `LICENSE`, `SCHEDULE-A-FORBIDDEN-ENTITIES.md` and `NOTICE.md` |

The helper leaves matching declarations and existing Python notice patterns in place. It inserts missing fields into ordinary TOML table sections and adds missing paths to an existing `license-files` array. It preserves comments, whitespace and other manifest entries.

If a license declaration conflicts, a manifest is malformed or a TOML section cannot be located safely, the metadata preview reports an error. Conflicts include Cargo license expressions and inherited license fields, legacy npm license objects or lists, and Python legacy license tables, dynamic license fields and license classifiers in `[project]` or `[tool.poetry]`. Resolve the relevant fields before retrying, or omit `--metadata` and edit the manifest by hand.

For Python packaging, use a backend that supports PEP 639. If the backend previously discovered extra notice files implicitly, include those paths or patterns in `license-files`. Inspect the built package for the complete release documents and third-party notices. See the [adoption guide](adopt.md#package-metadata) for packaging references.
