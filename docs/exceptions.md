# Private exception register

Use the register to track written decisions already issued under §9 of the license for a specific release. The licensor issues the decision separately through the contact identified in that release. Use the [written exception form](../templates/EXCEPTION.md) to prepare the decision and the [license template](../templates/LICENSE.md) to locate §§9–10.

## Set up the register

Run from a FiddyCent checkout with Python 3.9 or later on macOS or Linux.

```sh
python3 tools/exceptions.py init
```

The default file is `~/.fiddycent-private/exceptions.json`. The command creates a directory with mode `0700` and a file with mode `0600`. For a different location, place `--register /private/path/exceptions.json` before each subcommand. Choose an unsynced directory outside Git worktrees with an existing parent directory. Store backups with the same access restrictions.

## Record an issued approval

Retain the release's license and Schedule A, the attributable written approval, and delivery evidence in your private records. Use the issued decision's ID and reference. Identify the project and exact release or commit in `release`. In `scope`, capture the specific acts, materials, conditions, and any designation override in the written decision. Enter an explicit time zone for each timestamp.

Store the input as a private JSON file and pass it on standard input. The following example uses fictional identifiers.

```json
{
  "release": "example-project v1.2 commit abc123",
  "recipient": "recipient-42",
  "scope": "Evaluate build A internally. No redistribution or designation override.",
  "approval_ref": "private-record-101",
  "issued_at": "2026-01-01T09:00:00-05:00",
  "starts_at": "2026-01-01T09:00:00-05:00",
  "ends_at": "2026-02-01T00:00:00Z"
}
```

```sh
python3 tools/exceptions.py record EX-1 < ~/.fiddycent-private/approval.json
python3 tools/exceptions.py list
python3 tools/exceptions.py show EX-1
python3 tools/exceptions.py show EX-1 --at 2026-01-15T12:00:00Z
```

`list` prints release, recorded status, and end time for each decision. `show` also prints the scope and evidence references. Keep the output private. Status uses the current time in UTC by default. The recorded window includes its start and excludes its end. Use the underlying written decision when confirming scope, authority, or subsequent changes.

## Record a written revocation

Review the written decision's revocation terms. Use `revoke` for a notice covering the entire exception after retaining the notice and receipt evidence. Enter the effective time supported by the notice and the applicable terms. Review partial revocations, superseding decisions, and reinstatements using the underlying written records.

```json
{
  "notice_ref": "private-record-102",
  "effective_at": "2026-01-15T12:00:00Z"
}
```

```sh
python3 tools/exceptions.py revoke EX-1 < ~/.fiddycent-private/notice.json
python3 tools/exceptions.py show EX-1
```

A recorded revocation takes effect in the status display at the specified time. An exception that expired before that time stays expired in the display. Repeat an identical `record` or `revoke` command to retry an interrupted write. The register preserves the original approval and accepts up to 1,000 decisions or 4 MiB of JSON.
