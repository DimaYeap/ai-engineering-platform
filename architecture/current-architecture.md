# Current architecture — AS-IS

[Portfolio overview](../README.md) · [Status and evidence boundaries](../PROJECT_STATUS.md) · [Target architecture](target-architecture.md)

```mermaid
flowchart TB
    H["Human supervisor"]
    GIT["Git + Ansible<br/>Compose, SOPS + age"]
    EXT["External LLM providers"]
    subgraph M5["BOSGAME M5 · AI hub"]
        A["Ava · OpenClaw<br/>automatic dispatch paused"]
        AT["Atlas · Hermes Agent"]
        K["Kim · Hermes Agent"]
        Q["Quinn · Hermes Agent"]
        L["LiteLLM"]
        O["Ollama"]
        ACC["Agent Control Center<br/>dashboard + 3D office view"]
        KB["Shared knowledge vault"]
    end
    subgraph T430["ThinkPad T430 · operations"]
        PL["Plane backlog"]
        P["Prometheus"]
        GR["Grafana"]
        KI["Two-display kiosk"]
        GR --> KI
        AL["Alertmanager"]
    end
    subgraph PI["Raspberry Pi 4 · IoT"]
        Z["Zigbee2MQTT"] -->|device messages| MQ["Mosquitto / MQTT"] --> HA["Home Assistant"]
        E["ESPHome meters"] --> HA
        W["Ansible-managed wake sender"]
    end
    subgraph GPU["GPU worker · Windows"]
        GW["ComfyUI and remote GPU workloads"]
    end
    H -->|scope and approval| PL
    H -->|inspect| ACC
    H --> GIT -->|managed deployment| HA
    AT -->|infrastructure work| GIT
    AT -->|runbooks and evidence| KB
    K -->|release evidence| KB
    Q -->|research handoffs| KB
    A -. historical dispatch .-> K
    A -. historical dispatch .-> Q
    ACC -. historical work-item creation .-> PL
    A -. historical inference integration .-> L
    L -->|local route| O
    L -->|configured external routes| EXT
    L -->|metrics| P
    HA -->|metrics| P
    P --> GR
    P --> AL
    P -->|host and energy metrics| ACC
    ACC -->|office display| KI
    W -. S3 wake verified historically .-> GW
    classDef paused fill:#fef3c7,stroke:#b45309,color:#422006
    class A paused
```

Solid arrows show functional links in the deployed baseline, including configured provider routes; they do not prove a request was sent during the latest check. The Raspberry Pi, ThinkPad and M5 supply host metrics to Prometheus in addition to the application metrics shown. Dashed arrows denote integrations proven in earlier acceptance tests, not present-day operation. The diagram does not depict addresses, ports, credentials, or network trust boundaries. Restricted controls, agent state, and execution are distinct: a Plane item or an ACC observation does not start a run.
