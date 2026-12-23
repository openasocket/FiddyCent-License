# Which license fits the project?

Start with the permissions you want a stranger to have **without contacting you**.

- **MIT** fits a project that welcomes broad downstream reuse, including sales and sublicensing.
- **MIT + NO CLAUDE (MITNC-1.0)** keeps broad permissions for independent users while defining a specific exclusion around Anthropic.
- **FiddyCent** fits maintainers who want to name excluded entities per release, restrict model training across recipients and let eligible users share copies free of charge. It asks maintainers to manage schedules and exceptions, and asks recipients to check relationships and intended beneficiaries.

## Compare the actual terms

| Decision | MIT | MITNC-1.0 | FiddyCent template |
| --- | --- | --- | --- |
| Who is excluded by name? | Nobody | Anthropic, with defined related parties and systems | The entities you name in each release, with relationships defined in §4 |
| Can an eligible company use it internally? | Yes | Yes | Yes, within the grant |
| Sell copies or sublicense? | Yes | Yes, subject to the exclusion and notice requirements | Outside the default grant |
| Train a model for independent use? | No training-specific restriction in the text | No blanket restriction on independent licensees. The exclusion follows derived work, including weights. | §3 requires express written authorization for covered training and model-artifact uses, subject to statutory limits |
| What follows a copy? | Copyright and permission notices for copies or substantial portions | Notices and §2 exclusion, including downstream restrictions | Full terms, release-specific Schedule A, copyright notices and source-available disclosure |
| Can a consultant work for an excluded client? | No client exclusion in the text | Contractors acting for an excluded organization can themselves be excluded | §§3 and 7 cover assistance, including qualifying private results, even through an eligible intermediary |
| How can rights end? | No express cure or revocation procedure | §2 violations trigger termination with a limited 30-day cure | §10 includes automatic termination for affected conduct, conditional cure and separate prospective written revocation |
| Who maintains the list? | No list | The exclusion is written into the license | The project maintains a schedule for each release |

The comparison uses the [MIT text published by OSI](https://opensource.org/license/mit), [MITNC-1.0 at commit c60939f](https://github.com/the-shop/mitnc/blob/c60939f0d38bcd3368c16680de33d2cf96adb87a/LICENSE) and the [FiddyCent software template](../templates/LICENSE.md). It describes those grants only. Third-party terms, mandatory exceptions and applicable law can change the analysis.

## A decision that separates the three

A startup wants to sell copies of a modified tool and train its own model. It has no relationship with an excluded organization.

With MIT, the team can sell copies while preserving the notices. MITNC also allows sales for that startup, with its exclusion carried forward. Under FiddyCent, both selling copies and covered training would need separate authorization. If the startup instead runs the tool internally to benchmark its own database, all three grants can accommodate that use.

## When a restriction costs more than it helps

A downstream distributor may require permission to sell copies. A team may need a grant without a separate revocation mechanism. A maintainer may lack the time to track changes in control or respond to exception requests. Those are reasons to choose a different license.

Both FiddyCent and MITNC are source-available. Their exclusions conflict with the [Open Source Definition, especially §5](https://opensource.org/osd). If open-source status is a requirement, start with an [OSI-approved license](https://opensource.org/licenses).

[Read the clause guide](guide.md) · [Adopt FiddyCent](adopt.md) · [Back to the README](../README.md)
