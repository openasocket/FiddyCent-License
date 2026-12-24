# Install FiddyCent in a project

Use the installer from the FiddyCent checkout with Python 3.9 or later on macOS or Linux. Prepare a public release configuration with the [adoption guide](adopt.md).

```sh
python3 tools/install.py build/first/release.json ../my-project
python3 tools/install.py build/first/release.json ../my-project --apply
```

Use an existing project directory. The first command lists the files the installer would create or update. Writing requires the full `--apply` flag. Review that plan before using `--apply`.

The installer places `LICENSE`, `NOTICE.md` and `SCHEDULE-A-FORBIDDEN-ENTITIES.md` at the project root. It saves the normalized public configuration in `.fiddycent/release.json` and creates or updates the FiddyCent section of `README.md`.

## Optional changes

```sh
python3 tools/install.py build/first/release.json ../my-project --badge --metadata
python3 tools/install.py build/first/release.json ../my-project --badge --metadata --apply
```

- `--badge` copies the [local badge](../assets/badge.svg) to `assets/fiddycent-badge.svg` and adds it to the managed README section. Updates keep a previously installed badge.
- `--metadata` adds license declarations to existing root `package.json`, `Cargo.toml` and `pyproject.toml` files. TOML edits require Python 3.11 or later. The preview shows the intended license fields and the required Python license file entries for manifests with planned changes.

## Update a release

Commit the current release configuration and its documents in your project before updating. Create a separate release input with a new release identifier. Keep the project name and repository URL from the installed configuration. Run the preview and apply commands with that input to update the managed files. Earlier configurations remain available from your Git history. You can run the same command again for an unchanged release.

The installer checks existing managed files against the requested release or the previously installed configuration. It preserves README text outside the FiddyCent markers. A conflicting document, edited or malformed README block, or conflicting metadata stops the installation before writes. The installer also stops when it finds an alternate top-level license name such as `LICENSE.md`, `LICENCE.txt` or `COPYING`. Review the existing terms and resolve the conflict before applying. Symlinks and special files at targeted paths also stop installation. Use a working tree where other tools are idle during apply. If a write fails during apply, the installer attempts to restore the files it already changed.
