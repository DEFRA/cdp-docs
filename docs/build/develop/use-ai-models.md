# 🤖 Use AI models

Call generative AI models, such as Claude, Nova, Llama, and GPT-OSS, from your service through Amazon Bedrock, with
content safety filters applied to every request.

**How to get it:** 🔴 Approval needed. AI models are a restricted technology on CDP. Talk to the CDP team about your
use case before you start.

🧩 **Design pattern:** [Generative AI with Bedrock](../../architecture/patterns/bedrock-ai.md): how the pieces fit
together, and what to decide first.

## What you get

| | What it means for your service |
| --- | --- |
| **Models** | Foundation models in the AWS London region, `eu-west-2`. Cross-region inference isn't supported |
| **Inference profiles** | One per model, named for your service. You call a model through its profile, never directly. Usage and cost are tracked against your service and environment |
| **A guardrail** | Linked to each inference profile. It filters what goes into and comes out of the model. You can't call a generative model without it |
| **Access through IAM** | Your service's IAM role can call only its own inference profiles, with their guardrails. Each service has its own encryption keys |

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    S["icon:ecs-service Your service"] -->|"🔒"| P["icon:bedrock Inference profile"]
    P --> G["icon:bedrock Input guardrail"]
    G -->|"allowed"| M["icon:bedrock Model"]
    M --> G2["icon:bedrock Output guardrail"]
    G2 -->|"🔒"| S
    G -.->|"blocked"| X["❌ Blocked"]

    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class S be
    class P,G,G2,X,M platform
```

## Choose a model

| Model | ID | From | Good for |
| --- | --- | --- | --- |
| Claude Sonnet 5 | `anthropic.claude-sonnet-5` | Anthropic | Complex reasoning, coding, agents |
| Claude Sonnet 4.6 | `anthropic.claude-sonnet-4-6` | Anthropic | Complex reasoning, coding, agents |
| Nova Pro | `amazon.nova-pro-v1:0` | AWS | Text, images, and video, in several languages |
| Nova Lite | `amazon.nova-lite-v1:0` | AWS | Text, images, and video, at lower cost |
| GPT-OSS 120B | `openai.gpt-oss-120b-1:0` | OpenAI | Open-weight model for complex text tasks |
| GPT-OSS 20B | `openai.gpt-oss-20b-1:0` | OpenAI | Open-weight model for general text tasks |
| Llama 3 70B Instruct | `meta.llama3-70b-instruct-v1:0` | Meta | Open model for general text tasks |
| Llama 3 8B Instruct | `meta.llama3-8b-instruct-v1:0` | Meta | Smaller, faster open model |
| Titan Text Embeddings V2 | `amazon.titan-embed-text-v2:0` | AWS | Turning text into vectors for search and retrieval. It doesn't need a guardrail, because it doesn't generate content |

The CDP team can turn on other models available in the London region. Talk to Defra's principal developers before
you ask.

## Choose a guardrail

Each guardrail combines a **filtering level**, for harmful content, with a way of **handling personal data**:

| Level | Harmful content | With personal data |
| --- | --- | --- |
| **High** | Blocks most harmful content | Blocked, masked, or detected and flagged only |
| **Medium** | Balanced filtering that suits most services | Blocked, masked, or detected and flagged only |
| **Low** | Minimal filtering that lets more content through | Blocked, masked, or detected and flagged only |

That gives nine standard guardrails. Their names start with `cdp-platform-` and the level, such as
`cdp-platform-high-pii-block`.

> [!TIP]
> Start with **High**. Lower it only if your use case needs it and you can explain why.

Every guardrail filters these kinds of harmful content: hate, insults, misconduct, prompt attacks, violence, and
sexual content.

Guardrails also check **grounding**: how well a response is supported by the context you gave the model, and how
relevant it is to the question. Each gets a score from 0 to 1, and responses scoring under **0.75** on either are
blocked. The CDP team can change these thresholds.

The CDP team can also add, on request:

- **denied topics**, such as medical, legal, or financial advice, each with a name, definition, and examples, and the
  message users see when one is blocked
- a **custom guardrail**, by exception only, if none of the standard ones fits

## Get access

1. Talk to the CDP team in [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6) about your use
   case. Tell them which models you need, and which guardrail.
2. Once it's approved, the CDP team creates an inference profile for each model, linked to your guardrail, and gives
   your service permission to use them.

**Check it worked:** in [CDP Terminal](../operate/use-cdp-terminal.md) for your service, list your inference profiles. Each one shows the model it's for:

```bash
aws bedrock list-inference-profiles --type-equals APPLICATION | \
  jq '[.inferenceProfileSummaries[] | select(.inferenceProfileName | startswith(env.SERVICE)) |
      {model: .models[0].modelArn, profile: .inferenceProfileArn}]'
```

Then find the ARN of your guardrail:

```bash
aws bedrock list-guardrails | jq '[.guardrails[] | {name, arn}]'
```

Put both ARNs in your service's [configuration](configure-your-service.md#set-configuration), for each environment.

## Call a model from your code

Use the Bedrock `Converse` API. It works the same way for every model. Pass the **inference profile ARN** as the
model ID, and always include the guardrail:

```javascript
import { BedrockRuntimeClient, ConverseCommand } from '@aws-sdk/client-bedrock-runtime'

const bedrock = new BedrockRuntimeClient({ region: 'eu-west-2' })

const response = await bedrock.send(
  new ConverseCommand({
    modelId: config.get('bedrock.inferenceProfileArn'), // not the model ID
    guardrailConfig: {
      guardrailIdentifier: config.get('bedrock.guardrailArn'),
      guardrailVersion: '1'
    },
    messages: [{ role: 'user', content: [{ text: 'Summarise this inspection report: …' }] }]
  })
)

if (response.stopReason === 'guardrail_intervened') {
  // the guardrail blocked the input or output: show a suitable message
}
const answer = response.output.message.content[0].text
```

Your service's IAM role signs the request: you don't need keys. The older `InvokeModel` API also works, with the same
inference profile and guardrail, but its request format differs for each model.

### Try it from CDP Terminal

```bash
aws bedrock-runtime converse \
  --model-id "$inference_profile_arn" \
  --guardrail-config "{\"guardrailIdentifier\": \"$guardrail_arn\", \"guardrailVersion\": \"1\", \"trace\": \"enabled\"}" \
  --messages '[{"role": "user", "content": [{"text": "Is this working?"}]}]'
```

## Monitor it

- The **AWS Bedrock** dashboard in Grafana shows usage across every service in an environment.
- A **`<service> (bedrock)`** dashboard shows your service's usage. Ask in #cdp-support to turn it on.

Your service's AI costs are tracked through its inference profiles, by service and environment, and
charged to your service code like its other resources. See [Costs](../../onboarding/costs.md#what-you-pay-for).

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| `AccessDeniedException` using a model ID | Models can only be called through your inference profile | Use the inference profile ARN as `modelId` |
| `AccessDeniedException` using your inference profile | The guardrail is missing, or isn't the one linked to that profile | Pass the guardrail linked to the profile, with its version |
| No inference profiles listed | Your service hasn't been approved or set up yet | Ask the CDP team in #cdp-support |
| `stopReason` is `guardrail_intervened` | The guardrail blocked the input or output | Turn on `trace` to see why. If the filtering is wrong for your use case, talk to the CDP team |
| Answers are blocked for poor grounding | The response wasn't supported well enough by the context you provided | Give the model the source material in the request, or ask the CDP team to change the threshold |
| A model you want isn't available | It isn't turned on, or isn't in the London region | Talk to Defra's principal developers, then the CDP team |

## Related

- [Store data](store-data.md): where to keep the content you give models
- [Configure your service](configure-your-service.md): where the ARNs go
- [Amazon Bedrock Converse API](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_Converse.html)

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the build guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Develop | 15 of 16 | [Run scheduled jobs](run-scheduled-jobs.md) | **[Build a prototype](build-a-prototype.md)** |

📚 [Build guides](../README.md#build-guides) · 🏠 [Start here](../../README.md)
