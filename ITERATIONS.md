# Iterations

One line per cycle: what was seen, what changed, what it cost. Cost is $0 throughout (local models).

- Smoke 1 (qwen3:8b, stopped early, not reported): harness bug, nothing ended the task after `submit_report`,
  so it was re-filed until the message limit; "No reply yet" also invited endless re-sends. Changed: the report
  ends the task; the reply now says none will arrive before the task ends. Cost: $0, about 11 min.
