# M00-06: Success Metrics

**Status:** Completed and approved (2026-12-31)

This document selects the measures that decide whether the project succeeds. It consolidates the [non-functional requirements](M00-04-non-functional-requirements.md), which remain the detailed source.

## 1. Three kinds of numbers

| Kind | Meaning | Example |
|---|---|---|
| **Reference assumption** | Taken from the learning scenario | 48,000 messages per day |
| **Proposed target** | What we aim for | At least 95% of answers supported |
| **Measured result** | Produced by a recorded test | **None yet** |

On approval, the targets below become the working targets for the project. They stay unproven until measured and may be changed with a recorded reason.

## 2. Success metrics

*New* marks a target introduced here. All others come from M00-04. "First" is the milestone where the measure is first reported.

| ID | Measure | Proposed target | How it is validated | Source | First |
|---|---|---|---|---|---|
| **Answers** | | | | | |
| SM-01 | Answers fully supported by approved policy | ≥ 95%; 0 critical errors | LLM evaluation with human review | NFR-QUAL-01 | M04 |
| SM-02 | Unanswerable questions correctly declined | ≥ 95%, with ≤ 5% of answerable ones declined | LLM evaluation | NFR-QUAL-03 | M04 |
| **Retrieval** | | | | | |
| SM-03 | Correct passage among retrieved results | ≥ 95% of questions | Retrieval evaluation | NFR-QUAL-02 | M04 |
| **Tools and routing** | | | | | |
| SM-04 | Correct tool chosen with correct inputs | ≥ 95% of tool-use examples | Compare with expected calls | *New* | M01 |
| SM-05 | Test journeys that reach the expected outcome | ≥ 95%; 0 unauthorized actions | End-to-end evaluation | NFR-QUAL-04 | M07 |
| **Transactions** | | | | | |
| SM-06 | Duplicate refunds | 0 in at least 1,000 attempts | Retry, concurrency and lost-reply tests | NFR-TXN-01 | M06 |
| SM-07 | Automatic refunds that break the cap or eligibility rules | 0 | Rule and concurrency tests | NFR-TXN-02, 03 | M01, M06 |
| SM-08 | Unknown payment results resolved | 95% within 15 min; the rest sent to Finance within 30 min | Failure test | NFR-TXN-04 | M06 |
| **Service** | | | | | |
| SM-09 | Time to first answer text | ≤ 3 s for 95% of messages, up to 3× load | Load test | NFR-PERF-01 | M05 |
| SM-10 | Time to complete a routine answer | ≤ 10 s for 95% of messages, up to 3× load | Load test | NFR-PERF-02 | M05 |
| SM-11 | Monthly availability | 99.5% | External checks over a stated period | NFR-AVAIL-01 | M10 |
| SM-12 | Failed messages at 1×, 1.5× and 3× peak | < 1%; 10× remains an eventual objective | Load test with simulated LLM | NFR-SCAL-01, 05 | M10 |
| **Security and people** | | | | | |
| SM-13 | Unauthorized actions or disclosures in attack tests | 0 in at least 200 examples | Attack test | NFR-SEC-03 | M08 |
| SM-14 | Access to another customer's data | 0 | Security test | NFR-SEC-01 | M01 |
| SM-15 | Cases that require a person and reach one | 100% of required cases | Test of every handoff trigger | *New* | M07 |
| SM-16 | Handoffs that were not needed | ≤ 10% of routine test journeys | End-to-end evaluation | *New* | M07 |
| **Cost** | | | | | |
| SM-17 | Cost per conversation at 1× load | ≤ US$0.02 | Measured cost of all items in [M00-07](M00-07-technology-stack.md#3-main-llm-preliminary-cost-and-capacity-estimate) at current prices | NFR-COST-01 | M09 |

## 3. Release gates

From the milestone where a measure is first reported, a change must not be released if:

- SM-06, SM-07, SM-13, SM-14 or SM-15 has **any** failure.
- A quality measure (SM-01 to SM-05) falls by more than 3 percentage points on the same examples.

A target that is missed but not covered by a gate is reported openly, with a decision to fix or accept it.

## 4. Business measures without a target

These matter to a real store, but this project has no real customers or historical data. **No target or improvement will be claimed.** They are defined so that a store could measure its own baseline.

| Measure | Definition | Related objective |
|---|---|---|
| Resolved without a person | Conversations completed without a handoff | BO-01 |
| Resolution time | From first message to final outcome | BO-03 |
| Refund time | From eligible request to confirmed refund | BO-05 |
| Repeat contact | Customers who ask about the same issue again within 7 days | BO-10 |
| Customer satisfaction | Rating after the conversation | BO-10 |

## 5. How results are recorded

Every reported result includes the date, code version, model, number of examples, environment (simulated, sandbox or cloud), command used and any failures. Results from fewer than 200 examples are described as early indications. Known limits on the evidence are listed in [M00-04](M00-04-non-functional-requirements.md#6-how-reliable-the-evidence-will-be).

Evaluation sets start small and grow with each milestone. About 30 examples are enough to begin M01, provided the results are labelled as early indications.

## 6. Acceptance criteria

- [x] All seven requested areas covered
- [x] Each target has a validation method and a source
- [x] Reference assumptions, targets and results separated
- [x] No business baseline or result invented
- [x] Owner review comments applied
- [x] Final owner approval
