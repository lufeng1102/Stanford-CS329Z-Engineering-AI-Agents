# RLM Plugin Work Plan for DeepSeek Harness

Status: paper-aligned, production-oriented design proposal

Target Harness: `dsh-v0.2.0-rc.2` (`639ed015397290b3745d163aafe02ffee4aa3f84`)

Primary source: `readings/papers/01-foundations-llms/2512.24601-recursive-language-models.pdf`, especially Sections 2-4 and Appendices A-C.

## Executive Decision

The previous plugin proposal was directionally correct, but it was not fully aligned with the Recursive Language Models paper. `workflow-ptc + contextRef + agent()` implements a useful programmable long-context workflow, but it is not yet an RLM.

The plugin is RLM-aligned only when one invocation provides all three paper-level properties:

1. The complete user prompt is stored outside the root model context as a symbolic variable/handle in a live REPL.
2. The root model receives only bounded metadata and execution feedback, then repeatedly emits code that is executed in that same REPL.
3. REPL code can call `llm_query()` programmatically and, when depth permits, `rlm_query()` recursively inside loops over prompt slices. Intermediate values remain symbolic in the REPL instead of being copied into root history.

The recommended delivery is therefore:

```text
optional dsh-rlm plugin
  ├── paper-aligned persistent RLM kernel (required)
  ├── context/artifact store (required)
  ├── llm_query and rlm_query bindings (required)
  ├── hierarchical scheduler and budget account (required)
  ├── SessionEvent projection (required for Harness integration)
  └── isolated kernel provider (required for production)
```

`workflow-ptc` remains the fastest MVP path, but it must be shipped as a separate workflow baseline, not as a mode of the RLM plugin and not advertised as the paper implementation.

## 1. Paper Contract

### 1.1 Algorithmic contract

The paper's Algorithm 1 is the contract to implement:

```text
state = InitREPL(prompt=P)
state = AddFunction(state, sub_RLM_M)
history = [Metadata(state)]

while true:
    code = RootLM(history)
    state, stdout = REPL(state, code)
    history = history + code + Metadata(stdout)
    if state.Final is set:
        return state.Final
```

The following details are semantic requirements, not implementation decoration:

- `P` is not placed in the root model history. It is a REPL variable.
- The REPL is persistent for the complete RLM invocation. Variables and intermediate results survive root iterations.
- The root model can inspect bounded previews, but the full prompt remains addressable by code.
- `llm_query()` is callable from program code, including loops and comprehensions.
- `rlm_query()` creates a child RLM only when recursion depth allows it. At the maximum depth it falls back to `llm_query()`.
- A sub-call returns a value to the REPL program. It is not merely a new model-visible Agent turn.
- Final output may come from a REPL variable or a direct model response, but the harness must provide an unambiguous finalization protocol.
- Code execution feedback is appended as bounded metadata/log output. Full intermediate text must not automatically enter root history.

### 1.2 Depth semantics

Use the paper's depth vocabulary:

| Depth | Meaning |
|---|---|
| `0` | REPL and prompt externalization, but no model sub-calls |
| `1` | `llm_query()` calls are allowed; child calls are ordinary leaf LM requests |
| `2+` | `rlm_query()` can create child RLMs with lower remaining depth |

The default should be `depth=1`, matching the paper. A deployment may choose `depth=0` as a useful ablation, but it must not call that mode recursive.

### 1.3 What is not required by the paper

These are useful Harness features but are not substitutes for the RLM contract:

- `agent()` with a full tool-enabled Agent context;
- `startContinuable()` and a durable conversational child Agent;
- a file reference or session transcript preview alone;
- a fixed `parallel()` workflow that chooses all chunks before execution;
- a one-shot `run_code()` call with a large `args` object;
- compaction or summarization of the original prompt.

## 2. Audit of the Previous Proposal

### Aligned parts

- Optional plugin loading is the correct integration boundary.
- `ptc-runtime-node` contains reusable process, framed-protocol, cancellation and cleanup patterns. Its one-shot service contract and file-oriented sandbox are not the production RLM security boundary.
- `SessionEvent` should remain the durable fact source.
- A content-addressed context store is needed so long text does not enter ordinary model history.
- Explicit depth, concurrency, token, wall-clock and output budgets are necessary.
- OOLONG and OOLONG-Pairs are the right first evaluation targets because they distinguish dense and quadratic semantic work.

### Parts that were not aligned

#### A. `workflow-ptc` was treated as the RLM engine

`workflow-ptc` starts one fresh PTC process per run. It exposes `agent()`, `parallel()`, `pipeline()`, `phase()` and `log()`, but it does not retain a REPL between root model iterations. It is therefore a workflow executor, not a persistent RLM kernel.

#### B. `contextRef` was treated as enough

An opaque reference is necessary but insufficient. The model must receive a program-visible `context` object in the REPL and be able to write arbitrary code such as:

```python
for start in range(0, context.length, 500_000):
    answers.append(llm_query(context.slice(start, start + 500_000)))
```

If the host precomputes a fixed list of chunks and the model only calls `agent()` on them, the system is a workflow or map-reduce baseline, not Algorithm 1.

#### C. `agent()` was used as a replacement for `llm_query()`

Paper `llm_query()` is a direct sub-LM function returning a value to the REPL. Harness `agent()` creates a child Agent with its own session, tools, lifecycle and output policy. They are different abstractions.

The plugin must expose a lightweight `llm_query()` binding first. `agent()` can be an optional separate binding for tasks that need tools or workspace state.

#### D. Continuable subagents were conflated with recursive RLMs

`startContinuable()` is valuable for Prime Agent-style persistent Agent conversations, but an RLM child is a new kernel with its own REPL and prompt variable. The two can be integrated later, but one cannot stand in for the other.

#### E. The one-shot PTC contract was assumed to be stateful

`PtcRuntime.run()` intentionally starts a fresh process and has no cross-run state. The plugin must add a persistent kernel provider or a kernel manager above the PTC substrate. It must not silently change the existing PTC contract.

## 3. Plugin Architecture

### 3.1 Package layout

Define the capability seams before implementing the loadable consumer. A production design should not begin as one inseparable package and promise to split it later:

```text
packages/rlm/rlm/                       # RlmService, types and root state machine
packages/rlm/rlm-kernel/                # persistent-kernel service definition
packages/rlm/rlm-kernel-python/         # isolated Python provider; paper-compatible surface
packages/rlm/rlm-kernel-node/           # optional TypeScript provider
packages/rlm/rlm-context/               # context/artifact service definition
packages/rlm/rlm-context-local/         # content-addressed local provider
packages/rlm/tool-rlm/                   # model-facing run_rlm consumer
packages/rlm/tool-rlm-workflow-baseline/ # explicit non-RLM workflow baseline
packages/client/ui-rlm/                  # optional UI contribution
```

### 3.2 Cordis services

The plugin should mount these services only while the plugin is loaded:

```text
ctx.rlm                 RlmService
ctx.rlmContextStore     Context/artifact storage
ctx.rlmKernelManager    Active kernel ownership and limits
ctx.rlmKernelRuntime    Swappable persistent-kernel provider
```

The service must inject `sessions`, `llm`, `sandboxPolicy`, `sessionProjections`, `rlmContextStore` and `rlmKernelRuntime`. `subagents` and `tools` are optional companion capabilities, not requirements for paper-correct RLM execution. The kernel provider may reuse lower-level subprocess, sandbox and framed-channel code from PTC, but persistent execution must not be implemented by changing the one-shot `PtcRuntime.run()` contract. Missing required dependencies must fail plugin loading; there is no silent fallback to an unbounded or unsandboxed implementation.

### 3.3 Model-facing surface

Register one explicit tool only when the plugin is mounted:

```text
run_rlm({ prompt, context?, depth?, model?, budget? })
```

The tool creates the RLM invocation. The root model inside the kernel receives the paper-aligned RLM system prompt and bindings. Do not expose a generic `run_code` call and call it RLM; `run_code` is a separate PTC consumer.

The plugin should also contribute an RLM SDK/system-prompt section only while active. The section must explain the exact runtime contract, including the cost of `llm_query()` and the fact that printed output is truncated.

## 4. Runtime Design

### 4.1 Context store

The store preserves the complete original prompt and returns a bounded reference:

```ts
interface RlmContextRef {
  id: string
  sha256: string
  kind: 'text' | 'list' | 'record' | 'documents'
  bytes: number
  chars: number
  estimatedTokens: Record<string, number>
  encoding: 'utf-8'
}

interface RlmContextHandle {
  readonly ref: RlmContextRef
  readonly kind: RlmContextRef['kind']
  readonly length: number
  peek(start?: number, end?: number): Promise<string>
  slice(start: number, end: number): Promise<string>
  items(start: number, end: number): Promise<unknown[]>
  get(key: string): Promise<unknown>
  search(query: string, options?: SearchOptions): Promise<SearchHit[]>
  materialize(options: { maxBytes: number }): Promise<unknown>
}
```

The immutable lazy handle is bound inside the REPL as `context`. It must preserve the paper's common string, list, record and document-collection shapes without copying the complete value into root history. Every read is range-bounded, metered against the invocation budget and Unicode-safe. The store may reuse existing spill and session-reference infrastructure, but it must add content addressing, per-session authorization, range reads, encryption-at-rest policy, retention and cleanup for RLM artifacts.

### 4.2 Persistent kernel

Conceptual API:

```ts
interface RlmKernelManager {
  start(request: RlmStartRequest): Promise<RlmRun>
}

interface RlmRun {
  readonly id: string
  readonly result: Promise<RlmResult>
  dispose(): Promise<void>
}

interface RlmKernel {
  eval(program: string): Promise<RlmStepResult>
  close(): Promise<void>
}
```

The process protocol should reuse the defensive implementation patterns of `ptc-runtime-node` without inheriting its one-shot service semantics:

- managed child process and explicit ownership;
- length-framed JSON messages;
- host binding validation;
- sandbox policy and cwd resolution;
- cancellation and termination grace;
- output and message byte limits;
- `worker-exit`, `timeout`, `abort`, `protocol` and `sandbox-unavailable` failure classes.

The new kernel layer additionally owns:

- one REPL state for the full root loop;
- the `prompt`/`context` binding;
- remaining recursion depth;
- per-invocation budgets;
- child query admission and cleanup;
- finalization state;
- restart/failure policy.

The paper implementation uses a Python REPL. The reference provider should therefore expose a Python-compatible REPL surface so paper prompts and benchmark trajectories remain comparable. A Node provider is valid as a separate implementation, but its prompt profile and evaluation results must be reported separately.

### 4.3 Production isolation boundary

Model-generated programs are untrusted code. The existing PTC file policy is not a complete production boundary because direct network and subprocess operations can remain available and its limits do not form a complete process-tree CPU/RSS quota. The production kernel provider must provide:

- one security principal and isolated execution environment per invocation;
- network disabled by default and explicit egress allowlists when enabled;
- no inherited credentials or host environment variables;
- a read-only context mount and a private, quota-limited temporary directory;
- subprocess, PID, file-descriptor, disk, CPU and process-tree memory limits;
- syscall/container enforcement rather than a language-level sandbox alone;
- termination of the complete process tree on cancellation, timeout or unload;
- a hard maximum kernel lifetime independent of model instructions;
- fail-closed startup when the requested isolation cannot be established.

### 4.4 Root loop

The root loop must preserve bounded root history:

```text
create persistent REPL with prompt/context handle
history = metadata(context, limits, available bindings)

while not final and within budget:
    action = root_model(history)
    if action.type == eval:
        step = kernel.eval(action.code)
        history += bounded(action.code) + bounded(stdout metadata) + step metadata
    else:
        validate and publish the selected final result

return the selected structured final result
```

Full `context`, large query results and intermediate arrays stay in the REPL. Only bounded previews and metadata are returned to the root model. The kernel must not automatically inject complete `llm_query()` results into root history.

### 4.5 Query bindings

Required binding semantics:

```python
answer = llm_query(prompt, model=None, max_tokens=None)
child = rlm_query(context, query)
answers = await llm_query_many(prompts)
```

Implementation rules:

- `llm_query()` is a direct model request and returns a string or structured value.
- `rlm_query(context, query)` starts a child RLM invocation with its own REPL. The host, not model-written code, derives and decrements remaining depth.
- At `depth=1`, `rlm_query()` is unavailable or falls back to `llm_query()` according to the paper's prompt contract.
- Calls are allowed inside loops and can be issued concurrently.
- `llm_query_many()` and `rlm_query_many()` provide an efficient bounded fan-out surface; ordinary loop calls use the same scheduler.
- Concurrency is bounded by a host scheduler with admission control, backpressure and sibling fairness; a model-generated loop cannot create unlimited outstanding calls.
- Every call receives an independent cancellation path linked to the parent kernel.
- Query results are returned to the program, not automatically printed to the root model.
- A query result arriving after cancellation is discarded and cannot mutate REPL state.

`agent()` may be exposed as an optional `tools_agent()` binding, but it must not be used as the implementation of `llm_query()`.

### 4.6 Structured root actions and finalization

The paper reports that distinguishing a final answer from a thought with `FINAL()` and `FINAL_VAR()` is brittle. Production execution should make each root response satisfy a closed control union:

```ts
type RlmRootAction =
  | { type: 'eval'; code: string }
  | { type: 'final-text'; text: string }
  | { type: 'final-variable'; name: string }
```

The `FINAL(text)` and `FINAL_VAR(name)` syntax remains a model-profile compatibility parser, not a Python function and not the canonical host protocol. The state machine validates exactly one action per root turn, verifies that a final variable exists, rejects mixed code/final responses and forbids execution after finalization. Parser retries are bounded and charged to the same budget.

Small final values may be returned inline. Large values must be saved directly as an output artifact and exposed through an `outputArtifactRef` and optional client stream; they must not pass through the root model window or one unbounded control frame. This preserves the paper's claim that final output can exceed the root model context.

### 4.7 Hierarchical budgets and scheduling

All root and recursive calls share one host-owned `BudgetAccount`. A child receives a reservation from its parent rather than a fresh copy of deployment limits:

```text
invocation budget
  ├── input/output tokens and monetary cost
  ├── wall-clock deadline and root iterations
  ├── total and concurrent LM queries
  ├── total and concurrent kernels
  ├── context bytes read
  └── result and artifact bytes
```

Admission reserves worst-case capacity before starting a query and reconciles actual usage after settlement. Limits apply at invocation, session/user and deployment levels. Soft thresholds stop new recursion; hard thresholds cancel the complete descendant tree. Provider rate limits, queue timeouts, user-facing cost estimates and optional high-cost approval are part of the same scheduler contract.

### 4.8 Model capability and prompt profiles

The paper shows that one RLM prompt does not transfer reliably across models. Maintain a qualified profile per root model containing coding capability, context window, maximum output tokens, structured-control support, recommended chunk size and exact RLM prompt version. Root, leaf and recursive-child routes may differ. A model that has not passed the RLM qualification suite is rejected as a root model instead of being silently accepted.

## 5. Configuration

The plugin is absent from the default composition. The RLM and workflow baseline use different package names so operators and evaluation logs cannot confuse them:

```yaml
- name: '@deepseek-ai/dsh-rlm-context-local'
- name: '@deepseek-ai/dsh-rlm-kernel-python'
- name: '@deepseek-ai/dsh-rlm'
  config:
    defaultDepth: 1
    maxDepth: 3
    maxConcurrentQueries: 16
    maxTotalQueries: 4096
    maxConcurrentKernels: 8
    maxPromptChars: 100000000
    maxQueryPromptChars: 2000000
    maxKernelLifetimeMs: 900000
    maxRootIterations: 64
    maxInlineOutputBytes: 1048576
    maxArtifactBytes: 1073741824
    maxContextReadBytes: 536870912
    networkMode: disabled
    contextStoreRoot: '.dsh/rlm-artifacts'

# Optional non-RLM baseline, enabled only in evaluation profiles:
- name: '@deepseek-ai/dsh-tool-rlm-workflow-baseline'
```

Configuration meanings:

- `defaultDepth: 1` matches the paper; `maxDepth` is a hard host-side ceiling.
- Query and kernel limits are deployment ceilings; each invocation receives a smaller hierarchical budget.
- `maxKernelLifetimeMs`, `maxRootIterations` and inline/artifact output limits are hard limits, not prompt instructions.
- `maxPromptChars` limits storage/admission, while the paper-level point is that it can exceed the root model window.
- Network access is fail-closed and disabled by default.

## 6. Session and Lifecycle Integration

Do not create a second JSONL trajectory. Add merge-extensible SessionEvent types such as:

```text
rlm/start
rlm/step
rlm/query-start
rlm/query-end
rlm/artifact
rlm/end
```

Events should include invocation and attempt IDs and store hashes, lengths, budget reservations/reconciliation, prompt-profile and runtime versions, model routes, depth, usage, latency, stop reasons and artifact references. They should not store unbounded prompt text, credentials or raw query results. Every accepted start event must have exactly one terminal event, including cancellation and infrastructure failure.

The plugin lifecycle is:

```text
load plugin
  -> validate dependencies and provider capabilities
  -> register service, tool, prompt and projections

run invocation
  -> persist context artifact
  -> open kernel
  -> append rlm/start
  -> execute root loop and queries
  -> append step/query events
  -> append rlm/end
  -> close kernel and release artifacts according to retention

unload plugin
  -> reject new runs
  -> abort active kernels and child queries
  -> await process and child cleanup
  -> flush durable events
  -> unregister all contributions
```

Prime Agent-style continuable children can be integrated as an optional companion feature using `startContinuable()` and `sendMessage()`. They are not part of the minimum RLM correctness path.

### 6.1 Recovery and retry semantics

An arbitrary Python or JavaScript heap cannot be assumed serializable. The first production version therefore makes this explicit:

- SessionEvent and artifacts are durable; a live REPL heap is not.
- Kernel death terminates the current attempt with a durable failure event.
- A caller may start a new attempt from the immutable input artifact and captured configuration.
- Automatic replay is forbidden when a query or optional tool binding may have external side effects.
- Invocation ID, attempt ID and idempotency key prevent ambiguous duplicate charging and result publication.
- Later checkpoint support is limited to explicitly registered JSON-safe variables; it never claims to snapshot arbitrary runtime objects.

The trace captures the context hash, root/leaf model routes, sampling parameters, prompt-profile version, kernel/runtime version, tool schema version and budget configuration. This supports diagnosis and best-effort reproduction without claiming deterministic LLM replay.

### 6.2 Data and instruction boundaries

Context and sub-call results are untrusted data. Artifact access is authorized by session/tenant ownership, encrypted according to deployment policy and removed by an explicit retention/GC process. Raw values do not enter logs or metrics. Leaf `llm_query()` calls have no tools by default, and recursive children inherit equal or narrower authority. Instructions embedded in context cannot change sandbox, model route, budgets or tool permissions.

## 7. Evaluation Plan Aligned with the Paper

### 7.1 Required baselines

Run the same root and leaf models where possible and report cost distributions:

1. Base model with the prompt directly in context.
2. CodeAct without sub-calls.
3. CodeAct with a sub-call tool.
4. Compaction agent.
5. Context-offloading coding agent.
6. `RLM(depth=0)`.
7. `RLM(depth=1)`.
8. `RLM(depth=2)` and `RLM(depth=3)` where safe.
9. `workflow-ptc` fixed chunk fan-out as the Harness-specific non-RLM baseline.

The critical comparison is not only against the base model. It is `RLM(depth=1/2)` versus `RLM(depth=0)` and the fixed workflow baseline, because this isolates the value of symbolic recursion.

### 7.2 Tasks

Use the paper's task-complexity ladder:

| Task | Expected semantic scaling | Purpose |
|---|---:|---|
| S-NIAH | O(1) | retrieval sanity check |
| OOLONG | O(n) | dense linear aggregation |
| OOLONG-Pairs | O(n^2) | symbolic recursion stress test |
| BrowseComp-Plus | multi-hop | realistic long research |
| LongBench-v2 CodeQA | repository reasoning | code context transfer |

Add a small local smoke suite with deterministic fixtures before using expensive benchmarks.

### 7.3 Metrics

Report:

- task score: F1, accuracy or benchmark-native metric;
- maximum input size and fraction beyond root context window;
- total root iterations;
- number of `llm_query()` and `rlm_query()` calls;
- maximum and average concurrency;
- input/output tokens and estimated cost;
- p50, p90 and p95 latency and cost;
- queue time, budget-reservation failures and provider throttling;
- kernel failures, syntax failures, cancellation and timeout rate;
- process-tree leak count and cancellation completion time;
- artifact bytes and peak live kernel count;
- final-answer protocol failures;
- answer quality versus recursion depth.

Mean cost alone is insufficient. The paper reports heavy-tail trajectories, so p95 cost and latency are acceptance metrics.

### 7.4 Paper-alignment acceptance tests

The plugin is not considered RLM-complete until these tests pass:

- A prompt larger than the root model context can be admitted without copying it into root history.
- A root program can loop over arbitrary prompt ranges and issue multiple `llm_query()` calls.
- A query result can be stored and transformed in the REPL without entering root history.
- `RLM(depth=1)` permits leaf LM calls and rejects or downgrades recursive calls according to policy.
- `RLM(depth=2)` can create a child RLM with its own persistent REPL.
- A child RLM cannot exceed the parent's remaining depth or budgets.
- A child cannot increase sandbox authority, model permissions or network access.
- A cancellation terminates the root kernel and all admitted child queries.
- A kernel crash produces a durable failure event and does not leak a process.
- Root history contains bounded metadata, code and output previews rather than full prompt or query results.
- A final value larger than the inline limit is returned as an artifact without entering root history.
- Network, subprocess, CPU, memory, PID and disk limits fail closed under adversarial code.
- OOLONG-Pairs shows a measurable improvement over `depth=0` and fixed chunk fan-out on the same model/configuration.

### 7.5 Production verification matrix

Benchmark quality is necessary but not sufficient. Release verification also includes:

- protocol and malformed-frame fuzzing;
- property tests for recursive budget conservation and depth monotonicity;
- cancellation races during kernel creation, query settlement and final publication;
- forced process death and host/plugin restart;
- process-tree, file-descriptor and artifact leak checks;
- 10M and 100M character soak tests;
- recursive fan-out, provider throttling and partial-result fault injection;
- artifact authorization, encryption, retention and garbage-collection tests;
- SessionEvent schema migration and projection compatibility;
- prompt-injection cases that request credentials, tools, network or budget escalation.

## 8. Implementation Phases

### Phase 0: Contract tests and instrumentation

- Define `RlmService`, `RlmKernelRuntime`, context-store, scheduler and SessionEvent contracts.
- Build a fake kernel and deterministic context store.
- Test depth, hierarchical budget conservation, cancellation and structured root-action semantics.
- Add root-history byte accounting.

### Phase 1: Paper-aligned single-level RLM

- Implement `RlmContextStore`.
- Implement one isolated persistent Python kernel with a paper-compatible context surface.
- Implement root loop, `context`, `llm_query` and structured finalization with `FINAL` compatibility parsing.
- Keep `depth=1`; no child RLM yet.
- Compare against base, CodeAct and `workflow-ptc` fixed fan-out.

### Phase 2: Recursive RLM

- Implement `rlm_query` with child kernels.
- Add host-derived depth and hierarchical budget reservations.
- Add bounded asynchronous query execution, backpressure and fairness.
- Run OOLONG-Pairs and depth ablations.

### Phase 3: Harness production hardening

- SessionEvent persistence and trajectory projection.
- Plugin unload/reload behavior.
- Container/sandbox enforcement and process-tree cleanup tests.
- Artifact authorization, encryption, retention and spill integration.
- Retry/idempotency semantics, p95 cost controls and runaway-call circuit breakers.
- Qualified model/prompt profiles and operational dashboards.

### Phase 4: Prime Agent companion features

- Optional continuable Agent children.
- Parent-child message routing through `sendMessage()`.
- Jobs/backoff and resumable Agent workflows.
- Keep these features separate in evaluation so they are not confused with RLM recursion.

## 9. Explicit Non-goals

- Do not modify `agent-loop` to make RLM mandatory.
- Do not claim `workflow-ptc` alone is the paper RLM.
- Do not put the entire context into `workflow.args`.
- Do not implement `llm_query()` as a full tool-enabled `agent()` call.
- Do not use `tool-ralph` as a substitute for a persistent RLM kernel.
- Do not add an unbounded persistent process without hard host-side budgets and cleanup.
- Do not expose network, credentials or subprocess execution to model code by default.
- Do not claim arbitrary REPL heap recovery or deterministic LLM replay.
- Do not compare only average cost or only S-NIAH; OOLONG-Pairs is required to test symbolic recursion.

## 10. Release levels and SLOs

Use explicit maturity levels:

```text
Experimental
  -> paper semantics pass, depth=1, local trusted use

Preview
  -> isolated kernel, hierarchical budgets, durable events, p95 controls

Production
  -> depth>1, tenant isolation, failure injection, migrations and declared SLOs
```

The production SLO set includes invocation success rate, cancellation completion time, process-leak rate, p50/p95 latency and cost, hard-budget overrun rate, provider-throttle rate and artifact deletion latency. A release is blocked if it exceeds a hard budget, leaks a process or permits authority escalation, regardless of benchmark score.

## Final Recommendation

Ship `@deepseek-ai/dsh-rlm` only for the persistent, isolated, paper-aligned implementation. Ship the `workflow-ptc` experiment through a separately named baseline plugin so users and telemetry cannot confuse two different algorithms.

The plugin boundary is correct, but paper alignment depends on the persistent, isolated implementation. The minimum implementation that deserves the name RLM is:

```text
external full prompt
  + persistent REPL
  + bounded root history
  + programmatic llm_query
  + depth-limited rlm_query
  + symbolic intermediate values
  + structured finalization
```

Everything else in the Harness integration, including `workflow-ptc`, `subagent`, Prime Agent continuations and UI trajectory, should be treated as supporting infrastructure or separately evaluated extensions.
