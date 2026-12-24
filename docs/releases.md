# Review changes to Schedule A

Rill added Juniper Ferry in 1.5. A maintainer reviewing that change wants to see the new name, confirm Eastmere Works stayed on the list and keep the original 1.4 files intact.

Run the following from the framework checkout with Python 3.9 or later.

```sh
python3 tools/history.py examples/rill/1.4/release.json examples/rill/1.5/release.json
```

```text
Rill · Schedule A

1.4 -> 1.5
  + Juniper Ferry
  1 unchanged
```

Supply two or more configurations in chronological order. The tool compares consecutive releases in the order you give them. Add `--json` to see the exact names added, removed and unchanged. Versions must be distinct, with the same project and repository. Changes in spelling count as a removal and an addition. Reordering names alone leaves the membership unchanged.

## Carry names forward

For a hypothetical 1.6, remove Eastmere Works and add another organization. Check the change against 1.5 before publishing.

```sh
python3 tools/prepare.py build/rill-next --from examples/rill/1.5/release.json \
  --release 1.6 --remove "Eastmere Works" --deny "Maple Harbor"
python3 tools/history.py examples/rill/1.5/release.json build/rill-next/release.json
python3 tools/render.py build/rill-next/release.json build/rill-next --readme --check
```

Use the exact previous spelling for `--remove`. Repeat `--remove` or `--deny` for more changes. The tool rejects an unknown removal or a removed name supplied again in the same command. Review the resulting §13 before using the [installer](install.md). Keep an original copy of each version’s files, including its configuration.

## Share names across projects

A preset contains one array of public legal names. Save the following as `my-list.json` or create a preset in the [browser builder](builder.md).

```json
{
  "entities": ["Eastmere Works", "Juniper Ferry"]
}
```

```sh
python3 tools/prepare.py build/first --preset my-list.json
```

Repeat `--preset` to merge lists. A preset adds names in order, skipping names already present regardless of case. The built-in [Anthropic preset](../presets/anthropic.json) applies only when you choose `--preset anthropic`. See its [example README](../examples/anthropic/README.md).

Presets copy values into one release. Editing a preset later leaves earlier releases intact. Use the [private register](exceptions.md) to track written permissions separately.
