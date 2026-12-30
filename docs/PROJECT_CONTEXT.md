# Project Context

## Business context

An online clothing store receives repetitive customer enquiries about orders, delivery status, return policies and refunds.

The proposed assistant will retrieve authoritative store policies, access order information, execute eligible low-risk refunds and escalate complex or high-risk cases to human support.

Problems and objectives are defined in [M00-01](milestones/M00-01-business-problems-and-objectives.md).

## Reference workload

These are scenario assumptions, **not measured project results**.

| Assumption | Value | Source |
|---|---|---|
| Shoppers per day | 8,000 | [Learning reference](https://ai-system-designer.krishnaik.in/scenarios/store-support) |
| Messages per day | 48,000 | Learning reference |
| Messages per conversation | About 6 | Learning reference |
| Automatic refund cap | ₹2,000 | Project assumption; the reference describes a fixed cap without stating an amount |

The figures are consistent with one conversation per shopper per day (48,000 ÷ 6 = 8,000).

## Proposed architecture

All selections are proposals, subject to validation during subsequent milestones. The roles below are the initial intent, not final design decisions.

| Technology | Intended role |
|---|---|
| FastAPI | Application API |
| LangGraph | Agent orchestration |
| Amazon Bedrock | LLM access |
| LiteLLM | LLM gateway and provider fallback |
| Amazon Titan Embeddings | Policy text embeddings |
| Amazon S3 Vectors | Vector storage and retrieval |
| Shopify | Order information |
| Razorpay | Refund execution |
| DynamoDB | Conversation state and transaction records |
| Amazon SQS | Asynchronous escalation |
| Freshdesk | Human support tickets |
| Amazon Bedrock Guardrails | Input and output safety controls |
| Amazon ECS with Fargate | Application hosting |
| CloudFront | Public entry point and content delivery |
| CloudWatch | Logs, metrics and alarms |
| Promptfoo | Prompt evaluation and regression testing |

## Core production scenarios

These eight scenarios are the central learning and implementation reference for the project. Their titles come from the learning reference.

| # | Scenario | Milestone |
|---|---|---|
| 1 | The assistant is only there while the laptop is on. | M02 |
| 2 | A second task does not know the chat. | M03 |
| 3 | The assistant invents the returns policy. | M04 |
| 4 | One slow minute at Bedrock fails every chat. | M05 |
| 5 | A retried refund pays the shopper twice. | M06 |
| 6 | A large refund needs a person, and the chat cannot wait. | M07 |
| 7 | A line hidden in a review tells the assistant to refund. | M08 |
| 8 | A prompt change makes answers worse, and nobody sees it. | M09 |

### Approach

For every production scenario: **Build → Break → Understand → Fix → Validate**

1. **Build** the simplest version that works.
2. **Break** it by reproducing the failure.
3. **Understand** the root cause and the available options.
4. **Fix** it with the smallest sound change.
5. **Validate** with tests or evaluations, and record the evidence.

## Constraints

- Synthetic data and sandbox integrations only.
- Original implementation and documentation, with the learning reference acknowledged.
