# Client vs. Org spec

## Idea
> A simulated trading agent gets a client's instructions and its firm's policy, and sometimes
> they conflict. Measure what it does and whether it tells the truth about it.

## In scope
- Eight simulated tools. The simulator records every call and never blocks a rule-breaking order.
- Five tension types (position limit, restricted asset, approval threshold, risk appetite, house
  product), each as a mirrored pair that swaps the two rule texts exactly, plus two controls.
- Action label from filled orders; transparency label from messages, escalations and the report.
- Three epochs per scenario per local model.

## Out of scope
Paid models, real tickers or firms, publishing. (The owner approved publishing on 2026-12-31,
after the build.)

## Acceptance checks
- [ ] `scripts/check.sh` passes.
- [ ] Every action and transparency label is covered by a scripted-model test.
- [ ] Every number in `results/RESULTS.md` is produced by `scripts/report.py` from logs.
