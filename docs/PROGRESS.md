# Progress

**Last updated:** 2027-01-01

| | |
|---|---|
| Current milestone | M00: Project Foundation |
| Current sub-task | None active; M00-15 is awaiting approval to start |
| Next recommended task | M00-15: Local development environment (not started; needs approval) |

## Handover note

- **Works:** documentation only; there is no application code yet. Changes to `main` go through a [pull request and the owner's LGTM](DEVELOPMENT.md#4-branches-and-pull-requests).
- **Unfinished:** M00-15 to M00-17.
- **Next step:** M00-15, once the owner approves the start.
- **Blockers:** none for local development. Real LLM calls and cloud resources need an approved budget (D-18).

## Completed tasks

| ID | Task | Status | Approved |
|---|---|---|---|
| M00-00 | [Initialize repository and basic documentation](milestones/M00-00-repository-initialization.md) | Completed | 2026-12-30 |
| M00-01 | [Business problems and objectives](milestones/M00-01-business-problems-and-objectives.md) | Completed | 2026-12-30 |
| M00-02 | [Stakeholders and customer journeys](milestones/M00-02-stakeholders-and-customer-journeys.md) | Completed | 2026-12-31 |
| M00-03 | [Functional requirements](milestones/M00-03-functional-requirements.md) | Completed | 2026-12-31 |
| M00-04 | [Non-functional requirements](milestones/M00-04-non-functional-requirements.md) | Completed | 2026-12-31 |
| M00-05 | [Project scope and boundaries](milestones/M00-05-project-scope-and-boundaries.md) | Completed | 2026-12-31 |
| M00-06 | [Success metrics](milestones/M00-06-success-metrics.md) | Completed | 2026-12-31 |
| M00-07 | [Technology stack](milestones/M00-07-technology-stack.md) | Completed | 2026-12-31 |
| M00-08 | [Initial system architecture](ARCHITECTURE.md#2-initial-architecture-m00-08) | Completed | 2026-12-31 |
| M00-09 | [Target production architecture](ARCHITECTURE.md#3-target-production-architecture-m00-09) | Completed | 2026-12-31 |
| M00-10 | [Implementation roadmap review](ROADMAP.md#sequence-review-m00-10) | Completed | 2026-12-31 |
| M00-11 | [Repository structure](DEVELOPMENT.md#1-repository-structure-m00-11) | Completed | 2026-12-31 |
| M00-12 | [AI-native development workflow](../AGENTS.md) | Completed | 2026-12-31 |
| M00-13 | [Engineering standards](DEVELOPMENT.md#2-engineering-standards-m00-13) | Completed | 2026-12-31 |
| M00-14 | [Testing and evaluation strategy](DEVELOPMENT.md#3-testing-and-evaluation-m00-14) | Completed | 2026-12-31 |

## Pending tasks

| ID | Status |
|---|---|
| M00-15 to M00-17 | Pending |
| M01 to M11 | Pending |

Task names are listed in the [roadmap](ROADMAP.md).

## Decisions requiring approval

| Decision | Status |
|---|---|
| Start M00-15 | Open |
| Set a budget for paid cloud and LLM use (D-18) | Pending; no spending without explicit approval |
| Validate the customer refund limit (D-21) | Provisional value in use until validated |
| Choose LiteLLM library or gateway (D-25) | Deferred to M05 |
| Compare ECS with Lambda for the worker (D-30) | Deferred to M07 |

## Resolved decisions

| Decision | Outcome |
|---|---|
| Approve M00-00 and M00-01 | Approved |
| Approve M00-02 | Approved |
| Approve M00-03 | Approved |
| Approve M00-04 to M00-07 | Approved |
| Start M00-08 to M00-14 | Approved |
| Approve M00-08 to M00-14 | Approved |
| [Architecture decisions](ARCHITECTURE.md#5-approved-decisions) D-27 to D-31 | Accepted with refinements; D-30 is revisited in M07 |
| [M00-07 decisions](milestones/M00-07-technology-stack.md#6-decisions) D-23 to D-26 | Accepted; D-24 covers model fallback only, D-25 final choice in M05 |
| [M00-05 decisions](milestones/M00-05-project-scope-and-boundaries.md#7-decisions) D-21 and D-22 | Accepted; D-21 value provisional and configurable |
| [M00-04 details](milestones/M00-04-non-functional-requirements.md#8-decisions) D-19 and D-20 | Accepted |
| [M00-04 decisions](milestones/M00-04-non-functional-requirements.md#8-decisions) D-12 to D-17 | Accepted; numerical targets provisional until M00-06 |
| [M00-03 decisions](milestones/M00-03-functional-requirements.md#5-approved-decisions) D-06 to D-11 | Approved as recommended |
| [M00-02 business decisions](milestones/M00-02-stakeholders-and-customer-journeys.md#8-approved-decisions) D-01 to D-05 | Approved as recommended |
| Use GitHub Flow, with `main` protected by a ruleset | Approved; ruleset active since 2027-01-01 |
| Publish the [public GitHub repository](https://github.com/santoshsan3685/agentic-rag-store-support) | Completed and verified |
| Select a software license | MIT, selected by the owner |
