# Harness check

## Intent

Before a change to the shared agent configuration becomes permanent, the maintainer can see
whether it made a small set of reliably testable behaviors better, worse, or no different.

## Current decisions

- The check compares the configuration before and after a change on a few short cases, about
  twelve runs per comparison, and reports better, worse, same, or unclear per case.
- Each side runs in its own throwaway folder that holds only that version's policy, skills,
  roles, and hooks. The check never installs anything and never writes into a live tool home.
- It covers only what is reliably testable with plain checks: the answer holds the expected
  words, files were really read, a block happened or did not. Most changes are still judged
  by use.
- Assertions read what the run did, never the model's own account of it.
- It runs on Claude first. Other tools get the same cases only after it works there.

## Protected invariants

- A check run leaves the live tool homes and the repository unchanged.
- Mixed results are "unclear", never a pass. Two failing sides are never reported as a plain
  "same".
- The check stays small: it is not a benchmark and gains no case that needs a judge model.

## Rationale and tradeoffs

The user wants to know a change is good before keeping it, and also said to test only what is
reliably testable and not overdo it. `claude plugin eval` was rejected as the runner: it loads
only a plugin, compares with against without instead of before against after, and reports cost
without tokens. A throwaway configuration folder was rejected because it is not signed in.

## Enforcement

- [The check and its cases](../../../tests/harness-check/README.md).
- Review-only: that the check stays small and that cases use plain checks.

## History

- 2026-12-25: Approved a small before/after check after a probe showed one run folder with
  project-only settings loads a candidate configuration and nothing from the live one.
