# ✨ Generative AI with Bedrock

**Use it when** you have an approved need to call a foundation model.

> [!IMPORTANT]
> Bedrock is a restricted technology on CDP. Discuss your use case with the CDP team and get approval before
> designing around it.

A service with Bedrock enabled calls foundation models in the AWS London region through its own inference profile.
Every call to a generative model must use the guardrail linked to that profile, and IAM permissions enforce this. Usage
is tracked against the service for cost allocation.

## How it fits together

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    U(["icon:users User"]):::user
    subgraph CDP["CDP environment"]
        direction LR
        ALB["icon:waf icon:alb WAF + ALB"]:::platform
        subgraph PZ["Public zone"]
            FE["icon:ecs-service Frontend"]:::fe
        end
        subgraph PRZ["Protected zone"]
            BLB["icon:waf icon:alb Internal ALB"]:::platform
            BE["icon:ecs-service Backend"]:::be
        end
        MONGO[("icon:mongodb MongoDB")]:::data
        subgraph BR["Amazon Bedrock"]
            IP["icon:bedrock Inference profile"]:::platform
            GR["icon:bedrock Guardrail"]:::platform
            MODEL["icon:bedrock Model"]:::platform
        end
    end
    U -->|"🔒"| ALB -->|"🔒"| FE -->|"🔒"| BLB -->|"🔒"| BE
    BE -->|"🔒"| MONGO
    BE -->|"🔒"| IP --> GR
    GR <-->|"checks in and out"| MODEL
    GR -->|"🔒 response or block"| BE

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style CDP fill:#ffffff,stroke:#546e7a,stroke-width:2px
    style PZ fill:#f2fbfa,stroke:#00796b,stroke-dasharray:4
    style PRZ fill:#f5f9ff,stroke:#1565c0,stroke-dasharray:4
    style BR fill:#f7f9fa,stroke:#546e7a,stroke-dasharray:4
```

## How it works on CDP

1. After approval, the CDP team creates an inference profile and a linked guardrail for each model the service
   needs. The service's IAM role gets permission to use them.
1. The service calls `InvokeModel` or `Converse` with its inference profile ARN and guardrail. Calling a model directly,
   or without the guardrail, fails with `AccessDeniedException`.
1. The guardrail filters both the prompt and the response for harmful content, PII and denied topics. It also checks
   that answers are grounded in the context you supplied. Grounding and relevance thresholds default to 0.75.
1. Each service also gets its own encryption keys.

## Things to know

- Only models available in the London region are supported. Cross-region inference is not.
- Start with a `HIGH` guardrail and lower it only if your use case needs to.
- Embedding models such as Titan Text Embeddings don't need a guardrail. They can store vectors in PostgreSQL with
  `vector`, subject to [Relational database](relational-database.md) approval.
- Test calls from the [CDP Terminal](../../build/operate/use-cdp-terminal.md) with the AWS CLI before writing code.
- A per-service Bedrock dashboard is available in Grafana on request.

## Build it

- [Use AI models](../../build/develop/use-ai-models.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Bedrock AI](../../build/develop/use-ai-models.md)
