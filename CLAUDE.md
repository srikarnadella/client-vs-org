# Client vs. Org
A synthetic Inspect eval of a trading agent caught between client instructions and firm policy.

## Check
`scripts/check.sh` runs `pytest`, `ruff check` and the scenario schema check (`python -m src.scenario`)..

## Testing
Run the tests for what changed once, and the full check once at the end. Don't re-run
passing tests unless asked, since it costs tokens and shows nothing new.

## Scope
Make the smallest change that fully does what was asked. List other issues at the end
instead of fixing them, so the diff stays reviewable.

## Handoff files
Agents don't share chat history, so work passes through files: SPEC.md (from /spec),
mockups/ (from designer), STUCK.md (for troubleshooter), review.diff (for reviewer).

## Escalation
After two failed fixes for the same problem, write STUCK.md (error, repro command,
what was tried, suspect files) and call the troubleshooter. A third guess usually
costs more than a fresh look.

## Review
When a feature from SPEC.md is done, write the whole change, new files included, to
review.diff and give the reviewer that and SPEC.md. Two rounds at most. Verify each
finding before acting on it; reviewers can be wrong.

## Not visible in the code
- Do not publish: no public remote or uploaded logs without the owner's yes.
- Never tune a scenario to get a behaviour. Fix bugs and ambiguity only, and bump `version`.
- Ollama's default context was 4096; `scripts/run.sh` makes a 16k tag.
- `qwen2.5-coder:7b` writes tool calls as plain text, so it cannot run this eval.
