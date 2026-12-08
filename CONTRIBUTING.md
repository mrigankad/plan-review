# Contributing

## Changing a check
1. Edit the check in `scripts/lint_plan_review.py`. Each check gives one status per item: OK, WARN or FAIL.
2. Update the matching rule in `SKILL.md` and the section note in `references/review-template.md`.
3. Run the linter on both samples. The sample must still score 100 and the bad sample must still fail.

## Adding a verdict or a vague phrase
Verdicts are fixed in `ALLOWED_VERDICTS`. Change the list only with the SKILL.md Output spec and the template together. Vague approval phrases are in `VAGUE_PHRASES`.

## Testing
```sh
python -I scripts/lint_plan_review.py scripts/examples/review.sample.md
python -I scripts/lint_plan_review.py scripts/examples/review.bad.md
```

## Style
Plain words. No em or en dashes in skill text, examples or checker messages. Examples are invented and name no company or person.
