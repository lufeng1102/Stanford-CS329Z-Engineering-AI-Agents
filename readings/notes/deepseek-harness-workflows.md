# DeepSeek Harness 中的 Workflow 实现

## 1. 先区分三种“Workflow”

在 DeepSeek Harness 中，`Workflow` 这个词对应三种不同的控制权边界：

| 类型 | 下一步由谁决定 | Harness 对应实现 |
|---|---|---|
| 静态 Workflow | 开发者预先写死步骤、分支和停止条件 | 自定义 Cordis 插件 + `ctx.tools.execute()` |
| 动态 Workflow | 模型生成 JavaScript，再由脚本控制执行顺序 | `@deepseek-ai/dsh-tool-workflow` |
| ReAct Agent | 模型根据 observation 动态决定下一步 thought / action | `agent-loop` + 工具调用 |

当前 `@deepseek-ai/dsh-tool-workflow` 是**面向模型的动态工作流工具**：模型提交 `meta`、`script` 和 `args`，脚本再调用 `agent()`、`pipeline()`、`parallel()`。它不是“开发者预先固定下一步”的静态 Workflow。

相关源码和文档：

- [Workflow 家族](/Users/lufeng/Workspace/github/deepseek-harness/packages/workflow/README.zh.md)
- [面向模型的 workflow 工具](/Users/lufeng/Workspace/github/deepseek-harness/packages/workflow/tool-workflow/README.zh.md)
- [Workflow service seam](/Users/lufeng/Workspace/github/deepseek-harness/packages/workflow/workflow/README.zh.md)
- [工具注册与执行流水线](/Users/lufeng/Workspace/github/deepseek-harness/packages/core/tools/README.zh.md)

## 2. 静态 Workflow 的目标结构

静态 Workflow 应该让模型只提交业务输入，不让模型选择执行顺序：

```text
用户请求
   ↓
workflow 插件暴露一个高层工具
   ↓
WorkflowRunner.run(input, exec)
   ↓
固定步骤 1
   ↓
固定步骤 2
   ├─ 条件 A → 固定步骤 3A
   └─ 条件 B → 固定步骤 3B
   ↓
固定步骤 4：汇总 / 校验
   ↓
最终结果
```

模型只能调用：

```text
research_workflow({ query: "..." })
```

不能自行决定先搜索、先读文件、是否启动子 Agent 或是否跳过某个校验步骤；这些都由插件代码控制。

## 3. 使用 Cordis 插件实现

DeepSeek Harness 的插件通过 `ctx.tools.register()` 注册工具。一个静态 workflow 可以注册为一个高层 composite tool，然后在其 `execute` 中按固定顺序调用其他工具。

```ts
import type { Context } from '@deepseek-ai/cordis'
import { CallId } from '@deepseek-ai/dsh-llm'
import { defineTool } from '@deepseek-ai/dsh-tools'
import type { ToolRunContext } from '@deepseek-ai/dsh-tools'

export const name = 'research-workflow'
export const inject = ['tools']

type JsonObject = Record<string, unknown>

async function callStep(
  ctx: Context,
  parent: ToolRunContext,
  step: string,
  name: string,
  args: JsonObject,
) {
  const result = await ctx.tools.execute({
    callId: CallId(`${parent.callId}:workflow:${step}`),
    name,
    arguments: args,
    signal: parent.signal,
    agent: parent.agent,
    parent: parent.token,
  })

  if (result.isError) {
    throw new Error(`${name} failed: ${result.error.message}`)
  }

  return result.value
}

export function apply(ctx: Context) {
  ctx.tools.register(defineTool({
    name: 'research_workflow',
    description: 'Run the fixed research workflow.',
    parameters: {
      query: {
        type: 'string',
        required: true,
        description: 'Research question',
      },
    },
    output: {
      schema: { type: 'json' },
      render: (_args, value) => [{
        type: 'text',
        text: JSON.stringify(value),
      }],
    },

    async execute(args, exec) {
      // The order is fixed by the plugin, not selected by the model.
      const search = await callStep(
        ctx,
        exec,
        'search',
        'search_docs',
        { query: args.query, limit: 8 },
      )

      const documents = await callStep(
        ctx,
        exec,
        'read',
        'read_docs',
        { results: search },
      )

      const answer = await callStep(
        ctx,
        exec,
        'answer',
        'answer_with_sources',
        { query: args.query, documents },
      )

      return {
        workflow: 'research-v1',
        steps: ['search', 'read', 'answer'],
        answer,
      }
    },
  }))
}
```

`ctx.tools.execute()` 会让嵌套步骤重新经过完整工具流水线：

```text
tools/pre-execute
  → guards
  → tools/execute
  → tools/post-execute
  → finalizeContent
  → tools/result
```

因此静态 workflow 不应该直接绕过工具注册表，调用底层实现函数。这样可以保留参数校验、权限、审批、超时、重试、观测和取消语义。

调用嵌套工具时需要传递：

- `parent.token`：标记这是当前 composite tool 的嵌套调用；
- `parent.agent`：保持 agent 作用域和工具可见性；
- `parent.signal`：让用户取消、超时和父步骤中止向下传播；
- 派生的 `CallId`：保证每一步可追踪。

## 4. 五种 Workflow 的 Harness 映射

### 4.1 Prompt Chaining

代码按顺序调用多个步骤：

```ts
const classified = await callStep(ctx, exec, 'classify', 'classify_request', input)
const retrieved = await callStep(ctx, exec, 'retrieve', 'search_docs', classified)
const answer = await callStep(ctx, exec, 'answer', 'generate_answer', retrieved)
return answer
```

流程：

```text
classify → retrieve → generate
```

适合固定、串行、可测试的任务，例如：问题分类 → 检索 → 生成 → 引用校验。

### 4.2 Routing

由代码根据分类结果决定分支：

```ts
const route = await callStep(ctx, exec, 'route', 'classify_request', input)

switch (route.kind) {
  case 'docs':
    return callStep(ctx, exec, 'docs', 'document_workflow', input)
  case 'email':
    return callStep(ctx, exec, 'email', 'email_workflow', input)
  default:
    return callStep(ctx, exec, 'fallback', 'general_answer', input)
}
```

流程：

```text
classify
  ├─ docs  → document_workflow
  ├─ email → email_workflow
  └─ other → general_answer
```

即使分类器本身是 LLM，真正的分支控制仍由 TypeScript 的 `switch` 完成。

### 4.3 Parallelization

只对相互独立、只读、可并发的步骤使用 `Promise.all`：

```ts
const [docs, emails, web] = await Promise.all([
  callStep(ctx, exec, 'docs', 'search_docs', input),
  callStep(ctx, exec, 'emails', 'search_emails', input),
  callStep(ctx, exec, 'web', 'web_search', input),
])

return callStep(ctx, exec, 'merge', 'merge_sources', {
  docs,
  emails,
  web,
})
```

流程：

```text
             ┌─ search_docs ─┐
输入 ────────┼─ search_emails ┼─ merge_sources
             └─ web_search ──┘
```

涉及写入、审批、共享状态或资源修改的步骤必须串行。Harness 的工具 registry 支持通过 `isConcurrencySafe` 对工具进行并发分类，静态 workflow 仍应在业务层明确哪些步骤可以并发。

### 4.4 Orchestrator-Workers

如果 worker 集合由开发者定义：

```ts
const workers = [
  { name: 'architecture', tool: 'analyze_architecture' },
  { name: 'security', tool: 'analyze_security' },
  { name: 'tests', tool: 'analyze_tests' },
]

const results = await Promise.all(
  workers.map(worker =>
    callStep(ctx, exec, worker.name, worker.tool, input),
  ),
)

return callStep(ctx, exec, 'synthesize', 'synthesize_report', { results })
```

流程：

```text
固定 Orchestrator
   ├─ architecture worker
   ├─ security worker
   └─ tests worker
          ↓
      synthesize
```

如果 worker 数量和任务结构由模型动态生成，就已经接近 `dsh-tool-workflow` 的动态编排，而不是严格静态 workflow。

### 4.5 Evaluator-Optimizer

用固定的 evaluator 和最大迭代次数形成闭环：

```ts
let candidate = await callStep(ctx, exec, 'generate-0', 'generate_candidate', input)

for (let round = 0; round < 3; round++) {
  const evaluation = await callStep(
    ctx,
    exec,
    `evaluate-${round}`,
    'evaluate_candidate',
    { input, candidate },
  )

  if (evaluation.pass === true) return candidate

  candidate = await callStep(
    ctx,
    exec,
    `optimize-${round}`,
    'improve_candidate',
    { input, candidate, feedback: evaluation.feedback },
  )
}

throw new Error('workflow exhausted optimization budget')
```

流程：

```text
generate
  ↓
evaluate
  ├─ pass → return
  └─ fail → improve → evaluate
```

必须固定：最大迭代次数、评分器、通过条件、超时、取消和失败返回形式。没有可靠 scorer 时，循环只会增加成本。

## 5. 为什么不使用 `startContinuable()` 作为 Workflow 步骤

`startContinuable()` 解决的是持久子 Agent 生命周期：

```text
父 Agent → 持久子 Agent → follow-up / interrupt / resume
```

它会引入独立 Session、持久化、异步激活、后续消息和子 Agent 清理，不适合普通 workflow 的每一个步骤。

静态 workflow 的步骤应使用：

```text
workflow runner
  → ctx.tools.execute(step A)
  → ctx.tools.execute(step B)
  → ctx.tools.execute(step C)
```

只有某一步确实需要一个长期存在、可继续交互的独立 Agent 时，才使用 `startContinuable()`。

## 6. 生产化约束

静态 workflow 插件至少需要具备以下边界：

| 领域 | 要求 |
|---|---|
| 输入 | 使用 `defineTool` schema 校验；不要把任意 JSON 直接传入步骤 |
| 控制流 | 固定 DAG 或显式状态机；禁止无上限循环 |
| 步骤 | 每步拥有稳定 id、版本和输入 / 输出 schema |
| 取消 | 所有嵌套调用传递 `exec.signal` |
| 错误 | 明确 fail-fast、重试、fallback 和人工介入策略 |
| 并发 | 仅并发只读且标记为 concurrency-safe 的步骤 |
| 权限 | 继续经过 `tools/pre-execute`、guards 和 approval seam |
| 观测 | 记录 workflow run、step start、step end、耗时、token / cost 和错误码 |
| 结果 | 只返回最终摘要；不要把所有中间结果灌回父 agent context |
| 幂等 | 写操作带幂等 key；重试不能造成重复副作用 |
| 测试 | 对每个分支、超时、取消、工具失败和重试路径做 deterministic test |

## 7. 与当前 DSH Workflow 包的关系

现有能力可以这样使用：

```text
@deepseek-ai/dsh-workflow
  └─ ctx.workflowEngine：工作流执行 seam

@deepseek-ai/dsh-workflow-worker-thread
  └─ 在 worker thread 中执行脚本

@deepseek-ai/dsh-tool-workflow
  └─ 向模型暴露 workflow 工具
```

适用边界：

| 需求 | 推荐实现 |
|---|---|
| 开发者写死步骤和分支 | 自定义静态 workflow 插件 |
| 模型生成 JavaScript 并决定 fan-out | `dsh-tool-workflow` |
| 模型在 Code Mode 中写 `await tools.x()` | `tools.mode: code` |
| 启动长期子 Agent | `ctx.subagents.startContinuable()` |
| 普通一次性工具组合 | composite tool + `ctx.tools.execute()` |

因此，如果要实现课程中严格意义的 Workflow，建议新增类似：

```text
packages/workflow/tool-static-workflow/
```

而不是直接把 `dsh-tool-workflow` 称为静态 Workflow。

## 8. 最终边界

```text
静态 Workflow：开发者决定“下一步是什么”。

ReAct：模型根据 Observation 决定“下一步是什么”。

dsh-tool-workflow：模型先生成一段程序，再由这段程序决定“下一步是什么”。
```

对于 DeepSeek Harness 的准生产实现，建议按以下顺序推进：

1. 先实现静态 workflow 插件和固定 DAG / state machine；
2. 通过 `ctx.tools.execute()` 复用现有工具流水线；
3. 增加取消、超时、预算、幂等、事件和 deterministic tests；
4. 只有确实需要动态编排时，再启用 `dsh-tool-workflow`；
5. 将动态工作流限制在白名单工具、最大 agent 数、并发数、运行时间和结果大小以内。
