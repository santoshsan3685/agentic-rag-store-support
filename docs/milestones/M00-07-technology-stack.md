# M00-07: Technology Stack

**Status:** Completed and approved (2026-12-31)

This document selects the technologies and records why. How they fit together is decided in M00-08 and M00-09. Component roles are explained in the [system overview](../SYSTEM_OVERVIEW.md#4-component-level-explanation).

**Checked on 2026-12-31** against official documentation. Vendor limits and versions change, so each is checked again when its milestone starts. The assumed AWS region is Mumbai (`ap-south-1`).

## 1. Selected technologies

### Application

| Technology | Responsibility | Why selected | Alternatives and trade-offs | Introduced |
|---|---|---|---|---|
| **Python 3.13** | Application language | Mature AI libraries; supported by all selected packages | TypeScript suits web teams but has fewer AI evaluation tools | M01 |
| **FastAPI** with Pydantic | API, input validation, streaming | Typed inputs and streaming support | Django includes more than needed; Flask needs more added | M01 |
| **LangGraph 1.x** | Conversation workflow, saved progress, pause and resume | Explicit steps and a long-term support release line | Own code is simpler at first but must add pause and resume later; managed agents give less control over each step | M01 |
| **Refund rules** (plain Python) | Eligibility, cap and authorization | Must be deterministic and fully testable | A rules engine adds complexity that a small rule set does not need | M01 |
| **LiteLLM** (pinned library at first) | Time limits, retries and model fallback | One interface with built-in fallback | A LiteLLM gateway centralizes control but adds a service to secure; own code has fewer dependencies but more to maintain. **Library or gateway is decided in M05** | M05 |

### AI and knowledge

| Technology | Responsibility | Why selected | Alternatives and trade-offs | Introduced |
|---|---|---|---|---|
| **Claude Haiku 5.5** on Amazon Bedrock | Main LLM | The only current candidate below that fits the cost target (section 3) | Claude Sonnet 5.6 is more capable but far above the cost target | M01 |
| **Claude Sonnet 5.6** on Amazon Bedrock | Model fallback when Haiku is slow or limited | Same platform and message format | **Not provider failover:** it fails with Bedrock. A second provider would cover that but adds an account, cost and evaluation | M05 |
| **Titan Text Embeddings V2** | Search by meaning | Runs within Mumbai; accepts 8,192 tokens | Other embedding models may retrieve better; changing later means rebuilding the index | M04 |
| **Amazon S3 Vectors** | Policy index | No database to run; about 100 ms for frequent queries, by AWS's description | OpenSearch adds keyword search at higher cost; PostgreSQL with pgvector needs a running database | M04 |
| **Bedrock Guardrails** | Screening of input, output and retrieved text | Can be called separately from the LLM | Open-source filters avoid vendor dependence but need hosting and tuning | M08 |

### Data and integrations

| Technology | Responsibility | Why selected | Alternatives and trade-offs | Introduced |
|---|---|---|---|---|
| **DynamoDB** | Conversations, refund records and audit history | Conditional writes, all-or-nothing transactions and recovery to a chosen time | PostgreSQL offers richer queries but needs more operation | M03 |
| **Shopify** | Orders and returns | Provides order, delivery and return data, with development stores | Synthetic data alone is simpler but proves less | M01 simulated; M06 development store |
| **Razorpay** | Refund payments | Test mode and a refund idempotency key available in India | Stripe is widely used but fits the Indian scenario less directly | M01 simulated; M06 test mode |
| **Amazon SQS** | Handoff queue | Simple, durable and stores messages for up to 14 days | EventBridge suits many event types; direct calls lose requests during outages | M07 |
| **Freshdesk** | Support cases | Matches the scenario and has an API | A simulated support system is free; Zendesk is similar | M07 |

### Hosting, operations and quality

| Technology | Responsibility | Why selected | Alternatives and trade-offs | Introduced |
|---|---|---|---|---|
| **ECS with Fargate** | Runs the application | Long streaming replies without managing servers | Lambda costs less when idle but suits long streams less well; Kubernetes is too much for one service | M02 |
| **CloudFront** | Public entry point | Can reach a private load balancer, so the application needs no public address | A public load balancer is simpler but more exposed | M02 |
| **CloudWatch** | Logs, metrics and alarms | Works with the selected AWS services | Dedicated LLM tracing tools show more detail but add another data processor | M02 basic; M09 complete |
| **Promptfoo** | Evaluation and attack tests | Tests the whole application over HTTP or Python; open source (MIT) | pytest alone is enough for early checks; hosted platforms add cost | M04 first evaluations; M09 release gate |
| **uv, Ruff, mypy, pytest** | Packages, style, types and tests | Fast, common Python tools | pip and separate linters work but are slower to manage | M01 |

## 2. What the documentation confirmed

These findings affect the design. M00-08 and M00-09 must take them into account.

| ID | Finding | Effect on this project |
|---|---|---|
| V-01 | From Mumbai, Claude Haiku 5.5 and Sonnet 5.6 are available only through [cross-region routing](https://docs.aws.amazon.com/bedrock/latest/userguide/models-region-compatibility.html). The India option may process requests in Mumbai or Hyderabad | Use the India option, not the global one, so that LLM text stays in India |
| V-02 | Default [quota](https://docs.aws.amazon.com/general/latest/gr/bedrock.html) is 10 million tokens per minute for Haiku 5.5 and 6 million for Sonnet 5.6, and can be increased. Output tokens count 10 times | Covers our 3× estimate for Haiku but not 10× (section 3). An actual account may be given less |
| V-03 | The prompt-attack filter [does not check tool results](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-prompt-attack.html), and customer input must be tagged | **A hidden instruction in a review fetched by a tool would be missed.** M08 must send such text for a separate check. Refund rules remain the main protection |
| V-04 | Guardrails can run in Mumbai with a default of 100 requests per second. Its recommended Standard tier uses [routing to other Asia-Pacific countries](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-cross-region-support.html) | Choosing a tier is also a decision about where data is processed. Decide before M08 |
| V-05 | A DynamoDB [transaction token](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transaction-apis.html) prevents repeats for only 10 minutes | Duplicate protection must use our own permanent refund record |
| V-06 | DynamoDB can usually be restored to [about 5 minutes ago](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/PointInTimeRecovery_Howitworks.html) | The 5-minute data loss target has no safety margin. Refund reconciliation after a restore is essential |
| V-07 | SQS may [deliver a message more than once](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html). We found no Freshdesk feature that prevents duplicate tickets | Our own handoff record must prevent duplicate cases |
| V-08 | When LangGraph [resumes after a pause](https://docs.langchain.com/oss/python/langgraph/interrupts), the paused step runs again from its beginning | Never place a payment before a pause in the same step |
| V-09 | Shopify apps read only the [last 60 days of orders](https://shopify.dev/docs/api/usage/access-scopes) by default. Customer data needs extra access | Enough for typical return periods; request wider access only if needed |
| V-10 | A malicious LiteLLM release (1.107.0) was [published on PyPI on 2026-10-21](https://docs.litellm.ai/blog/security-incident-oct-21-2026). The LiteLLM server also had critical advisories in December | Start with the library and apply the checks in section 5.1 |
| V-11 | Promptfoo has [agreed to be acquired by OpenAI](https://www.promptfoo.dev/blog/promptfoo-joining-openai/) and says it stays open source. Telemetry is on by default, and attack tests may use a remote service | Turn off telemetry, sharing and remote generation. Keep examples in a portable format |
| V-12 | Freshdesk offers a [14-day trial](https://www.freshworks.com/freshdesk/pricing/) but no free plan | Use a simulated version by default and start the trial only for M07 validation |

## 3. Main LLM: preliminary cost and capacity estimate

**Preliminary and incomplete: not measured, and not a budget.** The reference assumes 6 messages per conversation, about 1.7 LLM calls per message and 6,300 tokens per call. That gives about 63,000 tokens per conversation.

| Model | List price per million input tokens | Estimated cost per conversation | Against the US$0.02 target |
|---|---|---|---|
| Claude Haiku 5.5 | US$0.10 | About US$0.006 | Within target, LLM input only |
| Claude Sonnet 5.6 | US$2.00 | About US$0.13 | About 6 times over |

The estimate treats all tokens as input, although output costs more. It uses Anthropic's list prices because we could not confirm Bedrock's price for Mumbai. "Within target" therefore covers LLM input only.

Later validation must measure the full cost per conversation:

- Input and output tokens, priced separately
- Guardrails checks on input, output and retrieved text
- Embeddings for questions and policy updates
- Retries and fallback calls, including the higher price of Sonnet
- Infrastructure, such as hosting, storage, queue, network and logs

| Peak load | Input tokens per minute | Estimated quota use | Default Haiku quota |
|---|---|---|---|
| 1× | 1.7 million | 2.5 million | 10 million |
| 3× | 5.0 million | 7.4 million | 10 million |
| 10× | 16.8 million | 24.8 million | Increase needed |

Quota use assumes 300 output tokens per call, which is **our assumption**.

Cost alone does not make Haiku the right choice. M01 must confirm that it chooses tools correctly (SM-04). If it does not, the options are to improve the prompts and tools, use Sonnet for difficult messages only, or change the cost target.

## 4. Not verified

| Assumption | When to verify |
|---|---|
| Bedrock price in Mumbai, and the quota given to the owner's account | Before any paid LLM call |
| Razorpay refund statuses, key lifetime and request limits in test mode | Start of M06 |
| Whether a Shopify development store is free for this use, and how to identify a signed-in customer | Before M06 |
| Which Freshdesk request limits apply to a trial account | Start of M07 |
| Whether the DynamoDB storage package for LangGraph is suitable; it is not in LangGraph's own list of storage options | Start of M03 |
| S3 Vectors query limits under load | M04 and M10 |

## 5. Left for M00-08 and M00-09

The stack also needs a load balancer, customer and staff sign-in, a secret store, an authoritative home for policies, and hosting for the background worker. These are [open questions OQ-01 to OQ-07](../SYSTEM_OVERVIEW.md#7-open-architecture-questions). AWS documentation confirms that CloudFront can reach a private Application Load Balancer and that ECS with Fargate supports one, so OQ-01 has a workable option.

**Model fallback is not provider failover** (OQ-05):

| Failure | Protection | Status |
|---|---|---|
| Haiku is slow, limited or failing | **Model fallback** to Sonnet on Bedrock | Selected; built in M05 |
| Bedrock is completely unavailable | **Provider failover** to an LLM outside Bedrock | Not provided. The assistant follows the [safe behaviour in M00-04](M00-04-non-functional-requirements.md#4-safe-degradation) |

An LLM from another provider would not be enough by itself, because Titan Embeddings and Guardrails also depend on Bedrock.

### 5.1 Dependency security and package integrity

These checks apply to every package, and especially to LiteLLM:

- Pin exact versions in a lock file and verify checksums at installation.
- Check security advisories before adding or upgrading a package, and scan dependencies on every change.
- Do not install a release on the day it is published. Wait at least 7 days (a provisional period), except for an urgent security fix.
- For LiteLLM, also verify its published package attestation.
- Keep LLM and cloud credentials limited, so that a harmful package can reach as little as possible.

## 6. Decisions

Reviewed by the project owner.

| ID | Question | Decision | Trade-off |
|---|---|---|---|
| D-23 | Which main LLM? | Claude Haiku 5.5, confirmed by evaluation in M01 | Lowest cost, but its tool use must be proven |
| D-24 | Which alternative LLM? | Claude Sonnet 5.6 on Bedrock, for **model fallback only** | Simple, but gives no protection against a complete Bedrock outage and costs more while in use |
| D-25 | How is LiteLLM used after the security incident? | Prefer a verified, pinned library at first. The final choice between library and gateway is **deferred to M05** | Saves fallback code; requires the checks in section 5.1 |
| D-26 | Where may LLM text be processed? | India only | Protects data location; global routing may offer more capacity |

## 7. Acceptance criteria

- [x] Every proposed component reviewed, with responsibility, reason, alternatives and milestone
- [x] Model availability, quotas and payment capabilities checked in official documentation
- [x] Unverified assumptions listed with a time to check them
- [x] Cost estimates marked preliminary, with the full cost items listed
- [x] Detailed architecture left for M00-08 and M00-09
- [x] Owner review comments applied
- [x] Final owner approval
