# Chapter examples

Short, runnable listings from *Building Agentic AI* for the chapters
that have no capstone milestone of their own. Each file is printed in
the book; the file name starts with its chapter number.

| File | Chapter | What it shows |
|---|---|---|
| `ch03_react_loop.py` | 3 | A ReAct loop without a framework |
| `ch03_reflection.py` | 3 | Reflection driven by unit-test results |
| `ch05_rag.py` | 5 | Chunk, embed, retrieve and answer with citations |
| `ch05_hybrid_rerank.py` | 5 | BM25, reciprocal rank fusion and re-ranking |
| `ch07_llm_judge.py` | 7 | LLM-as-judge with a bootstrap confidence interval |
| `ch07_input_guardrail.py` | 7 | A layered input guardrail |
| `ch08_langgraph_router.py` | 8 | The routing pattern in LangGraph |
| `ch14_cost_estimator.py` | 14 | Monthly token-cost estimate |
| `ch14_pii_redaction.py` | 14 | Redacting personal data before logging |
| `ch20_selfhost_app.py` | 20 | Serving the copilot with FastAPI instead of Agent Runtime |
| `Dockerfile.selfhost` | 20 | Container for the self-hosted copilot |
| `ch21_trace_report.py` | 21 | An operations report from trace spans |

Every example takes its model as a function argument, so the offline
tests in `examples/tests` run with fakes and need no cloud account:

```bash
pip install -r requirements.txt -r examples/requirements.txt
python -m pytest -q examples/tests
```

To run against Gemini, set the variables from Appendix A, including
`OPS_MODEL` (and `EMBED_MODEL` for `ch05_rag.py`), then run a file
from inside `examples/`, for example `python ch03_react_loop.py`.

To build and run the self-hosted copilot (Chapter 20) from the
repository root:

```bash
docker build -f examples/Dockerfile.selfhost -t koala-selfhost .
docker run -p 8080:8080 --env-file .env koala-selfhost
```
