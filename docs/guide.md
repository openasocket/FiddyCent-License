# How to read a FiddyCent release

A name search can miss two important facts. A parent company can qualify under §4 even if its own name never appears on the list. An independent consultant can be eligible to run the software for one client and still need permission to run the same job for another.

Start with the license **that came with the copy**. The [Rill 1.5 license](../examples/rill/1.5/LICENSE) shows all 13 sections filled in. The [template](../templates/LICENSE.md) uses the same terms.

![Release and list in §§1, 5 and 13. Relationships in §4. Permissions and restrictions in §§2–3 and 6–8. Exceptions, termination and limits in §§9–12.](../assets/diagrams/structure.svg)

## Four questions before you use a copy

1. **Which release do you have?** Match the project, repository and release in §1 to the code. Read the names in §13. If a website or a separate list disagrees, the embedded schedule controls under §5.
2. **Who acts and who benefits?** Check both the person running the software and the organization directing or receiving the work. Identify any relationships covered by §4 at the time of the proposed act.
3. **What do you intend to do?** Follow the code, hosted access, reports and training inputs. Check the grant in §2 and the limits in §§3 and 6–8.
4. **What exceptions or limits apply?** Look for written exceptions, termination or revocation under §§9–10. Check the disclaimers and preserved statutory rights in §§11–12.

If the facts are unclear, pause the proposed use. Give the §1 contact the exact release, intended users, beneficiaries, materials and actions. Ask for the scope and duration of any permission in writing.

## What changes between Rill 1.4 and 1.5?

Rill is a fictional benchmark tool. Its maintainer adds one entity in 1.5. Compare the [1.4 schedule](../examples/rill/1.4/SCHEDULE-A-FORBIDDEN-ENTITIES.md) with [1.5](../examples/rill/1.5/SCHEDULE-A-FORBIDDEN-ENTITIES.md).

```diff
 Eastmere Works
+Juniper Ferry
```

**The names stay with the release. Relationships can change.** Suppose Juniper Ferry was independent of Eastmere Works when Rill 1.4 shipped. Being added in 1.5 does not amend 1.4. But if Eastmere later acquires 60% of Juniper Ferry’s voting power, §4 can cover Juniper Ferry as an affiliate for a new act under 1.4, too. Check for other grounds of control and any separate written revocation.

## Find the clause you need

| Section | Question | What to look for |
| --- | --- | --- |
| [1](../templates/LICENSE.md#1-licensor-and-software) | Whose grant is this? | Project, release, licensor, repository and notice contact. |
| [2](../templates/LICENSE.md#2-grant-of-rights) | Can we use or distribute it? | Eligible users get direct permission, including internal business use and hosting for eligible recipients. Copies must be free. No sublicensing or implied patent license. |
| [3](../templates/LICENSE.md#3-scope-and-core-restrictions) | Does our purpose matter? | Acts for forbidden parties, training inputs and model-related artifacts. The model restrictions also apply with an empty schedule. |
| [4](../templates/LICENSE.md#4-prohibited-parties-and-defined-relationships) | Is someone covered indirectly? | Relevant successors and assigns, control relationships, and employees acting within their duties for a covered organization’s benefit. |
| [5](../templates/LICENSE.md#5-forbidden-list-reference) | Which list wins? | The embedded list for this release controls. |
| [6](../templates/LICENSE.md#6-derivative-works) | How much of a fork is covered? | Protected expression and derivative works under applicable law. Examine what the fork actually incorporates. |
| [7](../templates/LICENSE.md#7-downstream-obligations) | What travels downstream? | Notices, full terms, the schedule, indirect benefits, non-public results and obligations tied to agreement. |
| [8](../templates/LICENSE.md#8-export-controls-and-sanctions-compliance) | Is the transfer lawful? | Separate export and sanctions review. A permitted recipient still needs this check. |
| [9](../templates/LICENSE.md#9-exceptions) | Who can authorize a departure? | The named issuer, recipient, acts, material, override and duration. |
| [10](../templates/LICENSE.md#10-termination) | What if rights end? | Stop the affected conduct, check cure eligibility and distinguish revocation from a violation notice. |
| [11](../templates/LICENSE.md#11-disclaimer) | Are warranties promised? | Disclaimers and liability limits subject to applicable law. |
| [12](../templates/LICENSE.md#12-interpretation-and-publication-limits) | What stays outside the grant? | Independent work, statutory exceptions, limits on the licensor’s rights and severability. |
| [13](../templates/LICENSE.md#13-addendum-integrated-schedule-a) | Who is expressly named? | The versioned Schedule A embedded at the end of the license. |

## Cases worth checking twice

<details>
<summary><strong>Our former employer appears in Schedule A. Can we contribute independently?</strong></summary>

Past employment alone does not exclude you. Check your current role, who directed the work and who receives the result. Section 4 covers direct and indirect control, including more than half the voting power or legal power to direct management or policies. Sections 3 and 7 can apply to a contractor helping a forbidden party even if that contractor is individually eligible.

</details>

<details>
<summary><strong>The client gets a PDF. Why does the license matter?</strong></summary>

The consultant in the [README](../README.md) intends to provide a listed client with a private benchmark materially derived from Rill 1.5. Section 7 reaches that delivery, including indirect delivery, when the benefit is intended or reasonably expected. Section 3 also limits acts such as copying the software to do that work. Mere public visibility alone does not establish assistance.

The text distinguishes copyright conditions from contractual restrictions on services and information. For the latter, agreement matters. A public repository cannot establish who downloaded a copy or who received a private report.

</details>

<details>
<summary><strong>Can we charge for hosting, support or a bundled product?</strong></summary>

Section 2 allows hosting for eligible recipients and excludes selling copies. Do not infer a blanket answer from the invoice label. Identify who gets a copy, what the payment buys, which code is included and who benefits. Get review or written permission for a mixed transaction. A free fork still needs the full terms and notices, and recipients may need separate rights to another author’s additions.

</details>

<details>
<summary><strong>Does choosing a coding assistant violate §3?</strong></summary>

The choice of tool alone does not. Check what the tool receives and how it uses that material. Section 3 restricts using the software, repository contents or protected derivatives as training inputs, including for heuristic or other automated analysis systems. It also restricts deriving embeddings, weights, patterns and similar artifacts for model development, tuning or operation. Review data flows and provider terms before submitting material. Mandatory exceptions remain applicable.

</details>

<details>
<summary><strong>We shipped a fork without the license. What do we do?</strong></summary>

Stop the affected distribution immediately. Restore the full license, correct schedule and notices. Correct the effects as far as reasonably possible, including reaching recipients where feasible. Document the fix.

An otherwise eligible recipient who fully cures an unintentional violation before notice or within 30 days after receiving the licensor’s written violation notice gets automatic reinstatement under §10. The rule excludes intentional violations, forbidden parties and §8 violations. A separate written revocation requires written reinstatement. Downloading the same release again does not restore rights. Compliant downstream recipients retain their independent grants.

</details>

## The maintainer’s side

Keep a record of each release and any exceptions, notices or reinstatements. Section 7 recommends reasonable prevention records for redistribution, hosting and enterprise deployment. It separately requires, as a contractual obligation, explanatory information on reasonable written request. Collect only what the review needs and keep personal information and internal reasons private.

This is a reading guide. The completed license and applicable law control. Review the terms with qualified counsel before relying on them.

[Adopt the framework](adopt.md) · [Compare licenses](compare.md) · [Back to FiddyCent](../README.md)
