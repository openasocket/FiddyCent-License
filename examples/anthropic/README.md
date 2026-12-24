# Exclude Anthropic from a FiddyCent release

This example names **Anthropic, PBC** in [Schedule A](SCHEDULE-A-FORBIDDEN-ENTITIES.md). The project and licensor are fictional. The company name comes from [Anthropic’s own terms](https://www.anthropic.com/legal/consumer-terms).

The exclusion comes from §§2, 4 and 13 of the [completed license](LICENSE). The README tells readers where to find it. The choice applies to the release you prepare. Earlier releases keep their own schedules.

## Start a project

In the [offline builder](../../docs/builder.md), enter your project details and choose **Add Anthropic, PBC**. Review Schedule A and the README section, then download your ZIP.

From the FiddyCent checkout, the equivalent command uses the [Anthropic preset](../../presets/anthropic.json) with Python 3.9 or later.

```sh
python3 tools/prepare.py build/first --preset anthropic
python3 tools/render.py build/first/release.json build/first --readme --check
```

Enter your project name, release identifier, licensor, public repository URL and contact email. The tool stages the files in a new folder. Append `--deny "Legal Name"` for each additional name. You can also edit a copy of [release.json](release.json) and [render it directly](../../docs/adopt.md#render-a-saved-configuration).

## Add Anthropic to an existing list

Use the previous release’s configuration and a new release identifier. This runnable example carries both entries from [Rill 1.5](../rill/1.5/release.json) forward and adds Anthropic, PBC for 1.6.

```sh
python3 tools/prepare.py build/rill-1.6 --from examples/rill/1.5/release.json \
  --release 1.6 --preset anthropic
python3 tools/render.py build/rill-1.6/release.json build/rill-1.6 --readme --check
```

The preset keeps any existing entry with the same name, ignoring case. For your project, substitute your saved configuration, new release identifier and a fresh output directory. Review the complete list in §13 before publishing. Keep private reasons and correspondence out of the configuration.

## Copy the notice

Ship your reviewed `LICENSE`, `SCHEDULE-A-FORBIDDEN-ENTITIES.md` and `NOTICE.md` together. Preserve existing rights and notices. Paste the contents of **your generated** `README-license.md` into your project README. Here is the [single-name version](README-license.md) for a README at the project root.

```markdown
## License

This release is **restricted-use source-available** under the
[FiddyCent Software License](LICENSE). Section 13 contains the controlling
list of excluded entities. A [standalone Schedule A](SCHEDULE-A-FORBIDDEN-ENTITIES.md)
accompanies the release.

**Excluded by name**

- Anthropic, PBC

See §4 for covered relationships, §§3 and 7 for restrictions on use and
assistance, and §9 for written exceptions.
```

## What about developers who use Claude?

Choosing a development tool alone does not violate §3. Check what material goes to the provider, what the provider can do with it and who benefits. The training and model-related restrictions in §3 apply to all recipients, even with an empty Schedule A. Sections 3 and 7 also address work for a forbidden party through an intermediary.

Publishing a list cannot block downloads or crawlers. Review [hosting agreements and access controls](../../docs/adopt.md#public-hosting-and-agreement) separately. Verify the legal entities you intend to cover and seek qualified advice before adopting the terms.

[Framework overview](../../README.md) · [Clause guide](../../docs/guide.md) · [Example release notice](NOTICE.md)
