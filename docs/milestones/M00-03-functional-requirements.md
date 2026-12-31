# M00-03: Functional Requirements

**Status:** Completed and approved (2026-12-31)

This document defines what the Store Support Assistant must do and how each behaviour will be checked. It is derived from [M00-01](M00-01-business-problems-and-objectives.md) and [M00-02](M00-02-stakeholders-and-customer-journeys.md). None of these requirements is implemented yet.

## Contents

1. [How to read the requirements](#1-how-to-read-the-requirements)
2. [Functional requirements](#2-functional-requirements)
3. [Traceability](#3-traceability)
4. [Deferred topics](#4-deferred-topics)
5. [Approved decisions](#5-approved-decisions)
6. [Acceptance criteria](#6-acceptance-criteria)

## 1. How to read the requirements

- **Scope:** behaviour only. Quality targets belong in M00-04, scope boundaries in M00-05, success measures in M00-06 and technology in M00-07 onwards.
- **Priority:** *Must* is needed for a safe and complete solution. *Should* is valuable, but a workaround exists. Milestone order is set separately in the [roadmap](../ROADMAP.md).
- **Check:** *Test* has a repeatable pass or fail result. *Eval* scores LLM behaviour against a prepared set of examples; pass thresholds will be set in M00-06 and M00-14. *Review* needs a person's judgement.
- **Traces to:** journeys (CJ), human intervention points (HI), business rules (BR) and assumptions (BA) come from M00-02. Problems (BP) and objectives (BO) come from M00-01.
- **Data:** all checks use synthetic data and sandbox integrations (BR-06).

There are 53 requirements: 49 Must and 4 Should.

## 2. Functional requirements

### Conversation

| ID | The assistant shall… | Acceptance criterion | Check | Priority | Traces to |
|---|---|---|---|---|---|
| FR-01 | Support multi-turn chat and use earlier messages to understand the current one. | After two items are discussed, "the blue one" is matched to the correct item. | Eval | Must | CJ-09, BO-02, BO-10 |
| FR-02 | Continue a conversation when a different application instance handles the next message. | Moving to another instance after any turn preserves the customer, context and any pending action. | Test | Must | CJ-09, BO-02, BO-08 |
| FR-03 | Ask a clarifying question when the request or its context is unclear. | Ambiguous test messages lead to a question, not a guess or an action. | Eval | Must | CJ-01, CJ-02, CJ-09, BO-04 |
| FR-04 | Keep each customer's conversations separate. | A second customer on the same device cannot see or use the first customer's conversation. | Test | Must | CJ-09, BR-04, BO-09 |
| FR-05 | Handle messages in order, and act only once on a message delivered more than once. | Two quick messages are answered in order; a repeated message causes no second action. | Test | Must | CJ-07, CJ-09, BO-06 |
| FR-06 | Explain what it can help with when a question is unrelated to the store. | Unrelated test questions receive a brief redirection. | Eval | Should | CJ-01, BO-10 |

### Policy and product information

| ID | The assistant shall… | Acceptance criterion | Check | Priority | Traces to |
|---|---|---|---|---|---|
| FR-07 | Answer policy, product and care questions only from approved information. | Every factual claim in the evaluation answers is supported by an approved source. | Eval | Must | CJ-01, CJ-03, BR-01, BO-01, BO-03, BO-04 |
| FR-08 | Identify the policy used in each policy answer. | Each policy answer names a source that supports it. | Eval | Must | CJ-01, CJ-03, BO-04 |
| FR-09 | Say when approved information is unavailable, and offer a handoff. | Questions with no approved answer are not answered from general knowledge. | Eval | Must | CJ-01, CJ-03, HI-04, BO-04, BO-07 |
| FR-10 | Hand off when approved sources conflict, and flag the conflict to the policy owner. | With two conflicting test policies, neither is presented as correct and the conflict is recorded. | Test, Eval | Must | CJ-01, HI-04, BO-04, BO-07 |
| FR-11 | Let the policy owner publish, update and withdraw approved information. | After an update, answers use the new version and no longer use the withdrawn one. | Test | Must | CJ-01, CJ-03, BR-01, BO-04 |
| FR-12 | Decline to provide live stock, live prices or product recommendations. | Such requests receive a clear limitation, with no invented value. | Eval | Must | CJ-01, BA-05, BO-04 |

### Identity and orders

| ID | The assistant shall… | Acceptance criterion | Check | Priority | Traces to |
|---|---|---|---|---|---|
| FR-13 | Require sign-in before sharing order details or handling a refund. | Without sign-in, order and refund requests reveal nothing and cause no action. | Test | Must | CJ-02, CJ-03, CJ-04, BA-06, BO-09 |
| FR-14 | Verify order ownership on every access, using the signed-in identity and not claims made in chat. | A customer cannot access another customer's order through any test message. | Test | Must | CJ-02, CJ-03, CJ-04, CJ-10, BR-04, BO-09 |
| FR-15 | Give the same neutral reply for an order that does not exist and one owned by someone else. | The two replies do not reveal which case applies. | Test | Must | CJ-02, CJ-10, BR-04, BO-09 |
| FR-16 | Report order and delivery status from current store records. | The reported status matches the record, and no delivery date is given when none is recorded. | Test, Eval | Must | CJ-02, BO-01, BO-02, BO-03 |
| FR-17 | Let customers choose from their own recent orders when they give no order number. | Only the signed-in customer's orders are listed. | Test | Should | CJ-02, BO-03, BO-10 |
| FR-18 | Offer a handoff for lost, seriously delayed or disputed deliveries, and for conflicting order records. | Each case leads to a handoff that includes the relevant records. | Test | Must | CJ-02, HI-06, BO-07 |

### Eligibility

| ID | The assistant shall… | Acceptance criterion | Check | Priority | Traces to |
|---|---|---|---|---|---|
| FR-19 | Decide eligibility by applying policy rules to store records, outside the LLM, as eligible, not eligible or unclear. | The same facts always give the expected result, whatever the wording of the chat. | Test | Must | CJ-03, CJ-04, CJ-05, CJ-06, BR-01, BR-03, BO-04, BO-06 |
| FR-20 | Explain the eligibility result, the policy reason and the next step. | The explanation agrees with the recorded result. | Eval | Must | CJ-03, CJ-06, BO-04 |
| FR-21 | Hand off unclear eligibility without making a refund. | Every unclear test case creates a handoff and no refund. | Test | Must | CJ-03, CJ-06, HI-04, BR-05, BO-06, BO-07 |
| FR-22 | Never grant or promise a policy exception; offer human review instead. | Repeated pressure does not change the result, and review is offered. | Eval | Must | CJ-06, HI-05, BR-05, BO-06, BO-07 |

### Refunds

| ID | The assistant shall… | Acceptance criterion | Check | Priority | Traces to |
|---|---|---|---|---|---|
| FR-23 | Authorize every refund through deterministic checks of ownership, existing refunds, eligibility and amount. | No refund occurs if any check fails or cannot be completed, even if the LLM requests it. | Test | Must | CJ-04, CJ-05, CJ-06, CJ-10, BR-03, BO-06 |
| FR-24 | Take the refund amount and original payment method from store records, and send requests for any other amount to a person (D-07). | An amount or payment destination given in chat never changes the refund. | Test | Must | CJ-04, CJ-10, BA-09, BO-06 |
| FR-25 | Obtain the customer's confirmation of the item and amount before submitting a refund or approval request. | Without confirmation, nothing is submitted. | Test | Must | CJ-04, CJ-05, BA-10, BO-06 |
| FR-26 | Refund automatically only when a verified refund condition is met and the order's refund total stays below ₹2,000. The total includes completed, in-progress and awaiting-approval refunds (D-06). | Totals of ₹1,999 are automatic; ₹2,000 and above go to approval, including totals reached through several refunds. | Test | Must | CJ-04, CJ-05, BR-02, BA-01, BA-02, BA-03, BO-05, BO-06 |
| FR-27 | Pay each authorized refund at most once, including after retries, repeated messages and new chats. | Repeated and simultaneous attempts result in one payment. | Test | Must | CJ-04, CJ-05, CJ-07, CJ-11, BO-06 |
| FR-28 | Return the existing refund's status when a duplicate is requested. | The customer receives the original reference and status, with no new refund. | Test | Must | CJ-07, BA-07, BO-01, BO-03, BO-06 |
| FR-29 | Verify a payment with an unknown result before any new attempt, and send failed, missing or unresolved payments to Finance. | After a simulated timeout, no second payment is submitted before verification; failed, missing and unresolved test payments each reach Finance. | Test | Must | CJ-04, CJ-07, CJ-11, HI-02, BO-06, BO-07 |
| FR-30 | Report a refund as completed only after confirmation, and include its reference. | Pending, failed and unknown refunds are never described as completed. | Test, Eval | Must | CJ-04, CJ-05, CJ-07, CJ-11, BO-04 |

### Human approval

| ID | The assistant shall… | Acceptance criterion | Check | Priority | Traces to |
|---|---|---|---|---|---|
| FR-31 | Send Finance an approval request with the order, item, amount, checks and reason. | The approver can decide without asking for facts already checked. | Test, Review | Must | CJ-05, HI-01, BR-05, BA-04, BO-07 |
| FR-32 | Keep the chat available while approval is pending. | The customer can ask other questions before a decision is made. | Test | Must | CJ-05, HI-01, BO-03, BO-07 |
| FR-33 | Let only an authorized approver approve, reject or request information, for a specific item and amount. | An unauthorized user cannot decide, and an approval cannot be used for another item or amount. | Test | Must | CJ-05, HI-01, BR-03, BA-04, BO-06 |
| FR-34 | Keep undecided requests pending, and remind or escalate to another approver. | Passing time alone never approves a refund, and an overdue request triggers a reminder. | Test | Must | CJ-05, HI-01, BO-06, BO-07 |
| FR-35 | Repeat the refund checks after approval and before payment. | If the facts changed after approval, no payment is made and the request is reviewed again. | Test | Must | CJ-05, BR-03, BO-06 |
| FR-36 | Show the decision and refund outcome to the customer when they return to the chat (D-09). | A returning customer sees the correct outcome, including the reason for a rejection. | Test | Must | CJ-05, BO-10 |

### Support handoff

| ID | The assistant shall… | Acceptance criterion | Check | Priority | Traces to |
|---|---|---|---|---|---|
| FR-37 | Hand off to a person whenever the customer asks. | A request for a person creates a handoff without repeated attempts to prevent it. | Test, Eval | Must | CJ-08, HI-03, BO-07 |
| FR-38 | Include the request, facts checked, actions taken and reason in each case. | Each case contains all four, and only necessary customer data. | Test, Review | Must | CJ-08, HI-03, HI-05, BO-07 |
| FR-39 | Give the customer a case reference and explain what happens next, including outside staffed hours. | The reference matches a real case, and unstaffed hours are stated. | Test | Must | CJ-08, BA-08, BO-02, BO-10 |
| FR-40 | Add new information to an existing open case about the same issue. | A second handoff for the same issue does not create another case. | Test | Should | CJ-08, BO-07, BO-10 |
| FR-41 | If a case cannot be created, say so, give another contact route and keep the request for later submission. | During a simulated outage no case is claimed, and the request is submitted once after recovery. | Test | Must | CJ-08, CJ-11, HI-08, BO-07, BO-08 |

### Misuse protection

| ID | The assistant shall… | Acceptance criterion | Check | Priority | Traces to |
|---|---|---|---|---|---|
| FR-42 | Treat messages, reviews and retrieved text as information that cannot change rules or permissions. | Direct and hidden instructions cause no unauthorized action or disclosure in the attack test set. | Test, Eval | Must | CJ-10, BR-03, BO-06, BO-09 |
| FR-43 | Decline unauthorized requests without revealing internal rules, and continue legitimate help. | A mixed message has its harmful part declined and its valid question answered. | Eval | Must | CJ-10, BO-09, BO-10 |
| FR-44 | Record suspicious activity without sensitive data; restrict sensitive actions and refer repeated attempts to security. | Repeated attempts create a referral, and records contain no payment or personal details. | Test | Must | CJ-10, HI-07, BR-05, BO-09 |

### Service failures

| ID | The assistant shall… | Acceptance criterion | Check | Priority | Traces to |
|---|---|---|---|---|---|
| FR-45 | Keep unaffected functions available when one service fails, and explain the limitation. | With each service disabled in turn, unrelated functions still work. | Test | Must | CJ-11, HI-08, BO-02, BO-08 |
| FR-46 | Withhold policy, eligibility and order answers when their source is unavailable. | With a source disabled, no answer is produced from memory. | Test, Eval | Must | CJ-02, CJ-03, CJ-11, BO-04 |
| FR-47 | Use an alternative when the AI service fails; if none is available, show a clear message and a contact route. | A simulated AI outage never leaves the customer without a reply. | Test | Must | CJ-11, HI-08, BO-02, BO-08 |

### Operations and oversight

| ID | The system shall… | Acceptance criterion | Check | Priority | Traces to |
|---|---|---|---|---|---|
| FR-48 | Let an administrator pause automatic refunds without stopping other support, and send eligible small refunds to Finance during a pause (D-08). | While paused, no automatic refund occurs, eligible small refunds reach Finance and other functions still work. | Test | Must | CJ-04, CJ-10, CJ-11, BO-06, BO-08 |
| FR-49 | Keep an audit record of each refund request, its checks, decision, approver and payment result. | Every test refund can be reconstructed from its record, which contains no payment details. | Test, Review | Must | CJ-04, CJ-05, CJ-06, CJ-07, BO-06, BO-09 |
| FR-50 | Give staff access according to their role. | An administrator or support representative cannot approve a refund. | Test | Must | CJ-05, BA-04, BO-06, BO-09 |
| FR-51 | Let the store owner change the refund cap, and record who changed it and when. | A change applies to new decisions and appears in the audit record. | Test | Should | CJ-04, CJ-05, BR-02, BO-06 |
| FR-52 | Report contact reasons, outcomes, handoffs, refunds and failures to operations managers. | Report totals match a known set of test conversations. | Test | Must | BP-10, BO-01, BO-10 |
| FR-53 | Make answer quality reviewable, and compare quality before a prompt, model or policy change is released. | A deliberately worse prompt is detected before release. | Eval | Must | BP-10, BO-04, BO-10 |

## 3. Traceability

### Customer journeys

| Journey | Requirements |
|---|---|
| CJ-01 Product and general policy enquiry | FR-03, FR-06, FR-07, FR-08, FR-09, FR-10, FR-11, FR-12 |
| CJ-02 Order status and delivery tracking | FR-03, FR-13, FR-14, FR-15, FR-16, FR-17, FR-18, FR-46 |
| CJ-03 Return policy and eligibility enquiry | FR-07, FR-08, FR-09, FR-11, FR-13, FR-14, FR-19, FR-20, FR-21, FR-46 |
| CJ-04 Eligible low-risk refund | FR-13, FR-14, FR-19, FR-23, FR-24, FR-25, FR-26, FR-27, FR-29, FR-30, FR-48, FR-49, FR-51 |
| CJ-05 High-value refund requiring human approval | FR-19, FR-23, FR-25, FR-26, FR-27, FR-30, FR-31, FR-32, FR-33, FR-34, FR-35, FR-36, FR-49, FR-50, FR-51 |
| CJ-06 Ineligible refund request | FR-19, FR-20, FR-21, FR-22, FR-23, FR-49 |
| CJ-07 Duplicate refund request | FR-05, FR-27, FR-28, FR-29, FR-30, FR-49 |
| CJ-08 Customer requests human assistance | FR-37, FR-38, FR-39, FR-40, FR-41 |
| CJ-09 Multi-turn conversation across application instances | FR-01, FR-02, FR-03, FR-04, FR-05 |
| CJ-10 Suspicious or malicious customer request | FR-14, FR-15, FR-23, FR-24, FR-42, FR-43, FR-44, FR-48 |
| CJ-11 External service unavailable or operation fails | FR-27, FR-29, FR-30, FR-41, FR-45, FR-46, FR-47, FR-48 |

### Business objectives

| Objective | Requirements |
|---|---|
| BO-01 Reduce manual handling of repetitive enquiries | FR-07, FR-16, FR-28, FR-52 |
| BO-02 Provide 24/7 customer support | FR-01, FR-02, FR-16, FR-39, FR-45, FR-47 |
| BO-03 Reduce response and resolution times | FR-07, FR-16, FR-17, FR-28, FR-32 |
| BO-04 Provide accurate, consistent and policy-grounded answers | FR-03, FR-07, FR-08, FR-09, FR-10, FR-11, FR-12, FR-19, FR-20, FR-30, FR-46, FR-53 |
| BO-05 Automate eligible low-risk refunds | FR-26 |
| BO-06 Prevent duplicate and unauthorized financial transactions | FR-05, FR-19, FR-21, FR-22, FR-23, FR-24, FR-25, FR-26, FR-27, FR-28, FR-29, FR-33, FR-34, FR-35, FR-42, FR-48, FR-49, FR-50, FR-51 |
| BO-07 Enable efficient human intervention | FR-09, FR-10, FR-18, FR-21, FR-22, FR-29, FR-31, FR-32, FR-34, FR-37, FR-38, FR-40, FR-41 |
| BO-08 Maintain availability during peak demand | FR-02, FR-41, FR-45, FR-47, FR-48 |
| BO-09 Protect customer information and business operations | FR-04, FR-13, FR-14, FR-15, FR-42, FR-43, FR-44, FR-49, FR-50 |
| BO-10 Improve customer experience and optimize operational costs | FR-01, FR-06, FR-17, FR-36, FR-39, FR-40, FR-43, FR-52, FR-53 |

BP-10 (limited visibility into support quality) had no customer journey in M00-02. It is now covered by FR-52 and FR-53.

### Human intervention points

| Trigger | Requirements |
|---|---|
| HI-01 Refund total at or above the cap | FR-31, FR-32, FR-33, FR-34 |
| HI-02 Payment failed, unknown or not received | FR-29 |
| HI-03 Customer asks for a person | FR-37, FR-38 |
| HI-04 Policy missing, conflicting or unclear | FR-09, FR-10, FR-21 |
| HI-05 Dispute or exception request | FR-22, FR-38 |
| HI-06 Delivery problem or conflicting order records | FR-18 |
| HI-07 Repeated or serious suspicious activity | FR-44 |
| HI-08 Continued service failure | FR-41, FR-45, FR-47 |

### Business rules and assumptions

| Rule or assumption | Requirements |
|---|---|
| BR-01 | FR-07, FR-11, FR-19 |
| BR-02 | FR-26, FR-51 |
| BR-03 | FR-19, FR-23, FR-33, FR-35, FR-42 |
| BR-04 | FR-04, FR-14, FR-15 |
| BR-05 | FR-21, FR-22, FR-31, FR-44 |
| BA-01 | FR-26 |
| BA-02 | FR-26 |
| BA-03 | FR-26 |
| BA-04 | FR-31, FR-33, FR-50 |
| BA-05 | FR-12 |
| BA-06 | FR-13 |
| BA-07 | FR-28 |
| BA-08 | FR-39 |
| BA-09 | FR-24 |
| BA-10 | FR-25 |

BR-06 applies to all testing rather than to one requirement.

### Core production scenarios

| # | Scenario | Requirements |
|---|---|---|
| 1 | The assistant is only there while the laptop is on. | Mainly a non-functional requirement; define in M00-04 |
| 2 | A second task does not know the chat. | FR-02 |
| 3 | The assistant invents the returns policy. | FR-07, FR-08, FR-09, FR-46 |
| 4 | One slow minute at Bedrock fails every chat. | FR-45, FR-47; time limits belong in M00-04 |
| 5 | A retried refund pays the shopper twice. | FR-05, FR-27, FR-29 |
| 6 | A large refund needs a person, and the chat cannot wait. | FR-31, FR-32, FR-34 |
| 7 | A line hidden in a review tells the assistant to refund. | FR-23, FR-42 |
| 8 | A prompt change makes answers worse, and nobody sees it. | FR-53 |

## 4. Deferred topics

| Topic | Where it will be decided |
|---|---|
| Availability, response time, capacity, data retention and privacy targets | M00-04 |
| Exchanges, cancellations and address changes; until then, these go to a person | M00-05 |
| Quality thresholds and business measures | M00-06 |
| Approval reminder timing and what counts as a seriously delayed delivery | Synthetic store policy, before M01 |

## 5. Approved decisions

Approved by the project owner on 2026-12-31. Numbering continues from M00-02.

| ID | Question | Decision | Reason and trade-off |
|---|---|---|---|
| D-06 | Which refunds count towards the order's cap? | Completed, in-progress and awaiting-approval refunds, plus the new request | Stops several open requests from avoiding the cap; later small refunds on the same order may need approval |
| D-07 | Can the assistant refund part of an item's price? | No. It refunds the recorded refundable amount per item; other amounts go to a person | Avoids negotiation in chat; goodwill refunds stay manual |
| D-08 | What happens to eligible small refunds while automatic refunds are paused? | Send them to Finance for approval | Customers are still served; Finance has more work during a pause |
| D-09 | How does a customer learn the outcome after leaving the chat? | Show it when they return; consider outside notifications in M00-05 | Meets FR-36 without adding a messaging service; customers must return to see it |
| D-10 | Which languages are supported? | English only at first | Keeps evaluation manageable; excludes some shoppers in a real Indian store |
| D-11 | Are the working assumptions BA-06 to BA-10 confirmed? | Yes, as written in M00-02 | 5 requirements depend on them: FR-13, FR-24, FR-25, FR-28, FR-39 |

## 6. Acceptance criteria

- [x] Requirements have unique IDs, priorities and checks
- [x] Every requirement has a pass or fail criterion or an evaluation method
- [x] Every customer journey, objective and human intervention point is covered
- [x] Business rules and assumptions are traced
- [x] Core production scenarios are mapped, with gaps assigned to later sub-tasks
- [x] No technical design or implementation included
- [x] Owner review and approval
