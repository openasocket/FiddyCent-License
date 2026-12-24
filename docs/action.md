# Verify a FiddyCent release

Run `check.py` from a FiddyCent checkout with Python 3.9 or later. It validates the release configuration and compares `LICENSE`, `SCHEDULE-A-FORBIDDEN-ENTITIES.md` and `NOTICE.md` byte for byte against the renderer. [Checker source](../tools/check.py)

```sh
python3 tools/check.py ../your-project
python3 tools/check.py ../your-project --readme
python3 tools/check.py ../your-project --badge
python3 tools/check.py examples/anthropic --config examples/anthropic/release.json
```

The default project directory is the current directory. The default configuration is `.fiddycent/release.json` inside that project. An explicit `--config` path is relative to your current directory. The checker reports missing, changed or invalid files and exits with a nonzero status. It is read-only.

Use `--readme` to check the text between the installer’s README markers. You can edit the surrounding README. The managed block may include the badge link. Use `--badge` to also require that link and verify that `assets/fiddycent-badge.svg` matches the framework badge.

## Use the GitHub action

Add the composite action as a step after checkout on a runner with Bash and Python 3.9 or later. Replace `OWNER/FIDDYCENT_REPOSITORY` with the FiddyCent repository and `FRAMEWORK_COMMIT_SHA` with the full commit SHA used to generate your release files. [Action source](../action.yml)

```yaml
- name: Verify FiddyCent release files
  uses: OWNER/FIDDYCENT_REPOSITORY@FRAMEWORK_COMMIT_SHA
  with:
    readme: 'true'
    badge: 'true'
```

Use `directory` when the project sits below the workspace root. Use `config` to specify an alternate release JSON path. Both inputs are relative to the workspace. The `readme` and `badge` inputs accept `'true'` or `'false'` and default to `'false'`. The `badge` input also enables the README check.

[See the framework smoke test](../.github/workflows/check.yml) · [Return to the adoption guide](adopt.md)
