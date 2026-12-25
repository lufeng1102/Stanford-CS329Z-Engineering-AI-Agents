# HW1 Problem 8: Terminal Tool

## 核心流程

```text
用户问题
  -> Agent 调用模型
  -> 解析模型的 TOOL_CALL
  -> registry 校验工具名和参数 schema
  -> 检查 deny_rules
       命中：返回 denied，不执行、不请求审批
       未命中：按 auto/confirm 策略执行或请求审批
  -> sandbox.run_terminal(cmd, workspace, timeout)
  -> 收集 stdout、stderr、exit code 和拒绝/超时原因
  -> 转成 ToolResult，并裁剪到上下文预算
  -> 将 tool_result 记入 transcript
  -> 下一轮模型读取 observation，继续调用工具或给出最终答案
```

主要实现位于 `cs329z_hw1/adapters.py` 的 `run_agent_session`：注册 `run_terminal`，传递 workspace 和 timeout，并将结果作为下一轮模型上下文。执行层位于 `cs329z_hw1/sandbox.py` 的 `run_terminal`。

## 结果与状态

工具结果会以文本形式包含 stdout、stderr 和 exit code；非空的拒绝或超时原因也会放入内容中，供模型判断下一步。

| 情况 | ToolResult 状态 | 执行情况 |
| --- | --- | --- |
| 命令成功，exit code 为 0 | `ok` | 已执行 |
| 命令非零退出 | `tool_error` | 已执行，错误作为 observation 返回 |
| 超时 | `tool_error` | sandbox 终止命令及其进程组 |
| sandbox allowlist 拒绝 | `tool_error` | 未启动命令，结果包含拒绝原因 |
| 命中 Agent 配置的 deny rule | `denied` | 不调用 sandbox，也不请求审批 |
| 用户拒绝审批 | `denied` | 不执行，结果包含拒绝理由 |

执行失败以 observation 返回，而不是让 session 崩溃。模型可以读到错误后调整命令或继续回答。

## Workspace 与 Timeout

- `AgentConfig.workspace` 作为 sandbox 的工作目录；连续命令可以读写同一目录中的文件。未设置时使用 sandbox 默认 workspace。
- `AgentConfig.terminal_timeout` 直接传入 sandbox。超时后命令被终止，结果会说明超时及配置的时间限制。
- workspace 提供工作目录和数据范围约定，但不能单独视为完整的安全隔离。sandbox 文档说明，操作系统 jail 是否可用取决于平台；没有 jail 时，allowlist 并不能约束所有程序参数的文件或网络访问能力。

## 大输出处理

大输出按两层限制：

1. sandbox 对 stdout、stderr 分别设置字节数上限，避免无限量输出。
2. Agent 在写入 transcript 和下一轮上下文前，根据上下文预算限制结果长度，并通过 token 计数进一步裁剪。

transcript 保存的是实际展示给模型的裁剪后内容，而不是 sandbox 的完整原始输出。当前 Agent 层的裁剪保留前缀，因此末尾或中间的信息可能不可见。处理大文件或长结果时，应先用 `grep`、`head`、`tail`、`awk` 等命令筛选目标，再把有限结果交给模型；不要依赖模型从被截断的完整输出中找到任意细节。

## 设计理念

1. **分层职责**：模型提出动作；Agent 解析调用并执行策略；registry 校验接口；sandbox 执行命令并处理超时、输出限制等运行约束。
2. **显式边界**：workspace 和 timeout 由配置传入，避免隐式依赖当前目录或无限运行。
3. **策略先于执行**：deny rule 在审批和执行之前检查；工具输出只是数据，不能改写 mode、审批策略或 deny rules。
4. **失败可恢复**：执行错误被记录为 observation，下一轮仍可继续，形成“调用—观察—修正”的闭环。
5. **受控上下文**：工具输出经过限制后再进入模型上下文，保证单次模型调用不突破 `context_budget`。
6. **可审计**：assistant 回复、tool_call 和 tool_result 追加写入 transcript，能追踪模型请求了什么、实际展示了什么结果。

## 验证

在 HW1 harness 目录运行：

```bash
UV_CACHE_DIR=/private/tmp/codex-uv-cache uv run pytest tests/test_terminal.py -m 'not live' -q
UV_CACHE_DIR=/private/tmp/codex-uv-cache uv run pytest tests/test_guardrails.py -m 'not live' -q
```

本次验证结果：terminal deterministic tests 9 个通过；guardrail deterministic tests 10 个通过；全量 `pytest -m 'not live' -q` 通过。Live terminal 问答测试需要真实模型调用，不包含在上述验证中。
