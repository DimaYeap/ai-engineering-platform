# Infrastructure and observability

The baseline separates an agent host and local inference, an observability tier and heterogeneous candidate workers. Prometheus and Linux telemetry feed the dashboard; model inventory and selected usage signals add context. Energy readings describe observed power, not permission to change physical state. A worker without fresh telemetry is not confirmed powered off. No energy saving, scheduling gain or inference speedup is claimed.

Ollama supplies local inventory and LiteLLM provides an inference gateway. The design supports local and external provider paths; this snapshot did not measure provider usage, completion quality or fallback. Hermes Agent and OpenClaw are runtime frameworks, not inference backends. The local knowledge base supports curated references; a shared retrieval service remains a candidate, not an accepted deployment.
