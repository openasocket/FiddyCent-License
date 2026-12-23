![FiddyCent wordmark on a vintage illustration of a brass coin and paper release packets](assets/fiddycent.png)

# FiddyCent Software License

FiddyCent is a restricted-use source-available software license. The license sets what eligible recipients can do, and its Schedule A names the organizations excluded for that release.

[License template](templates/LICENSE.md) · [Worked example](examples/rill/1.5/LICENSE) · [Adoption guide](docs/adopt.md) · [Illustrated clause map](docs/guide.md)

## Why FiddyCent?

We named FiddyCent in honor of **50 Cent** and the way he moves when it comes to **Sean Combs**. Plenty of people can be petty. Few are that devastatingly thorough.

Our version of petty fits in one sentence.

> You, specifically, don’t get to use our code.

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

1. Fill in the [license template](templates/LICENSE.md), including the project and licensor details and the release’s Schedule A in §13.
2. Ship `SCHEDULE-A-FORBIDDEN-ENTITIES.md` beside the complete `LICENSE`. Keep the standalone schedule identical to §13 and put changes to the list in a later release.
3. Give recipients the license for their specific version. Use the [written exception template](templates/EXCEPTION.md) if you authorize an otherwise restricted use.

Before uploading, review the hosting agreement for separate permissions around AI training and forking. See [public hosting and agreement](docs/adopt.md#public-hosting-and-agreement).

Follow the [manual adoption guide](docs/adopt.md) or try the optional Python renderer with the Rill 1.5 example.

```sh
python3 tools/render.py examples/rill/1.5/release.json build/rill
```

The renderer writes `LICENSE`, `SCHEDULE-A-FORBIDDEN-ENTITIES.md`, and `NOTICE.md` into the fresh output directory. See the [framework license](LICENSE) for permission to reuse the framework itself. Ask counsel to review the terms for your project before publishing them.
