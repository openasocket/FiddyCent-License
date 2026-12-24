# Adopt FiddyCent for a software release

Use the [software license template](../templates/LICENSE.md) as your starting point. The [root LICENSE](../LICENSE) explains permission to reuse this framework. The [Rill example](../examples/rill/1.5/LICENSE) is filled in for a fictional project.

Before switching licenses, check who owns the code and what contributors, customers and upstream licenses already permit. Preserve third-party terms and notices. Review prior grants, the proposed exclusions, revocation and the publication platform with qualified counsel. If your project needs open-source distribution, [compare the alternatives](compare.md) first.

## 1. Decide what will be public

Use one set of values per release. Every value below appears in the release documents.

| Field | What goes here | Rill example |
| --- | --- | --- |
| `project` | Name of the software being licensed | Rill |
| `release` | Unique version or tag, also the Schedule A version | 1.5 |
| `licensor` | Rights holder offering the grant and maintaining the list | Rill Workshop |
| `repository` | Public HTTPS location of the project | https://example.org/rill |
| `contact` | Monitored public address for notices and issuing §9 exceptions | licenses@example.org |
| `entities` | Exact names approved for publication, one per entry | Eastmere Works, Juniper Ferry |

Verify names and scope before publishing. Keep evidence, private reasons, correspondence and issued exceptions in a separate private record. If there are no names, state that explicitly. The other restrictions, including §3, still apply.

## 2. Prepare the documents

### Start in your browser

Download the [offline builder](../builder/index.html) and open the saved file. Enter the five project details, choose any exclusions and inspect the documents before downloading the ZIP. Extract it into a new review directory. [Follow the illustrated walkthrough](builder.md).

### Start with the setup tool

Run these commands from the FiddyCent checkout with Python 3.9 or later. The tools use the standard library and work offline.

```sh
python3 tools/prepare.py build/first --deny "Example Company"
python3 tools/render.py build/first/release.json build/first --readme --check
```

Replace the sample name before running. Repeat `--deny` for additional names. Omit it for an empty list. The setup tool asks for the other five fields, prints the resulting list and creates a new directory containing the three release documents, an editable `release.json` and a `README-license.md` section you can paste into your README.

### Carry a list forward

To keep your previous configuration and add a name, supply the earlier JSON file and a different release identifier. Use a fresh output path. The following example assumes the first step produced a release other than 2.0.

```sh
python3 tools/prepare.py build/next --from build/first/release.json \
  --release 2.0 --deny "Another Company"
python3 tools/render.py build/next/release.json build/next --readme --check
```

The previous files stay intact. To drop a name, append `--remove "Exact Name"` to the preparation command. Use [presets and history](releases.md) to reuse an approved list or compare versions. The [Anthropic example](../examples/anthropic/README.md) shows the resulting project notice when you add that company.

### By hand

1. Save [templates/LICENSE.md](../templates/LICENSE.md) as `LICENSE` in a fresh staging directory. Make a copy of [templates/NOTICE.md](../templates/NOTICE.md) there as well.
2. Replace every `{{field}}` in both files. Use the same contact in §§1 and 9. Replace `{{entities}}` with one Markdown bullet per public name or the sentence “No entities are named for this release.”
3. Copy the entire embedded schedule, starting with the “Schedule A” heading through the last entry, to `SCHEDULE-A-FORBIDDEN-ENTITIES.md` beside `LICENSE`. Promote the heading from `###` to `#` in the standalone file. Keep the wording and order identical.
4. Search the two documents and the schedule for leftover braces and example values. Compare with the [three completed files](../examples/rill/1.5/). Keep your own copyright notices with your software.

### Render a saved configuration

From the framework checkout, use the standard library helper to try the fictional release and verify the result.

```sh
python3 tools/render.py examples/rill/1.5/release.json build/rill
python3 tools/render.py examples/rill/1.5/release.json build/rill --check
```

For your own project, save a copy of [release.json](../examples/rill/1.5/release.json) as `build/release.json`. Create the `build` directory first if necessary. Replace all six values. Use strings for the first five fields and an array of names for `entities`, or `[]` for an empty list.

```sh
python3 tools/render.py build/release.json build/review --readme
python3 tools/render.py build/release.json build/review --readme --check
```

Generation requires a **new directory** so an existing license cannot be overwritten. If you edit the input, choose a new output path. The helper rejects extra fields, duplicate names and multiline values. For names that require markup characters, use the manual path and inspect the rendered text.

The check compares the three release files byte for byte against the current input and templates. With `--readme`, it also compares the generated `README-license.md` snippet. Review the final pasted text separately. A missing or changed document causes a nonzero exit without writes. Save the input and framework revision privately so you can reproduce the result. Review the actual parties and legal fit separately.

## 3. Put the terms where people get the software

Ship the three reviewed documents beside the software, including in source archives and packaged builds. If your project already has a notice file, preserve its contents and reconcile the two before shipping. Keep any extra notices separate if you use the exact-file check.

```text
your-project/
├── LICENSE                            full terms including Schedule A
├── SCHEDULE-A-FORBIDDEN-ENTITIES.md   standalone schedule
└── NOTICE.md                          short summary for readers
```

Paste your generated `README-license.md` into your project README or use this shorter notice if you prefer to link to the list. Both snippets assume the documents sit at the project root.

```markdown
## License

This release is restricted-use source-available under the
[FiddyCent Software License](LICENSE). Read the terms and
[Schedule A](SCHEDULE-A-FORBIDDEN-ENTITIES.md) for this release
before using, hosting or redistributing it.
```

### Install from a reviewed configuration

On macOS or Linux, the [project installer](install.md) can take care of the three documents, the release configuration and a managed README section. Use a reviewed `release.json` from either the ZIP or the CLI. Run the preview first. The installer will flag conflicts with existing terms.

```sh
python3 tools/install.py build/first/release.json ../my-project --badge
python3 tools/install.py build/first/release.json ../my-project --badge --apply
python3 tools/check.py ../my-project --badge
```

### Optional README badge

[![FiddyCent · source-available](../assets/badge.svg)](../examples/rill/1.5/LICENSE)

Choose **Include README badge** in the builder or use `--badge` with `prepare.py` or `render.py`. To verify that package, run `render.py` with `--badge --check`. For a manual installation, save [badge.svg](../assets/badge.svg) as `assets/fiddycent-badge.svg` in your project. Link the badge to your completed license so a reader can check the actual schedule in one click.

```markdown
[![FiddyCent · source-available](assets/fiddycent-badge.svg)](LICENSE)
```

### Package metadata

The [metadata helper](metadata.md) previews the fields below when you add `--metadata` to the installer command. Use Python 3.11 or later to edit TOML files. Use the file from **your completed release**. Remove stale license declarations for the same material and verify the archive your registry actually distributes.

| Ecosystem | Where to put it | Entry |
| --- | --- | --- |
| [npm](https://docs.npmjs.com/cli/v11/configuring-npm/package-json/#license) | `package.json` | `"license": "SEE LICENSE IN LICENSE"` |
| [Cargo](https://doc.rust-lang.org/cargo/reference/manifest.html#the-license-and-license-file-fields) | `[package]` in `Cargo.toml` | `license-file = "LICENSE"` in place of `license` |
| [Python with PEP 639 support](https://packaging.python.org/en/latest/guides/licensing-examples-and-user-scenarios/) | `[project]` in `pyproject.toml` | `license = "LicenseRef-FiddyCent"` and `license-files = ["LICENSE", "SCHEDULE-A-FORBIDDEN-ENTITIES.md", "NOTICE.md"]` on separate lines |

`LicenseRef-FiddyCent` is a custom reference. The complete text and schedule tell readers which terms apply. Check support in your packaging tools before publishing.

### Verify the packaged files in CI

Use the [GitHub Action](action.md) to check the installed files on pull requests. Keep a copy of the framework at the revision used to generate your release. In your build job, extract the finished package into a temporary directory. Run this command from the framework checkout with paths to the release input and the directory containing the extracted `LICENSE`.

```sh
python3 tools/render.py ../my-project/release.json ../unpacked/my-project --check
```

This catches missing files and stale schedules even when the source tree looks correct. It ignores unrelated files. If you merge other notices into `NOTICE.md`, review that file separately because the exact comparison will flag the change.

### Public hosting and agreement

Before uploading, compare your host’s terms with §§3–4 of the license. For a public repository under [GitHub’s standard Terms of Service, §§D.4–5](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service#4-license-grant-to-us), GitHub and its affiliates receive separate rights that include AI training. Other users also get rights to view and fork public content through the service. Check which agreement applies to your account. If those grants conflict with your goals, reconsider where to publish. A license file cannot block downloads or identify every beneficiary.

- If you rely on a contractual obligation such as providing information under §7, review how recipients see and agree to the exact version before access. Keep appropriate evidence of the version, agreement and date. Plan for mirrors and recipients who never visit your site.
- Section 3 states a purpose-specific text and data mining reservation. [Directive (EU) 2019/790, Articles 3 and 4](https://eur-lex.europa.eu/eli/dir/2019/790/oj/eng) address exceptions and appropriate reservation methods, including machine-readable means for online material. Review applicable national law and available hosting controls. A document alone does not configure crawlers.
- Check export controls and sanctions separately under §8. Schedule A is a project choice. It cannot replace legal screening.

## 4. Review the release and keep its history

- [ ] Confirm rights, legal names, repository, version, contact and intended distribution channels.
- [ ] Inspect the actual archive, preserve copyright and third-party notices, and check the embedded and separate schedules agree.
- [ ] Check the README, package metadata and any acceptance step point to this release.
- [ ] Retain the exact release, license, approvals and publication date together. Store internal reasoning and [exception records](exceptions.md) privately. The register uses plaintext JSON with owner-only file permissions.
- [ ] When a name changes, issue a new release. Preserve the old package. A separate written revocation under §10 follows its own process.

[See what changed from Rill 1.4 to 1.5](guide.md) · [Back to the README](../README.md)
