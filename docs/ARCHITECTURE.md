# Architecture

**Status:** Completed, approved 2026-12-31 · Covers M00-08 (initial) and M00-09 (target)

This is the technical design. The [system overview](SYSTEM_OVERVIEW.md) explains the business reasons and each component's role; the [technology stack](milestones/M00-07-technology-stack.md) explains the choices. Nothing here is built yet.

## 1. Principles

1. **The LLM proposes; code decides.** The LLM has no tool that can submit a refund.
2. **Facts come from systems, not from chat.** Identity, ownership, amounts and refund status are always read again.
3. **Money records are separate from conversation state.** Losing or replaying a chat must never change a refund.
4. **Outside systems sit behind interfaces.** Each has a simulated version for tests.
5. **Unknown is a state.** It is recorded and resolved, never guessed.

## 2. Initial architecture (M00-08)

One Python process on a developer's machine, with no paid services required.

```mermaid
flowchart TB
    U[Browser<br/>simple chat page]

    subgraph P[One local Python process]
        API[FastAPI<br/>chat, confirmation and test sign-in]
        WF[LangGraph workflow]
        APP[Application services<br/>orders and refunds]
        DOM[Business rules<br/>eligibility, cap, customer limit]
        MEM[(Conversation state<br/>in memory)]
        REC[(Refund records<br/>in memory)]
        LLMI{{LLM interface}}
        ORDI{{Order interface}}
        PAYI{{Payment interface}}
    end

    SL[Simulated LLM<br/>default]
    BL[Claude Haiku on Bedrock<br/>optional, needs budget]
    SO[Synthetic orders]
    SP[Simulated payments<br/>can delay, fail or lose replies]

    U --> API
    API -->|message| WF
    API -->|confirm refund| APP
    WF --> MEM
    WF --> LLMI
    WF --> APP
    APP --> DOM
    APP --> REC
    APP --> ORDI
    APP --> PAYI
    LLMI --> SL
    LLMI -.-> BL
    ORDI --> SO
    PAYI --> SP
```

| Component | Responsible for | Must not |
|---|---|---|
| Chat page | Showing messages and a **Confirm refund** button | Hold business rules |
| FastAPI | Input checks, signed-in identity, errors | Accept a customer ID from the message |
| LangGraph workflow | Order of steps, tool choice, reply | Authorize or submit a refund |
| Application services | Order lookup, refund check and refund submission | Depend on LangGraph or FastAPI |
| Business rules | Eligibility, ₹2,000 order cap, customer limit | Perform input or output of any kind |
| Interfaces | Hiding which provider is used | Leak provider-specific types |

### Request flow

1. The page sends a message. FastAPI adds the signed-in identity from the session.
2. The workflow loads the conversation and asks the LLM to answer or choose a tool. The tools are **look up order**, **check refund** and **hand off**.
3. The application service runs the tool with the signed-in identity and store records.
4. The LLM writes the reply. Amounts, refund status and references are inserted by code.
5. For an eligible refund, the service stores a pending action. The page shows its order, item, amount and currency with a confirm button.
6. The button calls a separate endpoint. The service verifies that the confirmation matches the signed-in customer and the pending action, repeats every check, and then submits the refund. **The LLM is not involved in this step.**

A message may use at most 6 LLM calls (NFR-COST-02).

### Known limits, kept on purpose

The initial version has no shared state, policy retrieval, LLM fallback or strong duplicate protection. Each gap is reproduced and fixed in its own milestone. All payments are simulated, so these gaps cannot cause a real loss.

Test sign-in lets a developer choose a synthetic customer. The application must refuse to start with it outside local and test environments.

## 3. Target production architecture (M00-09)

### 3.1 Components and trust boundaries

```mermaid
flowchart TB
    C[Customer browser]
    F[Finance approver]
    ST[Support staff]
    CF[CloudFront<br/>public edge]

    subgraph PRIV[Private AWS network, Mumbai]
        ALB[Application Load Balancer]
        APP[Application tasks<br/>ECS with Fargate]
        WK[Worker tasks<br/>same code, separate service]
    end

    subgraph AI[AI services]
        LLM[Bedrock<br/>Haiku, Sonnet as model fallback]
        GR[Bedrock Guardrails]
        RET[(Titan Embeddings and<br/>S3 Vectors policy index)]
    end

    DB[(DynamoDB<br/>conversations, refunds, audit)]
    Q[[SQS and failed-message queue]]

    subgraph EXT[External systems]
        IDP[Sign-in provider]
        STORE[Shopify orders<br/>Razorpay refunds]
        FD[Freshdesk cases]
    end

    C --> CF
    F -->|approve or reject| CF
    CF --> ALB
    ALB --> APP
    APP --> AI
    APP --> IDP
    APP --> DB
    APP --> STORE
    WK --> DB
    WK --> STORE
    WK <--> Q
    WK --> FD
    ST --> FD
```

Both services also read credentials from Secrets Manager and send logs, metrics and traces to CloudWatch. These links are left out to keep the diagram readable.

| Boundary | Control |
|---|---|
| Internet to edge | HTTPS, request size and rate limits; the load balancer has no public address |
| Edge to application | Verified sign-in; customer and staff roles kept separate |
| Text to LLM | Messages, reviews and retrieved text are data. Text returned by tools gets its own Guardrails check, because the prompt-attack filter does not check tool results |
| Workflow to refund service | Only typed requests; every fact is read again |
| Application to external systems | Limited credentials from Secrets Manager; replies are validated |
| Records to logs | No message text, payment data or personal details in logs |

### 3.2 Customer request flow

```mermaid
sequenceDiagram
    actor C as Customer
    participant A as Application
    participant G as Guardrails
    participant D as DynamoDB
    participant M as LLM via LiteLLM
    participant T as Tools and policy search

    C->>A: Message with session
    A->>A: Verify identity and limits
    A->>D: Load conversation and version
    A->>G: Check message
    G-->>A: Allowed
    loop At most 6 LLM calls
        A->>M: Conversation and available tools
        M-->>A: Tool request or reply
        A->>T: Run tool with signed-in identity
        T-->>A: Facts or policy passages
        A->>G: Check untrusted text from tools
        G-->>A: Allowed or removed
    end
    A->>G: Check reply
    G-->>A: Allowed
    A->>D: Save if version is unchanged
    A-->>C: Reply with sources
```

If a check is unavailable, the assistant uses the fixed responses in [M00-04](milestones/M00-04-non-functional-requirements.md#41-when-safety-screening-is-unavailable). The version check stops two simultaneous messages from overwriting each other.

### 3.3 Policy ingestion and retrieval

```mermaid
flowchart TB
    subgraph IN[Publishing a policy]
        P[Policy files<br/>in this repository] --> R[Review and approval]
        R --> S[Split into sections<br/>add source and version]
        S --> E1[Titan Embeddings]
        E1 --> N[(New index version)]
        N --> T{Retrieval evaluation<br/>passes?}
        T -- Yes --> L[Make this version live]
        T -- No --> K[Keep current version]
    end

    subgraph OUT[Answering a question]
        Q[Customer question] --> E2[Titan Embeddings]
        E2 --> F[Search the live version]
        F --> H{Relevant passage?}
        H -- Yes --> A[LLM answers<br/>and names the source]
        H -- No --> D[Say it is unavailable<br/>and offer a handoff]
    end

    L -.-> F
```

The policy files are the authority; the index is a copy that can be rebuilt. Refund rule values, such as return periods, are stored as structured data next to the policy text. A test compares the two so that the assistant cannot say one thing and do another.

### 3.4 Refund execution and reconciliation

```mermaid
stateDiagram-v2
    [*] --> Reserved: customer confirms, total below cap
    [*] --> AwaitingApproval: customer confirms, approval needed
    AwaitingApproval --> Reserved: Finance approves, checks repeated
    AwaitingApproval --> Rejected: Finance rejects or a repeated check fails
    Reserved --> Submitted: sent with stored key
    Submitted --> Completed: provider confirms
    Submitted --> Pending: provider still processing
    Submitted --> Failed: provider refuses
    Submitted --> Unknown: reply lost
    Pending --> Completed: status confirmed
    Pending --> Failed: status confirmed
    Unknown --> Completed: refund found
    Unknown --> Pending: refund found, processing
    Unknown --> Submitted: confirmed not received, same key
    Unknown --> FinanceReview: not resolved in time
    Failed --> FinanceReview: person decides
    Completed --> [*]
    Rejected --> [*]
    FinanceReview --> [*]
```

- **Reserve** is one DynamoDB transaction. It records the refund as reserved and counts it towards the order's total and, if automatic, the customer's limit. A request awaiting approval already counts towards the order's total, so approving it does not count it twice. If any condition fails, nothing is saved and no payment is sent.
- **An approved refund may exceed the cap.** Finance's approval replaces the cap check only; ownership, eligibility and duplicate checks still apply.
- **An unknown refund is resubmitted only if** the provider's records show that it was not received and the same key is still known to be valid. Otherwise it goes to Finance.
- **Our record is permanent.** We do not rely on DynamoDB's 10-minute transaction token or on how long Razorpay remembers a key.
- **The worker reconciles** pending and unknown refunds on a schedule, and picks up any reserved refund left behind by a crash. A provider notification may speed this up but is verified first.
- **Rejected and confirmed failed refunds** no longer count towards the order's total.
- **After a restore,** all refunds pause until the [recovery controls](milestones/M00-04-non-functional-requirements.md#42-refund-recovery-controls) are complete.

### 3.5 Human approval

```mermaid
sequenceDiagram
    actor C as Customer
    participant A as Application
    participant D as DynamoDB
    participant W as Worker
    participant Q as SQS
    participant F as Freshdesk
    actor N as Finance approver
    participant P as Razorpay

    C->>A: Confirm refund of 4,500 rupees
    A->>D: Save approval request and handoff record
    A-->>C: Reference, chat stays open
    W->>D: Find unsent handoffs
    W->>Q: Queue handoff
    Q-->>W: Deliver, possibly twice
    W->>F: Create case once, with approval link
    N->>A: Sign in and open the request
    N->>A: Approve this item and amount
    A->>D: Save decision and approver
    W->>D: Pick up approved request
    W->>W: Repeat all refund checks
    W->>D: Reserve refund
    W->>P: Submit with stored key
    P-->>W: Status
    W->>D: Save status
    C->>A: Return to the chat
    A-->>C: Show decision and refund status
```

Saving the handoff before sending it means that an outage cannot lose it. Freshdesk shows the case, but **changing a Freshdesk ticket never approves a refund**. Only a signed-in approver's decision in our application does.

### 3.6 State, resilience and observability

| Topic | Design |
|---|---|
| Conversation state | LangGraph checkpoints in DynamoDB, 30-day expiry. Tasks keep nothing that cannot be lost |
| Business records | Separate refund, approval, handoff and audit records, 24 months. Never stored only in a checkpoint |
| Time limits | One 30 s budget per message, shared by all steps |
| LLM failure | Limited retries, then **model fallback** to Sonnet. There is no provider failover |
| Dependency failure | Stop calling a failing service for a short time; keep other functions available |
| Overload | Per-customer limits and a clear "busy" reply |
| Placement | At least two application tasks in different availability zones, in one region |
| Tracing | One ID links the message, LLM calls, tools, refund and case |
| Alarms | Outages, error rate, unknown refunds, failed-message queue and daily cost |

### 3.7 Progressive introduction

The [roadmap](ROADMAP.md) shows which component each of the eight scenarios adds. A component is not added before the milestone that demonstrates the need for it.

## 4. Open questions answered

Questions come from the [system overview](SYSTEM_OVERVIEW.md#7-open-architecture-questions).

| ID | Answer | Final by |
|---|---|---|
| OQ-01 | A private Application Load Balancer behind CloudFront | M02 |
| OQ-02 | Standard OpenID Connect sign-in behind our own interface, with separate customer and staff roles. The provider is deferred; local test sign-in is enough for M01 | M02 for customers, M07 for staff |
| OQ-03 | A minimal approval page in our application; Freshdesk only holds the case | M07 |
| OQ-04 | Version-controlled policy files in this repository, published to the index after review | M04 |
| OQ-05 | Accepted limit: no provider failover; use the approved safe behaviour | Review in M05 |
| OQ-06 | AWS Secrets Manager for external credentials; task roles for AWS access, with no stored AWS keys | M02 |
| OQ-07 | A second ECS service using the same code | M06 for reconciliation, M07 for handoffs |
| OQ-08 | Provisional customer limit (D-21) | After validation |

## 5. Approved decisions

| ID | Decision | Alternative | Why, and the trade-off |
|---|---|---|---|
| D-27 | The customer confirms a refund with a button. The confirmation is bound to the signed-in customer and the specific order, item, amount and currency; if any of them changes, it is invalid | Let the LLM interpret a typed "yes" | A misread or manipulated message cannot confirm a payment; slightly less conversational |
| D-28 | Finance approves in a minimal internal page with role-based authorization and an audit record. Every refund check is repeated before payment | Approve through a Freshdesk status | Gives proof of identity and of the exact amount; one small page to build |
| D-29 | Synthetic policies and non-sensitive configuration are version-controlled in this repository. Confidential business rules and real customer data are never published here | A document store with an editing tool | Review and history come free; a real store would need private storage and a friendlier editing tool |
| D-30 | The worker is a separate ECS service with the same code. **Proposed design:** compare ECS with Lambda in M07, using measured workload and cost | AWS Lambda | One codebase and way to test; costs more when idle |
| D-31 | Cloud access is restricted to approved testers. Public access requires the applicable security (M08) and release checks to pass | Public from M02 | M02 comes before the security milestone; the public demonstration comes later |

## 6. Deferred decisions

None of these blocks M01.

| Topic | Decide in |
|---|---|
| Infrastructure-as-code tool and sign-in provider | M02 |
| LangGraph DynamoDB package or our own storage; table design | M03, M06 |
| Passage size, number of results and relevance threshold | M04, by evaluation |
| LiteLLM library or gateway (D-25) | M05 |
| ECS or Lambda for the worker (D-30) | M07 |
| Guardrails tier, given where each tier processes data | M08 |
| How to stream replies while checking them first; affects the 3 s target | M08 |
| Load-testing tool | M10 |
