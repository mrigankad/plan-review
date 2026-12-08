<p align="center"><img src="assets/logo.png" width="88" alt="plan-review logo"></p>
<h1 align="center">plan-review</h1>
<p align="center">Reviews an implementation plan like a senior engineer: data flow, failure modes, tests, rollback, numbered decisions, a verdict.</p>
<p align="center"><a href="https://github.com/mrigankad/plan-review/releases"><img src="https://img.shields.io/github/v/release/mrigankad/plan-review?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="plan-review"></p>
## What it does
Reviews an implementation plan before any code is written, the way a senior engineer would: scope gate, goal restatement, architecture and data flow, edge cases, failure modes, test plan, migration and rollback, numbered decisions, and a verdict. Use it when a design doc, spec, build plan or task plan is ready for review and coding has not started, or when someone asks whether a plan is ready to build. Trigger phrases: "review this plan", "plan review", "is this design ready to build", "eng review", "review the approach before we code", "poke holes in this plan". Ships scripts/lint_plan_review.py, which lints the review report for required sections, numbered decisions with recommendations, test plan and a valid verdict.

## How it works
1. **Scope gate.** Confirm the input is a plan and not code. Record the plan's name, date or version, and the author's stated goal. If the input is a code diff, stop and use the change-review skill. If there is no goal at all, the verdict will be rework; still finish the review so the author gets the full list.
2. **Restate the goal.** Write two or three sentences in your own words: what will exist after the work, who uses it, and what it replaces. Compare with the author's goal and record any gap as a decision.
3. **Draw the data flow.** Write it as text: source, then each step, then store, then consumer. Label every boundary between services, processes or teams, and the contract at each boundary.
4. **Walk the edge cases.** Use the real inputs: empty, one item, the largest expected size, duplicates, unicode, time zones, concurrent edits, retries, and the first run on existing data.
5. **Walk the failure modes.** For each component and each boundary: what fails, how it is detected, what the user or operator sees, and what state is left behind.
6. **Check the test plan against 4 and 5.** Each failure mode and edge case that matters maps to a named test, a named path and an expected result.
7. **Check migration and rollback.** Is there a way back for data, config and code? Who runs it, and how long does it take?
8. **Write the decisions.** Number them. Each has the options, a recommendation, the reason, and a Blocking flag.
9. **Write the verdict** using the allowed values only.
10. **Check and fix.** Save the review as `review.md` and run `python -I scripts/lint_plan_review.py review.md`. Fix every FAIL. Decide each WARN and say why it stays. Run again until there are no FAILs and the score is at least 90.

## Install
```sh
git clone https://github.com/mrigankad/plan-review ~/.claude/skills/plan-review
```
Restart Claude Code, then ask for it by name or run `/plan-review`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/lint_plan_review.py scripts/examples/review.bad.md
```

## The rules (16)
| # | Rule |
|---|---|
| 1 | Gate the scope before reviewing |
| 2 | Restate the goal in your own words |
| 3 | Draw the data flow as text |
| 4 | Name every boundary and its contract |
| 5 | List edge cases from the inputs, not the happy path |
| 6 | Write failure modes with detection and leftover state |
| 7 | Map each failure mode to a named test |
| 8 | Check the way back before the way forward |
| 9 | Number every decision and give a recommendation |
| 10 | Mark whether each decision blocks the build |
| 11 | Trace every in-scope item to the goal |
| 12 | Reject non-functional targets with no numbers |
| 13 | Confirm an owner for every component and every alert |
| 14 | Count the cost of the second system |
| 15 | Challenge the simplest option before accepting the design |
| 16 | Give the verdict from the decisions, not the mood |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/failure-mode-checklist.md` | failure mode checklist |
| `references/review-template.md` | review template |
| `references/worked-example.md` | worked example |
| `scripts/lint_plan_review.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
