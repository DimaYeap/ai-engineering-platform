# Inference and model gateway

[Portfolio overview](../README.md#local-ai-and-inference-infrastructure) · [Platform status](../PROJECT_STATUS.md) · [Inference roadmap](../ROADMAP.md#3-local-and-external-ai-infrastructure)

## Deployed layers

| Layer | Responsibility | Evidence scope |
| --- | --- | --- |
| Hermes Agent and OpenClaw | Agent session, tool use and workflow behavior. | Hermes profiles and ACC registry readback; OpenClaw is Ava's declared runtime and automatic dispatch is paused. |
| Ollama on the M5 | Local inference using the hub's compute and memory. | Local Qwen3 embedding and Qwen3.6 generation routes are documented and configured; service active on the reference date. |
| LiteLLM and PostgreSQL on the M5 | Common model API, route configuration and gateway storage. | Configured local embeddings, local generation fallback and external generation via OpenRouter, including an OpenAI GPT-class route. Gateway liveness and Prometheus scrape established, not a new inference benchmark. |
| Windows GPU worker | Optional GPU workloads, including the documented ComfyUI environment. | Remote compute and S3 wake are separate from local Ollama routing; no transparent GPU pool or active job verified. |

The runtime and the serving backend are replaceable at different seams. A runtime defines how an agent handles tools, sessions and workflow state; a backend returns inference. The gateway gives us a place to standardize provider and model selection without making the workflow runner or operator console responsible for external model access.

## Proven scope and intended extension

The earlier Ava integration split dispatch from review. A scoped dispatch path handled a controlled rate-limit scenario and could fall back through configured external options to local generation. Review used a designated cloud route and failed closed on errors rather than treating an unavailable review as acceptance. That evidence is scoped to the historic Ava path and does not establish current cross-runtime routing or availability of every provider.

The target is a repeatable comparison of routing correctness, quality, failure behavior, budget and resource occupancy using approved inputs. Planned routing should distinguish a generation fallback from a review fallback, and check data eligibility before using an external provider. Resource scheduling will decide whether local capacity can serve the workload; that decision stays separate from data authorization and hardware power control.
