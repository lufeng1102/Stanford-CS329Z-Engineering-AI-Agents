# RLM work plan — implementation status

This file maps `README.md` (the work plan) onto the implementation that now sits
next to it in [`dsh-rlm/`](dsh-rlm/), and states plainly what is not done.

```text
RLM-work/
  README.md            ← the work plan
  IMPLEMENTATION.md    ← this file: plan → code → evidence
  dsh-rlm/             ← the plugin (project README, docs/, src/, test/, scripts/)
```

Run it:

```bash
cd dsh-rlm
node scripts/link-dev-deps.mjs   # point node_modules at the local dsh install
node scripts/build.mjs
node --test                      # 149 tests
python3 -m unittest discover -s src/kernel/python -p 'test_*.py'   # 30 tests
node scripts/demo.mjs --chars 400000
```

Last verified run: **149/149 Node tests, 30/30 driver tests**, demo reports
`status ok` with a 400,102-character prompt reduced to 1,400 characters of root
history across 2 root steps and 21 symbolic sub-calls.

## Delivery against the recommended architecture (§3.1)

The plan asked for separate packages so a deployment cannot confuse the RLM with
a workflow baseline. Here that separation is expressed as **one package with
three loadable entry points** plus a documented package-split map, because the
sandbox this was developed in could not reach a registry to publish or install
seven packages. The seam that mattered — "the RLM plugin depends on capability
services it does not ship" — is intact and tested: cordis holds the core plugin
PENDING until a store and a kernel provider exist.

| Plan element | Delivered | Loadable as |
|---|---|---|
| `packages/rlm/rlm` (service + root state machine) | `src/service.ts`, `src/index.ts` | `@deepseek-ai/dsh-rlm` |
| `packages/rlm/rlm-kernel` (seam) | `src/kernel/index.ts` | (imported by the provider plugin) |
| `packages/rlm/rlm-kernel-python` | `src/kernel/python/{provider.ts,rlm_kernel.py}`, `src/plugins/kernel-python.ts` | `@deepseek-ai/dsh-rlm/kernel-python` |
| `packages/rlm/rlm-context` (seam) | `src/context-store.ts` | (imported by the store plugin) |
| `packages/rlm/rlm-context-local` | `src/context-local.ts`, `src/plugins/context-local.ts` | `@deepseek-ai/dsh-rlm/context-local` |
| `packages/rlm/tool-rlm` | `src/tool.ts` | registered by the core plugin |
| `packages/rlm/tool-rlm-workflow-baseline` | **not shipped here** — see below | — |
| `packages/rlm/rlm-kernel-node` | not implemented (optional in the plan) | — |
| `packages/client/ui-rlm` | not implemented (optional) | — |

The workflow baseline is **not** reimplemented because the plan's own §2 audit
identifies the already-released `@deepseek-ai/dsh-workflow-ptc` as that baseline,
and §9 forbids presenting it as this algorithm. Keeping it a separate shipped
package is exactly what the plan asks for; adding a second copy would be the
confusion the plan is trying to avoid.

## Delivery against the implementation phases (§8)

| Phase | Status | Evidence |
|---|---|---|
| **0 — contract tests and instrumentation** | done | `types.ts`, `context-store.ts`, `kernel/index.ts` define the seams; `budget.ts` + `scheduler.ts` are host policy; `test/budget.test.mjs` (11), `test/scheduler.test.mjs` (8) cover depth/budget conservation, cancellation and structured actions; `rlm/step.rootHistoryChars` is the root-history byte accounting |
| **1 — paper-aligned single-level RLM** | done | store, isolated persistent Python kernel, root loop, `context`, `llm_query`, `FINAL`/`FINAL_VAR` compatibility parsing; `defaultDepth: 1`; tests `test/root-loop.test.mjs` (14), `test/kernel-python.test.mjs` (22) |
| **2 — recursive RLM** | done | `rlm_query` with child kernels, host-derived depth, hierarchical budget reservations, bounded asynchronous fan-out with backpressure and fairness; tests `test/root-loop.test.mjs › creates a child RLM…`, `› never lets a child exceed the parent remaining budget`, `test/kernel-python.test.mjs › fans out llm_query_many concurrently` |
| **3 — harness production hardening** | **partial** | done: durable sidecar trajectory + fold (`foldRlmRuns`, `aggregateRlmMetrics`), plugin unload/reload symmetry, cancellation of the whole descendant tree, artifact authorization/retention/GC, honest capability declarations with fail-closed policy comparison, `maxLifetimeMs` circuit breaker. Not done: container/Landlock enforcement, cgroup quotas, encryption-at-rest cipher, session `SessionProjection` registration, retry/idempotency automation. See `dsh-rlm/docs/limitations.md` |
| **4 — Prime Agent companion features** | not done | deliberately out of scope: the plan itself keeps continuable children off the minimum correctness path |

## Delivery against the paper contract (§1) and non-goals (§9)

Every §1.1 algorithmic requirement has a named test in
[`dsh-rlm/docs/paper-alignment.md`](dsh-rlm/docs/paper-alignment.md), including
the eleven §7.4 acceptance criteria that can be checked without live model
budget (11 pass, 1 partial with the reason stated, 1 not run because it needs a
benchmark).

All of §9's non-goals are honoured, and the alignment document records each one
against the code that keeps it true. The two that shaped the design most:

- **`llm_query` is not `agent()`.** `DshModelClient` issues a one-shot, tool-free
  `ctx.llm.stream` request and assembles the chunks itself, so a leaf call cannot
  acquire tools, a session or a lifecycle.
- **No unbounded persistent process.** Every kernel is bounded by
  `maxWallClockMs`/`maxLifetimeMs`, killed as a process *group*, counted against
  `maxConcurrentKernels`/`maxTotalKernels`, and reaped on unload — and the tests
  assert zero surviving kernels and zero leftover workspaces.

## Findings from implementing against `dsh-v0.2.0-rc.2`

Two facts about the target harness changed the design and are worth recording,
because they are the kind of thing that silently corrupts an implementation:

1. **Out-of-tree plugins cannot yet add durable session event types.**
   `Session.append(type, data)` accepts an unknown type and the JSONL writer
   persists it, but the *reader* refuses unknown types unless the envelope
   carries `ignorable: true` — which `append()` provides no way to set. Writing
   `rlm/*` before the type is declared in the in-repo `SessionEventMap` would
   produce a session log this build can no longer load. The plugin therefore
   writes those events to a per-invocation sidecar trace (covered by the same
   artifact retention as the prompts) and writes to the session **only** for
   types the running build declares, switching automatically when a deployment
   patches the vocabulary. The guard is tested
   (`test/events.test.mjs › appends only event types the running build declares`).

2. **`ptc-runtime` is one-shot by contract.** Persisting a REPL by changing
   `PtcRuntime.run()` would have broken an existing released capability, so the
   persistent kernel was added as its own seam beside PTC, reusing PTC's defensive
   patterns (managed child, length-framed JSON, host-binding validation,
   output/message ceilings, cancellation grace, the `worker-exit`/`timeout`/
   `abort`/`protocol`/`sandbox-unavailable` failure classes) rather than its
   service semantics.

## Honest remainder

| Item | Why it is not done | Consequence |
|---|---|---|
| §7 benchmark ladder (S-NIAH, OOLONG, OOLONG-Pairs, BrowseComp-Plus, LongBench-v2) | needs live model budget and the corpora | **no comparative performance claim is made**; the metric set is computable from traces (`docs/evaluation.md`) |
| Container/syscall confinement, cgroup CPU/RSS | not implementable in a portable subprocess provider | declared as `network: 'guest-guard'`, `processTreeLimits: false`; the plugin refuses to load when a policy demands more, unless explicitly allowed |
| Session `SessionProjection` registration | blocked on finding 1 | the projection exists as a tested pure fold and needs no new logic to register |
| Heap checkpoints, arbitrary replay | the plan forbids claiming it | attempts are durable and restartable from the input artifact; no automatic replay |
| Model-profile qualification | requires live runs | shipped profiles are marked `qualified: false`; `requireQualifiedProfile` refuses unqualified routes |

Nothing in the remainder blocks the paper-semantics claim: the prompt is externalized,
the REPL is persistent, `llm_query` is programmatic, recursion is depth-limited and
budget-conserving, intermediate values stay symbolic, and finalization is
unambiguous.
