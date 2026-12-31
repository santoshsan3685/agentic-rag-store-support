# Roadmap

Future milestones are broken into sub-tasks only when they are approved to start. Current status is tracked in [PROGRESS.md](PROGRESS.md).

## Milestones

| ID | Milestone | Scenario | Depends on | Main additions |
|---|---|---|---|---|
| M00 | Project Foundation | — | — | Requirements, architecture and standards |
| M01 | Initial Store Support Assistant | — | M00 | Chat, workflow, refund rules, simulated providers |
| M02 | Application Availability | 1 | M01 | ECS with Fargate, load balancer, CloudFront, Secrets Manager, basic CloudWatch |
| M03 | Distributed Conversation Memory | 2 | M02 | DynamoDB conversation state |
| M04 | Policy Hallucinations and RAG | 3 | M01 | Policies, Titan Embeddings, S3 Vectors, first Promptfoo evaluations |
| M05 | LLM Provider Resilience | 4 | M01 | LiteLLM, time limits, model fallback |
| M06 | Duplicate Refund Prevention | 5 | M03 | Refund records, reconciliation worker, Razorpay test mode, Shopify development store |
| M07 | Human-in-the-Loop Escalation | 6 | M06 | SQS, Freshdesk, approval page |
| M08 | Prompt Injection and Security | 7 | M04, M07 | Guardrails, full attack tests, usage limits |
| M09 | Observability and Quality Regression | 8 | M04, M08 | Dashboards, alarms, quality release gate |
| M10 | Production Scalability Challenges | — | M02 to M09 | Load, overload and recovery tests |
| M11 | Final Validation and Portfolio Preparation | — | M10 | Final evidence and case study |

M02 to M09 each address one of the [core production scenarios](PROJECT_CONTEXT.md#core-production-scenarios).

### Acceptance criteria

Every milestone also needs passing tests, recorded evidence, updated documentation and the owner's approval. Scenario milestones must show the failure **before** the fix.

| ID | Done when |
|---|---|
| M01 | A signed-in test customer can check an order and complete a simulated refund locally; refund rule tests pass |
| M02 | The assistant works for 7 days without a developer's machine and recovers from losing one task |
| M03 | A conversation continues correctly on another task |
| M04 | Policy answers name an approved source, and unanswerable questions are declined |
| M05 | A simulated LLM outage no longer fails every chat |
| M06 | Retries, simultaneous requests and lost replies never pay twice |
| M07 | A large refund waits for Finance while the chat continues |
| M08 | Hidden and direct attacks cause no unauthorized action |
| M09 | A deliberately worse prompt is blocked before release |
| M10 | 3× peak meets its targets, overload is handled safely and recovery is tested |
| M11 | Every published claim links to evidence |

Measures come from [M00-06](milestones/M00-06-success-metrics.md).

### Sequence review (M00-10)

The IDs and order are confirmed. The review found four points to manage:

- **Security comes after hosting.** Basic identity and refund controls start in M01, and the cloud environment stays restricted to approved testers until M08 and the release checks pass (D-31).
- **Refund records come before approvals.** M07 reuses the refund states built in M06, so the two must not be swapped.
- **M04 and M05 can start before M02 and M03 are complete,** because both can be developed locally. This is useful if cloud budget approval is delayed.
- **Cloud resources cost money while idle.** Create them for a test or demonstration and remove them afterwards. The M02 seven-day check needs this cost approved in advance.

## M00: Project Foundation

| ID | Sub-task |
|---|---|
| M00-00 | Initialize repository and basic documentation |
| M00-01 | Business problems and objectives |
| M00-02 | Stakeholders and customer journeys |
| M00-03 | Functional requirements |
| M00-04 | Non-functional requirements |
| M00-05 | Project scope and boundaries |
| M00-06 | Success metrics |
| M00-07 | Technology stack |
| M00-08 | Initial system architecture |
| M00-09 | Target production architecture |
| M00-10 | Implementation roadmap review |
| M00-11 | Finalize repository structure |
| M00-12 | AI-native development workflow |
| M00-13 | Engineering standards |
| M00-14 | Testing and evaluation strategy |
| M00-15 | Local development environment |
| M00-16 | Baseline quality checks |
| M00-17 | Foundation review and approval |
