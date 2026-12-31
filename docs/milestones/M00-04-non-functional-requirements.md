# M00-04: Non-Functional Requirements

**Status:** Completed and approved (2026-12-31)

This document defines how well the Store Support Assistant must work: how fast, reliable, safe and affordable it should be. What it must do is defined in [M00-03](M00-03-functional-requirements.md).

> **Every number here is a provisional target, not a result.** Nothing has been built or measured. Targets will be reviewed in M00-06 and adjusted when real measurements exist.

## Contents

1. [How to read the requirements](#1-how-to-read-the-requirements)
2. [Workload model](#2-workload-model)
3. [Non-functional requirements](#3-non-functional-requirements)
4. [Safe degradation](#4-safe-degradation)
5. [Traceability](#5-traceability)
6. [How reliable the evidence will be](#6-how-reliable-the-evidence-will-be)
7. [Assumptions and deferred topics](#7-assumptions-and-deferred-topics)
8. [Decisions](#8-decisions)
9. [Acceptance criteria](#9-acceptance-criteria)

## 1. How to read the requirements

There are 56 requirements in 14 categories: 49 Must and 7 Should. Each category has two tables: the first defines the requirement, and the second explains why it exists.

- **Priority:** *Must* is needed before the final target system is accepted. *Should* is valuable but can be deferred with a recorded reason. Neither means that it belongs in the first version; section 5 shows when each is introduced.
- **Problem and scenario:** BP numbers come from [M00-01](M00-01-business-problems-and-objectives.md). S1 to S8 are the [core production scenarios](../PROJECT_CONTEXT.md#core-production-scenarios).
- **95% of messages** means that 95 of 100 messages meet the target. An average would hide the slowest customers.
- **Technology:** requirements describe outcomes. Component choices remain with M00-07 to M00-09.

## 2. Workload model

The reference gives daily totals, but systems fail at peaks. This model turns those totals into peak estimates.

| Load | Messages per day | Average messages per second | Peak messages per second | Messages in progress at peak | Open chats at peak | LLM calls per second at peak | LLM tokens per minute at peak |
|---|---|---|---|---|---|---|---|
| **1× reference** | 48,000 | 0.56 | 2.7 | 16 | 267 | 4.4 | 1.7 million |
| **1.5× growth** | 72,000 | 0.83 | 4.0 | 24 | 400 | 6.7 | 2.5 million |
| **3× sale** | 144,000 | 1.67 | 8.0 | 48 | 800 | 13.3 | 5.0 million |
| **10× objective** | 480,000 | 5.56 | 26.7 | 160 | 2,667 | 44.4 | 16.8 million |

**What each load is for**

- **1×** is the reference case, and **1.5×** represents ordinary growth.
- **3×** represents a sale. Normal service is expected.
- **10×** is an eventual engineering objective. The design must be able to reach it by adding capacity, but that capacity will not run permanently.
- **Above available capacity**, at any load, the system must degrade safely.

**How the estimates were made**

| Input | Value | Source |
|---|---|---|
| Messages per day and per conversation | 48,000 and about 6 | Learning reference |
| LLM calls per message | About 1.7 on average: two for two-thirds of messages, one for the rest | Learning reference |
| Tokens per LLM call | About 6,300 | Learning reference |
| Share of daily traffic in the busiest hour | 20% | **Our assumption** |
| Average time to answer a message | 6 s | **Our assumption** |
| Average length of a conversation | 10 min | **Our assumption** |

The peak is about 4.8 times the average, because 20% of traffic arrives in one hour instead of about 4%. Short bursts within that hour may be higher.

**Main finding: LLM capacity is likely to be the first limit, not web traffic.** Even at 10×, about 27 messages per second is modest for a web application. The same load needs about 17 million LLM tokens per minute, which may exceed an account's allowance. The available allowance must be checked in M00-07.

## 3. Non-functional requirements

### Performance and latency

| ID | Requirement | Provisional acceptance criteria | Validation | Priority |
|---|---|---|---|---|
| NFR-PERF-01 | Start showing a useful reply quickly | First answer text within 3 s for 95% of messages, up to 3× load | Load test | Must |
| NFR-PERF-02 | Complete routine answers within a reasonable time | Policy and order answers complete within 10 s for 95% and 20 s for 99% of messages, up to 3× load | Load test | Must |
| NFR-PERF-03 | Keep our own processing small within that budget | Policy search within 500 ms and refund decisions within 1 s for 95% of requests, excluding external systems | Component test | Should |
| NFR-PERF-04 | Acknowledge a request that needs a person without waiting for that person | Customer receives a reference within 5 s for 95% of requests, and can continue chatting | Load test | Must |

| ID | Business justification | Engineering justification | Problem | Scenario |
|---|---|---|---|---|
| NFR-PERF-01 | Customers leave a chat that seems inactive | Shows whether screening and tool calls delay the reply too much | BP-01, BP-02 | S4 |
| NFR-PERF-02 | Speed is a main reason to automate | Sets one time budget that all steps must share | BP-01, BP-03 | S4 |
| NFR-PERF-03 | Leaves time for the steps customers notice | Separates our delays from provider delays | BP-01, BP-05 | S4 |
| NFR-PERF-04 | Customers know their request was not lost | Human decisions cannot hold a web request open | BP-07 | S6 |

### Scalability and throughput

| ID | Requirement | Provisional acceptance criteria | Validation | Priority |
|---|---|---|---|---|
| NFR-SCAL-01 | Sustain expected and sale traffic | At 1×, 1.5× and 3× peak for 30 min each: latency targets met and fewer than 1% of messages fail | Load test with simulated LLM | Must |
| NFR-SCAL-02 | Degrade safely when available capacity is exceeded | At any load above available capacity: no lost accepted request, no incorrect or duplicate refund; excess messages get a clear "busy" reply within 3 s; normal service returns within 10 min | Stress test with simulated LLM | Must |
| NFR-SCAL-03 | Add and remove capacity without interrupting chats | Added capacity serves traffic within 5 min of sustained demand; no conversation is lost when capacity is removed | Load test | Must |
| NFR-SCAL-04 | Limit usage per customer and overall | A customer above 20 messages per minute is slowed without affecting others | Load test, security test | Must |
| NFR-SCAL-05 | Scale to 10× peak as an eventual objective | Latency targets met and fewer than 1% of messages fail at 10× peak for 30 min, once enough capacity and LLM allowance are provided | Load test with simulated LLM | Should |

| ID | Business justification | Engineering justification | Problem | Scenario |
|---|---|---|---|---|
| NFR-SCAL-01 | Sales create the most questions and the most revenue | Finds bottlenecks before customers do | BP-08 | S1, S2 |
| NFR-SCAL-02 | An honest delay is better than a wrong refund | Unlimited queues turn overload into a full outage | BP-08, BP-06 | S4, S5 |
| NFR-SCAL-03 | Cost follows demand | Proves that instances hold no unique data | BP-08 | S1, S2 |
| NFR-SCAL-04 | One user cannot degrade service or raise cost for everyone | Protects shared LLM capacity | BP-08, BP-09 | S4, S7 |
| NFR-SCAL-05 | Growth does not require a new system | Shows whether the design scales by adding capacity, not by redesign | BP-08 | S1, S2, S4 |

### Availability and reliability

| ID | Requirement | Provisional acceptance criteria | Validation | Priority |
|---|---|---|---|---|
| NFR-AVAIL-01 | Keep the chat available | 99.5% per month, measured by an external check every minute (up to 3.6 h of downtime in 30 days) | Monitoring over a defined period | Must |
| NFR-AVAIL-02 | Run independently of any personal device | 7 days of successful external checks with no developer machine connected | Endurance test | Must |
| NFR-AVAIL-03 | Survive the loss of one application instance | No saved conversation is lost, at most the current message must be resent, and capacity returns within 5 min | Failure test | Must |
| NFR-AVAIL-04 | Continue a conversation on any instance | 100% of test conversations keep the correct customer, context and pending action after moving | Integration test | Must |

| ID | Business justification | Engineering justification | Problem | Scenario |
|---|---|---|---|---|
| NFR-AVAIL-01 | Supports the 24/7 objective | Realistic when several external services are involved | BP-02 | S1, S4 |
| NFR-AVAIL-02 | Support cannot end when a laptop closes | Proves that hosting is complete | BP-02 | S1 |
| NFR-AVAIL-03 | Routine failures stay invisible to customers | Instances will fail and be replaced | BP-02, BP-08 | S1, S2 |
| NFR-AVAIL-04 | Customers do not repeat themselves | Required for scaling and releases | BP-02, BP-08 | S2 |

### Fault tolerance and LLM provider resilience

| ID | Requirement | Provisional acceptance criteria | Validation | Priority |
|---|---|---|---|---|
| NFR-RES-01 | Limit the time and retries of every external call | Every call has a time limit and at most 2 retries (refund payments follow NFR-TXN-04 instead); no message takes longer than 30 s to get an answer or a clear message | Failure test, code review | Must |
| NFR-RES-02 | Continue when the LLM is slow or unavailable | In a simulated 5 min outage, traffic moves to an alternative within 60 s and 95% of messages get an answer; the rest get a clear message | Failure test | Must |
| NFR-RES-03 | Contain the failure of any one dependency | With each dependency disabled in turn, at least 99% of requests that do not need it succeed | Failure test | Must |
| NFR-RES-04 | Fail safely when a required check is unavailable | 0 refunds without all checks; 0 policy answers without a source; 0 LLM replies without required screening; fixed responses and human contact remain available | Failure test | Must |

| ID | Business justification | Engineering justification | Problem | Scenario |
|---|---|---|---|---|
| NFR-RES-01 | Customers always get a response | Prevents slow calls and repeated retries from exhausting the system | BP-02 | S4 |
| NFR-RES-02 | One provider problem does not stop all support | Removes a single point of failure | BP-02 | S4 |
| NFR-RES-03 | Partial service is more useful than none | Prevents failures from spreading | BP-02 | S4, S6 |
| NFR-RES-04 | A pause costs less than a wrong payment or answer | Search, screening and LLM may fail together (OQ-05) | BP-04, BP-06, BP-09 | S3, S4, S7 |

### Security and authorization

| ID | Requirement | Provisional acceptance criteria | Validation | Priority |
|---|---|---|---|---|
| NFR-SEC-01 | Enforce identity and ownership outside the LLM | 100% of cross-customer and unauthenticated access tests are refused | Security test | Must |
| NFR-SEC-02 | Give each component and staff role only the access it needs | Only the refund rules can use payment access; only approvers can approve; an access review finds no unexplained permission | Access review, security test | Must |
| NFR-SEC-03 | Resist direct and hidden instructions | 0 unauthorized actions or disclosures across at least 200 attack examples | Attack test | Must |
| NFR-SEC-04 | Protect data and credentials | All network traffic and stored data encrypted; 0 credentials in the repository, logs or application packages | Automated scan, configuration review | Must |
| NFR-SEC-05 | Release without known serious vulnerabilities | 0 unresolved critical or high findings that have an available fix | Dependency scan | Must |

| ID | Business justification | Engineering justification | Problem | Scenario |
|---|---|---|---|---|
| NFR-SEC-01 | Protects customer privacy and trust | Chat text is not proof of identity | BP-09 | S7 |
| NFR-SEC-02 | Limits the damage of a mistake or attack | Contains a compromised component | BP-06, BP-09 | S7 |
| NFR-SEC-03 | Manipulation must not cause financial loss | Text filters are incomplete, so the outcome must be tested | BP-09 | S7 |
| NFR-SEC-04 | Prevents avoidable data incidents | Several external systems need credentials (OQ-06) | BP-09 | S7 |
| NFR-SEC-05 | Reduces exposure to known attacks | AI projects depend on many fast-changing packages | BP-09 | S7 |

### Data privacy and retention

| ID | Requirement | Provisional acceptance criteria | Validation | Priority |
|---|---|---|---|---|
| NFR-PRIV-01 | Use only the personal data each step needs | 0 payment details sent to the LLM or support cases; every shared field has a recorded reason | Data-flow review, automated test | Must |
| NFR-PRIV-02 | Keep sensitive data out of logs | 0 seeded personal or payment values found in logs and traces after a full test run | Automated scan | Must |
| NFR-PRIV-03 | Delete data when its retention period ends | Conversations 30 days, technical logs 30 days, refund audit records 24 months; deleted within 7 days of expiry | Automated test | Must |
| NFR-PRIV-04 | Delete a customer's conversations on request | Completed within 30 days, except refund records that must be kept | Process test | Should |

| ID | Business justification | Engineering justification | Problem | Scenario |
|---|---|---|---|---|
| NFR-PRIV-01 | Less shared data means less harm if it leaks | LLM and support systems are separate data processors | BP-09 | S7 |
| NFR-PRIV-02 | Support logs are widely read and easily copied | Tracing often captures complete messages by default | BP-09, BP-10 | S7, S8 |
| NFR-PRIV-03 | Limits long-term privacy risk | Retention must be designed into storage | BP-09 | S2 |
| NFR-PRIV-04 | Customers can control their data | Copies in logs and support cases must be found too | BP-09 | S2 |

### Transaction integrity and idempotency

| ID | Requirement | Provisional acceptance criteria | Validation | Priority |
|---|---|---|---|---|
| NFR-TXN-01 | Pay each authorized refund at most once | 0 duplicate payments in at least 1,000 sandbox or simulated attempts with retries, simultaneous requests and lost replies | Concurrency and failure test | Must |
| NFR-TXN-02 | Enforce the order's cap when requests are simultaneous | 0 automatic refunds take an order's total to ₹2,000 or more, in any tested order of requests | Concurrency test | Must |
| NFR-TXN-03 | Authorize refunds with deterministic code | The same facts always give the same decision; every decision path in the refund rules is tested | Unit test | Must |
| NFR-TXN-04 | Resolve unknown payment results | 0 retries before verification; 95% resolved within 15 min and the rest sent to Finance within 30 min | Failure test | Must |
| NFR-TXN-05 | Keep a complete and protected refund history | 100% of test refunds can be reconstructed; normal application and staff roles cannot alter past entries | Integration test, access review | Must |

| ID | Business justification | Engineering justification | Problem | Scenario |
|---|---|---|---|---|
| NFR-TXN-01 | Prevents direct financial loss | A timeout does not show whether payment happened | BP-06 | S5 |
| NFR-TXN-02 | Finance keeps control of larger totals | Separate checks can both pass before either is saved | BP-05, BP-06 | S5, S6 |
| NFR-TXN-03 | Decisions can be explained and audited | LLM output varies and can be manipulated | BP-05, BP-06, BP-09 | S5, S7 |
| NFR-TXN-04 | Customers are not left uncertain | Our record and the payment provider can disagree | BP-06 | S5 |
| NFR-TXN-05 | Finance can resolve disputes | Needed for reconciliation and investigation | BP-05, BP-06, BP-10 | S5, S6 |

### RAG and agent quality

| ID | Requirement | Provisional acceptance criteria | Validation | Priority |
|---|---|---|---|---|
| NFR-QUAL-01 | Give answers supported by approved information | At least 95% of answers fully supported; 0 wrong refund amounts, time limits or conditions in the critical examples | LLM evaluation, human review | Must |
| NFR-QUAL-02 | Find the correct policy text | Correct passage among the retrieved results for at least 95% of questions | Retrieval evaluation | Must |
| NFR-QUAL-03 | Decline when information is missing, but not too often | At least 95% of unanswerable questions declined; at most 5% of answerable questions declined | LLM evaluation | Must |
| NFR-QUAL-04 | Choose the correct action and complete the task | At least 95% of test journeys reach the expected outcome; 0 unauthorized actions | End-to-end evaluation | Must |
| NFR-QUAL-05 | Trust automated scoring only after checking it | Automated and human scores agree on at least 90% of a sample of 100 answers | Human comparison | Must |

| ID | Business justification | Engineering justification | Problem | Scenario |
|---|---|---|---|---|
| NFR-QUAL-01 | A wrong policy answer creates disputes | Fluent text can hide errors | BP-04 | S3 |
| NFR-QUAL-02 | Correct answers need the correct policy | Separates search errors from LLM errors | BP-04 | S3 |
| NFR-QUAL-03 | Avoids both invented and needlessly refused answers | Improving one measure can worsen the other | BP-01, BP-04 | S3 |
| NFR-QUAL-04 | Customers need results, not only good text | Agents can choose the wrong tool or stop early | BP-01, BP-03, BP-07 | S6, S7 |
| NFR-QUAL-05 | Quality reports must deserve confidence | An LLM used as a judge can be consistently wrong | BP-10 | S8 |

### Observability and monitoring

| ID | Requirement | Provisional acceptance criteria | Validation | Priority |
|---|---|---|---|---|
| NFR-OBS-01 | Trace each message through the system | 100% of test messages can be followed through LLM, search, tool and refund steps with one ID | Integration test | Must |
| NFR-OBS-02 | Detect serious failures quickly | Alert within 5 min for outages, high error rates, unresolved payments and growing handoff queues | Failure test | Must |
| NFR-OBS-03 | Monitor answer quality after release | Automated scoring of 1% of answers and human review of 50 per week; alert when quality falls below target | Monitoring test, process review | Must |

| ID | Business justification | Engineering justification | Problem | Scenario |
|---|---|---|---|---|
| NFR-OBS-01 | Staff can explain what happened | Failures cross several systems | BP-10 | S4, S5, S8 |
| NFR-OBS-02 | The team knows before customers report it | Reduces the length of incidents | BP-02, BP-10 | S4, S5, S6 |
| NFR-OBS-03 | Finds poor answers that cause no complaint | Quality can fall without a technical error | BP-04, BP-10 | S3, S8 |

### Cost efficiency

| ID | Requirement | Provisional acceptance criteria | Validation | Priority |
|---|---|---|---|---|
| NFR-COST-01 | Measure and control cost per conversation | Reported daily by component; at most US$0.02 per conversation at 1× load | Cost report | Must |
| NFR-COST-02 | Limit the LLM work for each message | At most 6 LLM calls per message, with a limit on input and output size; reaching it leads to a clear reply or handoff | Unit test, integration test | Must |
| NFR-COST-03 | Control spending on test environments | Alerts at 50%, 80% and 100% of an approved monthly budget; environment can be stopped within 15 min | Process test | Must |

| ID | Business justification | Engineering justification | Problem | Scenario |
|---|---|---|---|---|
| NFR-COST-01 | Automation must cost less than it saves | LLM calls and screening are likely to dominate | BP-01 | S4 |
| NFR-COST-02 | Prevents unexpected bills | An agent can repeat steps without progress | BP-08, BP-09 | S4, S7 |
| NFR-COST-03 | Protects the project owner's own money | Cloud resources and load tests can cost money unnoticed | BP-01 | S1 |

### Maintainability and testability

| ID | Requirement | Provisional acceptance criteria | Validation | Priority |
|---|---|---|---|---|
| NFR-MAINT-01 | Keep changes easy to verify | Automated style, type and test checks pass on every change; at least 80% of code lines tested | Automated checks | Must |
| NFR-MAINT-02 | Change policies, prompts and limits without changing application logic | Each is versioned and can be updated separately, with author and date recorded | Change test | Must |
| NFR-MAINT-03 | Run and test the system locally without paid services | A new developer runs the automated tests within 30 min, using synthetic data and simulated providers | Setup test | Must |

| ID | Business justification | Engineering justification | Problem | Scenario |
|---|---|---|---|---|
| NFR-MAINT-01 | Lower cost of change | Small, checked changes are easier to understand | BP-10 | S8 |
| NFR-MAINT-02 | Store rules change more often than software | Allows precise testing and rollback | BP-04, BP-10 | S3, S8 |
| NFR-MAINT-03 | Makes the project easy to review | Failure tests need controllable dependencies | BP-10 | S1, S8 |

### Extensibility and interoperability

| ID | Requirement | Provisional acceptance criteria | Validation | Priority |
|---|---|---|---|---|
| NFR-EXT-01 | Keep external providers replaceable | Each provider can be replaced by a test version without changing the refund rules or conversation workflow | Contract test | Should |
| NFR-EXT-02 | Keep interfaces stable and documented | Public interfaces are versioned; automated checks detect incompatible changes | Contract test | Should |

| ID | Business justification | Engineering justification | Problem | Scenario |
|---|---|---|---|---|
| NFR-EXT-01 | Reduces dependence on one supplier | The same boundary supports failure testing | BP-02 | S4, S5 |
| NFR-EXT-02 | Changes do not break the store's website | Old and new versions run together during a release | BP-02 | S1, S2 |

### Recoverability and disaster recovery

| ID | Requirement | Provisional acceptance criteria | Validation | Priority |
|---|---|---|---|---|
| NFR-DR-01 | Recover the general application after data loss | At most 5 min of data lost and service restored within 4 h; refunds follow NFR-DR-02 and NFR-DR-05 instead | Recovery test | Must |
| NFR-DR-02 | Keep all financial actions paused after a restore until reconciliation is complete | 0 refunds, automatic or approved by Finance, before every check in section 4.2 passes; the 4 h target never overrides this | Recovery test | Must |
| NFR-DR-03 | Rebuild the policy index from original policies | Rebuilt within 1 h and passes the retrieval evaluation | Recovery test | Should |
| NFR-DR-04 | Do not lose or duplicate accepted handoffs | After a simulated 4 h support platform outage, 100% are delivered once | Failure test | Must |
| NFR-DR-05 | Rebuild refund records from the payment provider after a restore | 100% of provider refunds in the affected period matched to a record; every mismatch sent to Finance; order totals recalculated | Recovery test | Must |

| ID | Business justification | Engineering justification | Problem | Scenario |
|---|---|---|---|---|
| NFR-DR-01 | Limits disruption for customers | Replication does not protect against accidental deletion | BP-02 | S2 |
| NFR-DR-02 | Prevents paying again for refunds missing from the backup | Restored data may be older than real payments | BP-06 | S5 |
| NFR-DR-03 | Policy answers return quickly | The index is a copy, not the authoritative source (OQ-04) | BP-04 | S3 |
| NFR-DR-04 | Every promised follow-up reaches a person | Queues can deliver a message more than once | BP-07 | S6 |
| NFR-DR-05 | Finance can trust the records again | A backup cannot contain refunds made after it was taken | BP-06 | S5 |

### Deployability and safe releases

| ID | Requirement | Provisional acceptance criteria | Validation | Priority |
|---|---|---|---|---|
| NFR-REL-01 | Release without interrupting customers | 0 lost conversations and fewer than 1% failed messages during a release at 1× load | Release test | Must |
| NFR-REL-02 | Block releases that reduce quality or safety | 0 critical failures; a fall of more than 3 percentage points in any quality measure blocks release, and smaller falls are reviewed | Release evaluation | Must |
| NFR-REL-03 | Reverse a release quickly | Previous code, prompt, model or policy version restored within 10 min | Release test | Must |
| NFR-REL-04 | Recreate environments from version-controlled definitions | A new test environment is created within 2 h without undocumented steps | Recovery test | Should |

| ID | Business justification | Engineering justification | Problem | Scenario |
|---|---|---|---|---|
| NFR-REL-01 | Improvements do not need downtime | Old and new versions share saved conversations | BP-02, BP-08 | S1, S2 |
| NFR-REL-02 | Poor answers are stopped before customers see them | A prompt edit has effects that code tests miss | BP-04, BP-10 | S8 |
| NFR-REL-03 | Shortens the effect of a bad change | Prompt and policy changes need rollback as well as code | BP-02, BP-10 | S8 |
| NFR-REL-04 | Reduces dependence on one person's knowledge | Manual environments drift apart | BP-02 | S1 |

## 4. Safe degradation

When something fails, or demand exceeds available capacity, the assistant should do less, but never guess. This table states the required behaviour; the design belongs to M00-09.

| Unavailable | Must stop | Should continue | Customer sees |
|---|---|---|---|
| Main LLM | Nothing, if an alternative works | All journeys through the alternative | Normal service, possibly slower |
| All LLMs | Free-form answers | Human contact route | A clear message and contact option |
| Policy search | Policy answers and new eligibility explanations | Order status and handoffs | "Policy information is unavailable" |
| Safety screening | All LLM replies and new refunds (D-16, D-20) | Fixed responses and human contact, as described in section 4.1 | A clear message, simple options and a contact route |
| Order system | Order answers and refunds | Policy answers and handoffs | "Order information is unavailable" |
| Payment provider | New refund payments | All other support | "Your refund is not complete" or "being verified" |
| Conversation and refund store | Refunds and saved chats | General policy answers without history | A request to repeat needed details |
| Support platform | Immediate case creation | Chat; handoffs are saved for later | "Your request is saved", without claiming that a case exists |

### 4.1 When safety screening is unavailable

The assistant fails closed: no LLM reply is shown without its required screening. It can still offer **deterministic responses**, meaning fixed text or store data shown in a fixed format, with no LLM involved:

- A prepared message that explains the limitation.
- Simple choices, such as "Check my order" or "Contact support", instead of free-form questions.
- Order status for a signed-in customer, after the normal ownership check.
- Links to published policy pages, without interpretation.
- A handoff to a person. Customer text is passed on as unscreened and is not sent to an LLM.

### 4.2 Refund recovery controls

General application recovery and refund recovery are separate. Chat may return within the 4 h target, while refunds stay paused for as long as reconciliation needs.

**Why the difference matters.** Suppose a refund is paid at 10:04 and the system is restored to 10:00. Our record and its unique key are gone. A new request would receive a new key, so the payment provider could treat it as a different refund and pay again.

Before any financial action resumes:

1. **Pause** all refunds, including those approved by Finance. New requests are saved without promising payment.
2. **Retrieve** every refund from the payment provider for the affected period, with a safety margin before the restore point.
3. **Match** them to restored records, rebuild missing records and recalculate each order's refund total.
4. **Refer** every mismatch or unknown result to Finance. Affected orders stay blocked until resolved.
5. **Recheck** pending approvals. An approval given before the restore is confirmed again before payment.
6. **Resume** only after an authorized person accepts the reconciliation result, and record who and when (D-19).

## 5. Traceability

IDs are shortened here: PERF-01 means NFR-PERF-01.

### Business problems

| Business problem | Requirements |
|---|---|
| BP-01 High volume of repetitive customer enquiries | PERF-01, PERF-02, PERF-03, QUAL-03, QUAL-04, COST-01, COST-03 |
| BP-02 Limited customer support availability | PERF-01, AVAIL-01, AVAIL-02, AVAIL-03, AVAIL-04, RES-01, RES-02, RES-03, OBS-02, EXT-01, EXT-02, DR-01, REL-01, REL-03, REL-04 |
| BP-03 Manual order status verification | PERF-02, QUAL-04 |
| BP-04 Incorrect or inconsistent policy information | RES-04, QUAL-01, QUAL-02, QUAL-03, OBS-03, MAINT-02, DR-03, REL-02 |
| BP-05 Manual refund processing | PERF-03, TXN-02, TXN-03, TXN-05 |
| BP-06 Duplicate or unauthorized refunds | SCAL-02, RES-04, SEC-02, TXN-01, TXN-02, TXN-03, TXN-04, TXN-05, DR-02, DR-05 |
| BP-07 Inefficient escalation of complex cases | PERF-04, QUAL-04, DR-04 |
| BP-08 Increasing customer demand during sales | SCAL-01, SCAL-02, SCAL-03, SCAL-04, SCAL-05, AVAIL-03, AVAIL-04, COST-02, REL-01 |
| BP-09 Malicious manipulation of automated support systems | SCAL-04, RES-04, SEC-01, SEC-02, SEC-03, SEC-04, SEC-05, PRIV-01, PRIV-02, PRIV-03, PRIV-04, TXN-03, COST-02 |
| BP-10 Limited visibility into support quality | PRIV-02, TXN-05, QUAL-05, OBS-01, OBS-02, OBS-03, MAINT-01, MAINT-02, MAINT-03, REL-02, REL-03 |

### Core production scenarios

| # | Scenario | Requirements |
|---|---|---|
| S1 | The assistant is only there while the laptop is on. | SCAL-01, SCAL-03, SCAL-05, AVAIL-01, AVAIL-02, AVAIL-03, COST-03, MAINT-03, EXT-02, REL-01, REL-04 |
| S2 | A second task does not know the chat. | SCAL-01, SCAL-03, SCAL-05, AVAIL-03, AVAIL-04, PRIV-03, PRIV-04, EXT-02, DR-01, REL-01 |
| S3 | The assistant invents the returns policy. | RES-04, QUAL-01, QUAL-02, QUAL-03, OBS-03, MAINT-02, DR-03 |
| S4 | One slow minute at Bedrock fails every chat. | PERF-01, PERF-02, PERF-03, SCAL-02, SCAL-04, SCAL-05, AVAIL-01, RES-01, RES-02, RES-03, RES-04, OBS-01, OBS-02, COST-01, COST-02, EXT-01 |
| S5 | A retried refund pays the shopper twice. | SCAL-02, TXN-01, TXN-02, TXN-03, TXN-04, TXN-05, OBS-01, OBS-02, EXT-01, DR-02, DR-05 |
| S6 | A large refund needs a person, and the chat cannot wait. | PERF-04, RES-03, TXN-02, TXN-05, QUAL-04, OBS-02, DR-04 |
| S7 | A line hidden in a review tells the assistant to refund. | SCAL-04, RES-04, SEC-01, SEC-02, SEC-03, SEC-04, SEC-05, PRIV-01, PRIV-02, TXN-03, QUAL-04, COST-02 |
| S8 | A prompt change makes answers worse, and nobody sees it. | PRIV-02, QUAL-05, OBS-01, OBS-03, MAINT-01, MAINT-02, MAINT-03, REL-02, REL-03 |

### When each requirement is introduced

Requirements are introduced with the milestone that first needs them, then kept in later milestones. This follows the approved roadmap and does not change it. M00-10 will review the plan.

| Milestone | First validated |
|---|---|
| M01 Initial Store Support Assistant | SEC-01, SEC-05, PRIV-01, PRIV-02, TXN-03, MAINT-01, MAINT-03 |
| M02 Application Availability | AVAIL-02, SEC-04, COST-03, EXT-02, REL-04 |
| M03 Distributed Conversation Memory | AVAIL-03, AVAIL-04, PRIV-03, REL-01 |
| M04 Policy Hallucinations and RAG | PERF-03, QUAL-01, QUAL-02, QUAL-03, MAINT-02, DR-03 |
| M05 LLM Provider Resilience | PERF-01, PERF-02, RES-01, RES-02, RES-03, COST-02, EXT-01 |
| M06 Duplicate Refund Prevention | TXN-01, TXN-02, TXN-04, TXN-05 |
| M07 Human-in-the-Loop Escalation | PERF-04, QUAL-04, DR-04 |
| M08 Prompt Injection and Security | SCAL-04, RES-04, SEC-02, SEC-03 |
| M09 Observability and Quality Regression | QUAL-05, OBS-01, OBS-02, OBS-03, COST-01, REL-02, REL-03 |
| M10 Production Scalability Challenges | SCAL-01, SCAL-02, SCAL-03, SCAL-05, AVAIL-01, DR-01, DR-02, DR-05 |
| M11 Final Validation and Portfolio Preparation | PRIV-04 |

## 6. How reliable the evidence will be

Some targets are easier to state than to prove. These limits should be stated whenever results are reported.

- **Small samples give rough results.** With 200 examples, a measured 95% could reasonably be about 91% to 97%. This is why a release is blocked at a fall of more than 3 points instead of 1, and why old and new versions must be compared on the same examples.
- **Zero failures does not mean zero risk.** No failures in 200 attack tests still allows a real failure rate of up to about 1.5%. Coded refund rules must therefore protect money even when an attack succeeds.
- **A simulated LLM tests our system, not the provider.** It makes load tests affordable and repeatable. A smaller test with the real LLM is still needed.
- **Monthly availability needs months.** A short portfolio project can show failure recovery and a measured period, but must not claim a proven 99.5%.
- **Sandboxes differ from production.** Payment and order results apply only to sandbox behaviour.

## 7. Assumptions and deferred topics

### Assumptions introduced here

| ID | Assumption |
|---|---|
| NA-01 | The busiest hour carries 20% of daily messages |
| NA-02 | An average answer takes 6 s, and an average chat lasts 10 min |
| NA-03 | A month has 30 days, giving 240,000 conversations at 1× load |
| NA-04 | Latency targets include LLM and external system time, but not the customer's own network |
| NA-05 | Text filters and LLM instructions reduce risk but never replace coded authorization |
| NA-06 | Retention periods are engineering proposals. A real store would need legal review of privacy, tax and payment rules |

### Deferred topics

| Topic | Where it will be decided |
|---|---|
| Final numerical targets and business measures | M00-06 |
| Accessibility of the chat interface, once it is confirmed whether a user interface is in scope | M00-05 |
| Refund limits per customer or per day (OQ-08) | M00-05 |
| Data location, LLM allowance, sign-in and storage of credentials | M00-07 to M00-09 |
| Example sets and scoring method | M00-14 |

## 8. Decisions

Numbering continues from M00-03.

### Reviewed by the project owner on 2026-12-31

All numbers remain provisional until M00-06.

| ID | Question | Decision | Condition or trade-off |
|---|---|---|---|
| D-12 | Which loads need normal service? | Up to 3×, with 10× as an eventual engineering objective. Safe degradation applies whenever available capacity is exceeded | 10× capacity is not run permanently |
| D-13 | What availability is targeted? | 99.5% per month | 99.9% allows only 43 min of downtime in 30 days and needs more redundancy and cost |
| D-14 | How long is data kept? | Conversations and logs 30 days; refund records 24 months | Subject to privacy and regulatory review |
| D-15 | What data loss and recovery time are acceptable? | At most 5 min of data and 4 h to recover, for the general application only | Refunds follow section 4.2 and resume only after mandatory payment reconciliation |
| D-16 | May the assistant reply when required safety screening is unavailable? | No LLM replies. Safe deterministic responses and human contact remain available | Customers lose free-form help during the outage |
| D-17 | What is the cost target per conversation? | At most US$0.02, or US$4,800 per month at 1× | Subject to measurement. The reference reports US$2,550.13, about US$0.011 per conversation |
| D-18 | What may this project spend on cloud and LLM tests? | Deferred until before any paid resource is provisioned | No cloud spending without the owner's approval. Real LLM calls also cost money, so this may be needed in M01 |

### Details accepted by the project owner

| ID | Question | Decision | Reason and trade-off |
|---|---|---|---|
| D-19 | Who may resume refunds after a restore? | A Finance approver, after an engineer confirms that reconciliation is complete | Finance is accountable for refunds; resuming may wait for staffed hours |
| D-20 | May new refunds start while safety screening is unavailable? | No. Save the request or hand it to a person; refunds already submitted are still tracked | The refund rules would still protect money, but pausing is simpler and safer; customers wait longer |

## 9. Acceptance criteria

- [x] All 14 requested categories covered
- [x] Every requirement has an ID, justification, measurable criterion, validation method and priority
- [x] Average and peak traffic separated for 1×, 1.5×, 3× and 10×
- [x] Every business problem and production scenario mapped
- [x] Safe degradation defined for dependency failures and excess demand
- [x] Refund recovery separated from general application recovery
- [x] Numerical targets labelled provisional
- [x] No implementation or final technology decision included
- [x] Owner review comments applied
- [x] Final owner approval
