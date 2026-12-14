# Operating the Koala Ops Copilot (Chapter 21)

## Dashboard signals

| Signal | Source | Alert when |
|---|---|---|
| Requests, error rate | Agent Runtime metrics | error rate > 2% for 10 min |
| p95 latency | Cloud Trace | > 8 s for 15 min |
| Tokens and cost per conversation | usage metadata in traces, billing export | cost/day > budget |
| Tool error rate per tool | `after_tool_callback` logs | > 5% for any tool |
| Transfers per conversation | trace spans | median > 3 |
| Guardrail blocks (`guardrail_blocks` in state) | logs | sudden spike |
| Escalations to humans (tickets) | ticketing server | trend up week on week |
| Online evaluation scores | Agent Platform evaluation monitor | drop > 5 points |

## Weekly improvement loop

1. Detect: alerts, lowest-scoring conversations, user feedback.
2. Diagnose: open the trace, find the step that went wrong.
3. Capture: add the conversation to `eval/` with the expected behaviour.
4. Fix: instruction, tool, data or guardrail.
5. Verify: `python -m pytest -q` and `adk eval ...` pass.
6. Release through Cloud Build.

## Runbook template: "the copilot is issuing refunds it should not"

1. Switch to degraded mode: set `REFUND_AUTO_LIMIT=0` and redeploy, so every refund needs confirmation.
2. Pull traces for all `issue_refund` calls in the incident window.
3. Identify the failed layer: prompt, `before_tool_callback`, tool checks, or identity in session state.
4. Reverse wrong refunds through the payments system; notify affected customers.
5. Add eval cases for the incident; fix; verify; release; write a post-incident review.

## Cost report (weekly)

Total spend, cost per conversation, cost per resolved conversation, split by agent and model.
