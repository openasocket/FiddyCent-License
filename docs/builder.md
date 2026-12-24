# Build a release in your browser

Download [builder/index.html](../builder/index.html) and open the saved file in a modern browser with JavaScript enabled. On GitHub, use the download button on the file page. The HTML contains the templates, code, font and badge. You can disconnect before entering any details.

![The Rill sample fills five fields and lists two organizations beside the live license preview.](../assets/builder.png)

## Try it with Rill

1. Choose **Load example**. The form fills in Rill 1.5 and two fictional organizations.
2. Change the document selector from **License** to **Schedule A**. Remove Juniper Ferry and watch the schedule update. Switch to **README section** to check what readers will see.
3. Select **Include README badge**. Use **Raw text** to see the actual Markdown, including the relative path to the SVG.
4. Choose **Reset** to discard the example. Enter [your public release details](adopt.md#1-decide-what-will-be-public). Add each approved legal name with **Add** or Enter. Leave Schedule A empty if you have no exclusions. **Add Anthropic, PBC** is optional.
5. Read the complete terms and verify the names in §13. Choose **Download ZIP**. Your draft lives in this tab until you export it, reset it or close the page.

## Use the ZIP

Extract the ZIP into an empty directory for review. Keep the files from one release together.

| File | What to do with it |
| --- | --- |
| `LICENSE` | Ship the full license with its controlling Schedule A. |
| `SCHEDULE-A-FORBIDDEN-ENTITIES.md` | Ship this matching standalone copy alongside the license. |
| `NOTICE.md` | Include the release notice and preserve earlier notices. |
| `README-license.md` | Paste the section into the project README if installing by hand. |
| `assets/fiddycent-badge.svg` | Copy this optional asset with its directory so the README link works. |
| `release.json` | Keep the public values for verification and later releases. |

For an existing repository, the [installer](install.md) can preview all changes from the extracted `release.json`. Use `--badge` with the installer if you want the badge. Keep private reasons and [exception records](exceptions.md) out of these public files.

## Start the next release

Choose **Import release** and select the previous `release.json`. Update the version, then edit the names. The builder shows added and removed names against the imported list. A changed list requires a different version before export. Review all six fields and save the next ZIP separately.

To use only the names in another project, choose **Manage presets** and **Save current list**. Import that preset in the other project. [Compare releases and use presets from the CLI](releases.md).

## Check the builder itself

From the framework checkout, run `python3 tools/build_browser.py --check` to compare the portable file with the sources in [builder/src](../builder/src) and the release templates. Run the same command without `--check` to rebuild after editing. The bundled [Host Grotesk font](../builder/fonts/OFL.txt) uses the SIL Open Font License 1.1.

[Adoption checklist](adopt.md#4-review-the-release-and-keep-its-history) · [Framework overview](../README.md)
