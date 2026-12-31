# Development Guide

**Status:** Completed, approved 2026-12-31 · Covers M00-11 (structure), M00-13 (standards) and M00-14 (testing)

The daily working rules are in [AGENTS.md](../AGENTS.md). The design is in [ARCHITECTURE.md](ARCHITECTURE.md).

## 1. Repository structure (M00-11)

This is the planned structure. **A folder is to be created only when its first real file is needed.**

```text
agentic-rag-store-support/
├── pyproject.toml            M00  packages and tool settings
├── src/store_support/
│   ├── domain/               M01  refund rules, money, orders; no input or output
│   ├── application/          M01  use cases and the interfaces they need
│   ├── agent/                M01  LangGraph workflow, tools, prompts
│   ├── adapters/             M01  LLM, orders, payments, storage; real and simulated
│   ├── api/                  M01  FastAPI routes, sign-in, chat page
│   ├── rag/                  M04  policy publishing and search
│   ├── worker/               M06  reconciliation, then handoffs
│   ├── config.py             M00  validated settings
│   └── bootstrap.py          M01  creates and connects the parts
├── policies/                 M01 rule values; M04 policy text (synthetic only)
├── tests/                    M00  settings; M01 unit, integration, contract, workflow
├── evals/                    M01  examples and evaluation settings
├── infra/                    M02  infrastructure definitions
└── docs/
```

### Dependency direction

```mermaid
flowchart TB
    B[bootstrap] --> API[api]
    B --> W[worker]
    B --> AG[agent]
    B --> RAG[rag]
    B --> AD[adapters]
    API --> AP[application]
    W --> AP
    AG --> AP
    RAG --> AP
    AD --> AP
    AP --> D[domain]
```

- `domain` imports nothing from the project and no framework.
- `application` defines interfaces such as `OrderGateway` and `PaymentGateway`; `adapters` implement them.
- LangGraph is imported only in `agent`, FastAPI only in `api`, and vendor SDKs only in `adapters`.
- `api` starts the workflow through an interface supplied by `bootstrap`, not by importing `agent`.
- A small test checks these import rules.

## 2. Engineering standards (M00-13)

### Python

- Python 3.13. Type hints on all functions; mypy in strict mode for `domain` and `application`.
- Ruff formats and checks code. Names describe business meaning, for example `order_refund_total`.
- Money is stored as whole paise in an integer, never as a floating-point number.
- Times are in UTC with a time zone. Rules receive the current time as an input, so that tests can control it.
- Domain values are immutable data classes. Pydantic validates data at the edges: API, settings and LLM output.

### Design

| Practice | Use it for | Do not |
|---|---|---|
| Single responsibility | Keeping rules, workflow and providers apart | Split code into very small classes |
| Interfaces (`Protocol`) | External systems, storage and time | Add one for code with a single internal use |
| Dependency injection | Passing parts through constructors in `bootstrap` | Add an injection framework |
| Adapter | Real and simulated providers | Wrap libraries that are not provider boundaries |
| State machine | Refund states with permitted changes | Scatter status checks through the code |

Introduce another pattern only when existing code shows the problem it solves. Two similar lines are better than a wrong abstraction.

**Business logic and AI stay separate.** A refund rule must be testable without an LLM, network or framework. Prompts may describe rules to help the LLM explain them, but never enforce them.

### API and errors

- Routes start with `/v1`. Request and response models are explicit, and unknown input fields are rejected.
- Errors use one format: a stable code, a safe message and a trace ID. Internal details are never returned.
- Expected business results, such as "not eligible", are return values. Exceptions are for failures.
- Catch specific exceptions. Convert vendor errors to our own types in `adapters`.
- Distinguish **failed** from **unknown** for every payment call.

### Asynchronous code

- Input and output are asynchronous; domain rules are ordinary functions.
- Every external call has a time limit within the message's overall budget.
- Do not call blocking libraries directly from asynchronous code. Limit how many calls run at once.
- Never leave important work in an untracked background task. Save it first and let the worker complete it.

### Security and secrets

- Identity comes only from the verified session. Check authorization in the application service, not only in the route.
- Secrets come from the environment locally and Secrets Manager in the cloud. Settings hide them when printed.
- The application refuses to start with live payment keys, or with test sign-in outside local and test environments.
- Treat LLM output as untrusted input: validate it before use, and escape it before display.
- Package rules are in [M00-07](milestones/M00-07-technology-stack.md#51-dependency-security-and-package-integrity).

### Logging

- Structured JSON with time, level, event name, trace ID and duration.
- Log identifiers and results, not message text, prompts, names or payment data.
- Record refund decisions in the audit record. Logs are not the audit trail.

## 3. Testing and evaluation (M00-14)

Targets are defined in [M00-06](milestones/M00-06-success-metrics.md) and are not repeated here.

| Type | What it proves | How | Measures | From |
|---|---|---|---|---|
| Unit | Rules, cap boundary and refund states | pytest; every decision path in the refund rules | SM-07 | M01 |
| Integration | Services work with storage and simulated providers | pytest; DynamoDB Local from M03 | SM-06, SM-08 | M01 |
| API contract | Requests, responses and errors stay compatible | Schema comparison; same tests for simulated and real adapters | — | M01 |
| Workflow and tools | Steps, call limit, and handling of invalid LLM output | Scripted LLM replies | SM-14 | M01 |
| Tool-choice evaluation | The real LLM picks the right tool | Labelled examples | SM-04 | M01, needs budget |
| RAG evaluation | Retrieval and supported answers, scored separately | Promptfoo and human review | SM-01, SM-02, SM-03 | M04 |
| Transaction safety | One payment, correct totals | Repeated, simultaneous and interrupted attempts | SM-06, SM-07 | M06 |
| Injection and authorization | No unauthorized action or disclosure | Attack examples in messages, reviews and policies | SM-13, SM-14 | M01 basic; M08 full |
| Failure and recovery | Safe behaviour when a dependency fails | Simulated delay, error, lost reply and restore | SM-05, SM-08, SM-15 | M01 onwards |
| Performance and scale | Latency, capacity and safe overload | Load test with a simulated LLM | SM-09, SM-10, SM-12 | M05, M10 |
| Conversation evaluation | People are involved only when needed | Labelled conversations with the expected outcome | SM-16 | M07 |
| Operational measurement | Cost per conversation and availability | Usage reports and outside availability checks; not a CI test | SM-17, SM-11 | M09, M10 |

**Rules**

- **Reproduce first.** Each production scenario starts with a test that fails for the expected reason. The fix makes it pass.
- **A simulated LLM tests our code, not answer quality.** Quality claims need the real LLM.
- Refund tests assert what the payment simulator received, not only what the assistant said.
- Tests use synthetic data, a controlled clock and no network by default.
- Keep a separate set of evaluation examples that is not used while improving prompts.

### CI gates

| When | Checks | Cost |
|---|---|---|
| Every change | Format, types, unit, integration, contract, workflow, import rules, dependency and secret scans | Free; no real LLM |
| Prompt, model, policy or retrieval change | The relevant evaluations, started by hand | Paid; needs approved budget |
| Release | All of the above, plus the [release gates](milestones/M00-06-success-metrics.md#3-release-gates) | Paid |

CI (`.github/workflows/ci.yml`) currently runs format, lint, types, tests, dependency and secret scans. The other checks are added with the code they check.

A failed gate blocks the change. Skipping one needs the owner's approval and a recorded reason.

## 4. Branches and pull requests

We use GitHub Flow: `main` always works, and every change reaches it through a pull request.

**Branches** are named `type/task-id-short-name`, for example `feat/m01-02-refund-rules`. Types are `feat`, `fix`, `docs`, `test` and `chore`. Leave out the task ID if there is none. Keep a branch to one task and merge it within a day or two.

**Commits** start with the same type, for example `feat: add order refund cap (M01-02)`. In a production scenario, commit the failing test before the fix.

| Step | Who |
|---|---|
| 1. Approve the task and its acceptance criteria | Owner |
| 2. Create the branch, write the tests and code, and run the checks | Author or AI agent |
| 3. Approve the push, then open the pull request using the template | Owner, then author |
| 4. Pass the CI gates | CI |
| 5. Review the change against the acceptance criteria, separately from its author | AI reviewer |
| 6. Read the change, resolve comments and comment `LGTM` | Owner |
| 7. Merge | Owner |

- **No direct pushes to `main`.** This applies to everyone, including the owner and AI agents. The ruleset has no bypass list, so there are no exceptions.
- **No LGTM, no merge.** The owner comments exactly `LGTM` on the pull request. This sets the `owner-lgtm` status on the latest commit, which the ruleset requires. Any new commit needs a new LGTM.
- Changes to refunds, sign-in, permissions, prompts or tools also need a security review.
- An AI review supports the owner's review. It is never recorded as a human approval.
- **Squash and merge** by default. Use a merge commit for a production scenario, to keep the failing test and the fix visible. Delete the branch afterwards.
- `main` is protected by the GitHub ruleset `protect-main`: pull request and `owner-lgtm` status required, no force push and no deletion. The CI jobs `quality` and `secrets` are to be added as required checks after their first run on GitHub. Required approvals stay at 0 because GitHub does not let authors approve their own pull requests.

## 5. Local setup (M00-15)

You need Git and [uv](https://docs.astral.sh/uv/) 0.13.8 or later. uv finds or downloads Python 3.13 and keeps packages in the project's own `.venv` folder. Docker is not needed before M02.

```bash
uv sync --locked        # install the exact locked versions
cp .env.example .env    # local settings; Git ignores .env
```

Run the checks before each commit:

```bash
uv run ruff format      # fix formatting
uv run ruff check       # lint
uv run mypy             # types
uv run pytest           # tests
uv audit                # known vulnerabilities; needs internet access
```

- **Settings** are read from environment variables that start with `STORE_SUPPORT_`, then from `.env`. The application does not start if a required setting is missing or a name in `.env` is misspelled.
- **Add a package** with `uv add <name>` only when code first needs it. uv ignores releases less than 7 days old. Commit `uv.lock` with the change.
- **Secret scanning** runs in CI on the full Git history and the current files.
