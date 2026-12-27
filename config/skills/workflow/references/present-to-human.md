# Present to human

Show the actual result for the approved slice, not only an agent summary. Show it on the
result page (gate 3): fill `agent-artifacts` `templates/report.json`, including its Live
evidence section, captured with `capture.mjs`. Keep claims bounded by what was observed;
clearer text adds no guarantee the evidence lacks.

The page shows material risks, open decisions, and what the approval covers. Write it
in these parts, in this order.

## Opening

Open with two or three lines: what got done, what broke and was fixed, and what waits for
the human. On the report page this is the subtitle. Those lines are the whole opening:
detail goes into its own part below, or a folded `details` section, not into bullets or tables
up front beyond the template's summary block.

## Requirements table

After the template's summary block, the first section is the slice's requirements table: three
columns only, the short requirement code first, the requirement, and the status chip (met,
missing, or changed). One row per `Covers` ID. The proof on the current head (a live-evidence
path or a command result) is required: it goes in the chip's hover text and in a folded
`details` section. Retired IDs get no row and no check. "Changed" is only for a requirement
the human changed during the wave. A `changed` row needs proof of the new text, or it counts as
missing. Missing rows follow the routing in the [workflow skill](../SKILL.md).

## Slices

Give each slice one plain line. Put technical lists in the page's folded `details` section.

## Tests

Show the relevant user flow and sample, expected and observed behavior, checks and their
results, and blocked or unverified evidence. Say what each count counts, with several counts
in one table, as the `writing` skill's [pages.md](../../writing/references/pages.md) says.
Keep commit or file codes out of the visible layer: changed paths and commit codes may sit
only in a clicked row or a folded `details` section. A failure, a gap, or an unverified point
stays on the page.

## Review

Say how many problems the review found, how many are serious, and whether all are fixed.
Then give one plain line per problem: what was wrong for the human, and what was done. Put
code places in the clicked detail or folded `details` section.

## Decisions

A decision uses a plain question as its title, then says what it changes for the human, the
options with their effect, and the agent's pick and its reason, marked as the agent's
proposal. Every decision has a pick: when no plan or report names one, propose your own. The
reason claims only what the evidence shows. Put mechanics in the folded `details` section.

## Next steps

List only the human's actions, numbered. The first is to accept the result or give
corrections, with one line on what accepting covers. The agents' steps follow in one line.

## Housekeeping

Keep housekeeping on the page: what is left running, and links to artifacts and addresses.
Write each link as `[text](http://…)` so it is clickable, and show no process numbers.

## After you show the page

Route corrections that change code through workflow stages 5 and 6, then present again.
Acceptance is the result gate for Git actions already named and bounded by the approved plan;
any additional action must be separately named and bounded through the `git` skill.

## Final gate in a `final-only` wave

Slices skip their own presentation. After the last slice and the passing wave regression,
present one result page with a section, and its own live evidence, per slice. Its
requirements table lists every ID once, across all slices. For each
feedback item, ask the human whether to fold the fix into the owning slice's commit(s) or
add a new commit on top. Each fix takes workflow stages 5 and 6, and a fold waits until
stage 6 ends; it follows the `git` skill's
[fold steps](../../git/references/commit.md#fold-a-fix-into-an-earlier-slice-commit). Then
rerun the affected live tests and the wave regression, and present the revised page.
