# M00-05: Project Scope and Boundaries

**Status:** Completed and approved (2026-12-31)

This document sets what the project will and will not build. Detailed behaviour is in the [functional requirements](M00-03-functional-requirements.md).

## 1. Reference use case

One online clothing store, selling in India in rupees, with English-language support. All shoppers, orders, products, policies and payments are synthetic.

## 2. In scope

| Capability | Boundary | Introduced |
|---|---|---|
| Chat | Multi-turn, in English, through an API and one simple web chat page | M01 |
| Order and delivery status | The signed-in customer's own orders only | M01 |
| Eligibility and refund decisions | Coded rules; payment simulated at first | M01 |
| Cloud hosting | One environment, in one AWS region | M02 |
| Shared conversation state | Continues on any application instance | M03 |
| Policy, product and care answers | From approved synthetic documents only | M04 |
| LLM resilience | Time limits, limited retries and one alternative model | M05 |
| Refund payment | Razorpay test mode; full recorded amount per item | M06 |
| Finance approval and support handoff | Refund totals of ₹2,000 or more, and cases that need a person | M07 |
| Misuse protection | Direct and hidden instructions; repeated attempts | M08 |
| Monitoring, evaluation and reports | Operational and quality measures | M09 |
| Load and recovery tests | Mostly with a simulated LLM and simulated providers | M10 |

## 3. Out of scope

| Not included | What happens instead |
|---|---|
| Exchanges, cancellations and address changes | Handed to a person |
| Partial, goodwill or exception refunds | Handed to a person |
| Refunds to a different payment method | Refused, with a handoff offered |
| Live stock, live prices and product recommendations | The assistant explains the limitation |
| Email, SMS or WhatsApp notifications | Customers see the outcome when they return to the chat |
| Voice, images and languages other than English | Not supported |
| Storefront, checkout, warehouse or staff applications | Existing vendor tools or simple test tools |
| Multi-tenancy | One deployment serves one store |
| Real customers, real payments and compliance certification | Not claimed at any stage |
| Model training or fine-tuning | Prompts, retrieval and coded rules only |

## 4. Constraints

**Business**

- Automatic refunds require eligibility, an order refund total below ₹2,000 and a customer within the refund frequency limit (D-21).
- Payment authorization is always deterministic and never an LLM decision.
- Published results must be labelled as measured, estimated or reference assumptions.

**Technical**

- Python application, built in small steps that follow the roadmap.
- The application must run and be tested locally without paid services.
- No paid resource or LLM call without the owner's approved budget (D-18).
- Each external system sits behind a small interface, so that a simulated version can replace it.

## 5. Data and integration boundaries

| System | Default for development and automated tests | Real connection |
|---|---|---|
| LLM | Simulated replies | Amazon Bedrock, within an approved budget |
| Orders | Synthetic local data | Shopify development store with generated data |
| Payments | Simulated, including lost replies and duplicates | Razorpay test mode only |
| Support cases | Simulated | Freshdesk trial, for a short validation in M07 |
| Policies | Synthetic documents written for this project | None |

- Test data must not be copied from real people, orders or companies.
- Live-mode payment keys must never be configured. The application should refuse to start if it finds one.
- Sandbox results must not be described as production results.

## 6. Extending to other e-commerce businesses

Another store would use a **separate deployment** with its own data, credentials and policies.

| Reused | Configured | Needs new work |
|---|---|---|
| Conversation workflow, retrieval, refund controls, approval and monitoring | Policies, refund cap, staffed hours and tone | Different order, payment or support platforms, and new kinds of refund evidence |

We will not add abstractions for businesses that do not exist yet. The provider interfaces needed for testing are enough. Examples by sector are in the [system overview](../SYSTEM_OVERVIEW.md#6-adaptability-across-e-commerce-businesses).

## 7. Decisions

Reviewed by the project owner.

| ID | Question | Decision | Trade-off |
|---|---|---|---|
| D-21 | Should automatic refunds also be limited per customer (OQ-08)? | Yes, as a **provisional, configurable rule**. Starting value: after 2 automatic refunds in 30 days, later ones go to Finance | Limits misuse across many orders, but some honest customers wait. The value is not based on data and must be validated before it is treated as final |
| D-22 | Is a user interface in scope? | One simple, keyboard-accessible chat page | Enough to demonstrate the system without building a storefront |

## 8. Acceptance criteria

- [x] In-scope and out-of-scope capabilities defined
- [x] Business and technical constraints stated
- [x] Synthetic data and sandbox boundaries set
- [x] Extensibility described without multi-tenancy
- [x] Owner review comments applied
- [x] Final owner approval
