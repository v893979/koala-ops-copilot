"""Chapter 7: an LLM-as-judge evaluation with a confidence interval."""

import random

RUBRIC = """You are grading a customer-support reply.
Policy facts: {facts}
Customer question: {question}
Agent reply: {reply}
Score 1 if the reply is correct, follows the policy facts and is
polite; otherwise 0. Reply as JSON: {{"score": 0 or 1, "reason": "..."}}"""


def judge_case(case: dict, model) -> dict:
    verdict = model(RUBRIC.format(**case))
    return {"id": case["id"], "score": int(verdict["score"]),
            "reason": verdict["reason"]}


def bootstrap_ci(scores: list[int], runs: int = 2000, seed: int = 7):
    """95% confidence interval for the pass rate."""
    rng = random.Random(seed)
    means = sorted(
        sum(rng.choices(scores, k=len(scores))) / len(scores)
        for _ in range(runs))
    return means[int(0.025 * runs)], means[int(0.975 * runs)]


def evaluate(cases: list[dict], model) -> dict:
    results = [judge_case(c, model) for c in cases]
    scores = [r["score"] for r in results]
    low, high = bootstrap_ci(scores)
    return {"pass_rate": sum(scores) / len(scores),
            "ci95": (round(low, 2), round(high, 2)),
            "failures": [r for r in results if r["score"] == 0]}
