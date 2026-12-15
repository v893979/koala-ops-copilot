"""Chapter 21: an operations report from exported trace spans.

Each span is a dict with name, trace_id, start and end (seconds) and
attributes that follow the OpenTelemetry GenAI conventions.
"""

import statistics
from collections import Counter, defaultdict


def percentile(values: list[float], p: float) -> float:
    values = sorted(values)
    return values[min(len(values) - 1, int(p / 100 * len(values)))]


def report(spans: list[dict]) -> dict:
    runs = defaultdict(list)
    for span in spans:
        runs[span["trace_id"]].append(span)

    latency, tokens = [], Counter()
    tool_calls, tool_errors = Counter(), Counter()
    for trace in runs.values():
        latency.append(max(s["end"] for s in trace)
                       - min(s["start"] for s in trace))
        for s in trace:
            a = s.get("attributes", {})
            tokens["input"] += a.get("gen_ai.usage.input_tokens", 0)
            tokens["output"] += a.get("gen_ai.usage.output_tokens", 0)
            tool = a.get("gen_ai.tool.name")
            if tool:
                tool_calls[tool] += 1
                tool_errors[tool] += "error.type" in a

    return {
        "runs": len(runs),
        "latency_p50_s": round(statistics.median(latency), 2),
        "latency_p95_s": round(percentile(latency, 95), 2),
        "tokens_per_run": {k: v // len(runs) for k, v in tokens.items()},
        "tool_error_rate": {t: round(tool_errors[t] / n, 3)
                            for t, n in tool_calls.items()},
    }
