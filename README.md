# Agentic RAG Store Support Assistant

A production-oriented customer support assistant for an online clothing store. It is designed to answer policy questions from authoritative sources, look up orders, refund eligible low-risk cases and hand everything else to a person.

> **Status: under development.** The project is in its foundation phase (M00). This repository currently contains documentation and a development environment with automated checks; none of the capabilities below are implemented yet. See [local setup](docs/DEVELOPMENT.md#5-local-setup-m00-15).

## Business problem

An online clothing store receives a high volume of repetitive enquiries about orders, delivery, returns and refunds. Handling them manually is slow, limited to staffed hours and hard to scale during sales. Automating them carelessly creates new risks: invented policies, duplicate refunds and manipulation through malicious text.

See [business problems and objectives](docs/milestones/M00-01-business-problems-and-objectives.md).

## Proposed solution

An agent that combines retrieval-augmented generation (RAG) with controlled tool use:

- **Retrieve** store policies, so answers are based on approved text.
- **Look up** order and delivery information in business systems.
- **Act** on eligible low-risk refunds, within limits enforced in code.
- **Escalate** complex or high-risk requests to human support.

## Planned capabilities

- Policy-grounded answers
- Order and delivery status lookup
- Automatic refunds below a fixed cap, protected against duplicates
- Human approval and escalation without blocking the chat
- Conversations that persist across application instances
- Continued service when an LLM provider is slow or unavailable
- Defences against prompt injection
- Quality evaluation that detects regressions before release

## Architecture objectives

| Objective | Intent |
|---|---|
| Availability | Run independently of any single machine or application instance |
| Shared state | Let any instance continue any conversation |
| Grounding | Base policy answers on retrieved, authoritative text |
| Resilience | Contain LLM provider slowdowns and failures |
| Transaction safety | Ensure a retried refund pays at most once |
| Human oversight | Route high-risk actions to a person |
| Security | Enforce limits in code, not in prompts |
| Quality | Evaluate every prompt and model change |

The [selected technology stack](docs/milestones/M00-07-technology-stack.md) is validated further in later milestones.

## Roadmap

| ID | Milestone |
|---|---|
| M00 | Project Foundation (current) |
| M01 | Initial Store Support Assistant |
| M02 | Application Availability |
| M03 | Distributed Conversation Memory |
| M04 | Policy Hallucinations and RAG |
| M05 | LLM Provider Resilience |
| M06 | Duplicate Refund Prevention |
| M07 | Human-in-the-Loop Escalation |
| M08 | Prompt Injection and Security |
| M09 | Observability and Quality Regression |
| M10 | Production Scalability Challenges |
| M11 | Final Validation and Portfolio Preparation |

Details: [system overview](docs/SYSTEM_OVERVIEW.md) · [architecture](docs/ARCHITECTURE.md) · [development guide](docs/DEVELOPMENT.md) · [roadmap](docs/ROADMAP.md) · [progress](docs/PROGRESS.md) · [project context](docs/PROJECT_CONTEXT.md)

## Learning reference and attribution

This project is inspired by the [Store support assistant scenario](https://ai-system-designer.krishnaik.in/scenarios/store-support) on AI System Designer. The business scenario, the traffic figures, the refund cap and the titles of the eight production scenarios come from that reference. The implementation and documentation in this repository are original work.

This is an independent learning project. It is not affiliated with or endorsed by AI System Designer or any vendor named here.

## License

[MIT](LICENSE)
