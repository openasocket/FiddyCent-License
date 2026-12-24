![FiddyCent wordmark on a vintage illustration of a brass coin and paper release packets](assets/fiddycent.png)

# FiddyCent Software License

FiddyCent is a restricted-use source-available software license. The license sets what eligible recipients can do, and its Schedule A names the organizations excluded for that release.

**[Build a license offline](docs/builder.md)** · [License template](templates/LICENSE.md) · [Worked example](examples/rill/1.5/LICENSE) · [Adoption guide](docs/adopt.md) · [Illustrated clause map](docs/guide.md)

## Why FiddyCent?

We named FiddyCent in honor of **50 Cent** and the way he moves when it comes to **Sean Combs**. Plenty of people can be petty. Few are that devastatingly thorough.

Our version of petty fits in one sentence.

> You don’t get to use our code, and nobody else gets to use it for your benefit.

We spent **two years** working out who counts as *you* and what counts as *use*.

## The benchmark PDF

**Can an excluded client get the benchmark PDF without ever downloading the software?**

Juniper Ferry asks an otherwise eligible consultant to run Rill, a fictional benchmark tool, and send a private PDF to help it choose a database.

### Check the release

![Schedule A names Eastmere Works in Rill 1.4 and adds Juniper Ferry in Rill 1.5.](assets/diagrams/releases.svg)

The schedule in §13 controls for each release. Adding Juniper Ferry in 1.5 leaves the 1.4 terms in place. §4 also covers qualifying affiliates and certain successors, assigns, and employees.

[Rill 1.4 license](examples/rill/1.4/LICENSE) · [Rill 1.5 license](examples/rill/1.5/LICENSE)

### Check who gets the results

![An otherwise eligible consultant runs Rill 1.5. Section 7 bars sending the private benchmark PDF to Juniper Ferry under the scenario shown.](assets/diagrams/benchmark.svg)

§7 bars the consultant from sending the private PDF materially derived from Rill 1.5 if they intend or reasonably expect the report to help Juniper Ferry benefit from the benchmark. Contractual obligations beyond copyright depend on agreement to the terms. Before running 1.5 for Juniper Ferry or sending the report, obtain a [written exception](templates/EXCEPTION.md) from the licensor.

## When to choose FiddyCent

Choose FiddyCent when you want to publish your source with release-specific exclusions and require separate permission for uses such as model training. Maintaining Schedule A means tracking the list for every release and checking who will benefit from redistribution, hosting, or services. See the [clause guide](docs/guide.md).

| If you want to… | What the license gives you |
| --- | --- |
| Use or modify it internally | Eligible recipients may do so within the grant. |
| Share a free copy or fork | Share only with eligible recipients. Include the full release license and Schedule A, retain copyright notices, identify it as restricted-use source-available, and preserve the limits on downstream rights. |
| Sell copies or sublicense | Requires separate permission. |
| Train a machine learning model | Requires express written authorization regardless of who is in Schedule A, subject to applicable statutory exceptions. |
| Host it for others | Eligible recipients may host for eligible users, subject to the limits on indirect benefits in §§3 and 7. |
| Keep using a release over time | The licensor can revoke permission prospectively by written notice under §10 to the extent permitted by law. |

Skip it if your project needs an open-source license or depends on broader downstream permissions. See the [comparison with MITNC and MIT](docs/compare.md).

## Adopt it

**In a browser**, download [builder/index.html](builder/index.html) and open the saved file. Choose **Load example** to explore Rill, or enter your own details and download a ZIP. The [builder](docs/builder.md) works offline and starts with an empty Schedule A.

[![The FiddyCent builder previews Rill 1.5 while the maintainer edits its release details and Schedule A.](assets/builder.png)](docs/builder.md)

**In a terminal**, run these commands from the framework checkout. The first asks for five public details. The second previews changes to an existing project without writing to it.

```sh
python3 tools/prepare.py build/first
python3 tools/install.py build/first/release.json ../my-project --badge
```

Replace `../my-project` with your project directory. Review the planned changes, then repeat the second command with `--apply`. The CLI uses Python 3.9 or later. The installer and private register run on macOS and Linux.

**Want to exclude Anthropic, PBC?** Select **Add Anthropic, PBC** in the builder or add `--preset anthropic` to the first command. The [Anthropic README](examples/anthropic/README.md) shows the exact notice and how to add that name to an existing list.

### Keep a release up to date

| Task | Tool |
| --- | --- |
| Reuse a list or see which names were added or removed | [Schedule A presets and history](docs/releases.md) |
| Update the terms and README while preserving surrounding text | [Installer and local badge](docs/install.md) |
| Add license fields to npm, Python or Rust packages | [Manifest updates](docs/metadata.md) |
| Catch a missing license or stale schedule on a pull request | [Local checker and GitHub Action](docs/action.md) |
| Track a written approval, its expiry or a revocation | [Private exception register](docs/exceptions.md) |

### What to ship

1. Review the project details in §1 and names in §13 of the generated `LICENSE`. You can also [fill in the template by hand](docs/adopt.md#by-hand).
2. Ship the complete `LICENSE`, matching `SCHEDULE-A-FORBIDDEN-ENTITIES.md` and `NOTICE.md`. Preserve existing notices. When installing by hand, paste `README-license.md` into your project README and copy the badge asset if selected.
3. Save `release.json` with your release records. Use the [adoption guide](docs/adopt.md) to verify the files and prepare later releases. Use the [written exception template](templates/EXCEPTION.md) for case-specific approvals.

Before uploading, review the hosting agreement for separate permissions around AI training and forking. See [public hosting and agreement](docs/adopt.md#public-hosting-and-agreement).

See the [framework license](LICENSE) for permission to reuse the framework itself. Ask counsel to review the terms for your project before publishing them.
