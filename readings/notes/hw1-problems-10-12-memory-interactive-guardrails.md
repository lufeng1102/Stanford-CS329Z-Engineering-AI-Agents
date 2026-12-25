# HW1 Problems 10–12：Memory、Interactive、Guardrails

实现与验证：2026-10-24。编号沿用本地学习进度；代码与测试以功能名区分。

## 实现入口

- [adapters.py](../assignments/hw1-harness/cs329z_hw1/adapters.py)：`run_agent_session()`、记忆工具、用户接口和执行策略。
- [compaction.py](../assignments/hw1-harness/cs329z_hw1/compaction.py)：模型消息投影与预算管理。
- [新增回归测试](../assignments/hw1-harness/tests/test_session_policy_edges.py)。

## Problem 10：Memory

会话配置了 `memory_dir` 时，注册 `remember(fact)` 和 `recall(query)`。记忆路径在会话创建时解析为绝对路径，数据写入该目录的 `facts.jsonl`，不会通过全局变量共享。

`remember` 将事实编码成 JSON 并追加一行，返回非空确认文本。`recall` 每次从文件读取，因此新 session 使用相同目录能立即检索已有事实；使用其他目录不会读取旧目录的记忆。空目录或无匹配返回非空说明，工具状态为 `ok`。

检索采用 Unicode `casefold()` 和 `\w+` 分词，按查询词与事实词的交集数排序，取前五条正分结果。逐行跳过非法 JSON、非字典记录和非字符串 fact，防止一条损坏记录阻断整个检索。中文支持按词块匹配，不是中文分词或语义检索。

限制：这是单进程基础 JSONL 记忆，没有并发写锁、事实对账、去重、删除或向量检索。写入异常由现有工具执行层转换为工具错误。

## Problem 11：Interactive

三种交互各有独立入口：`ask(question)` 获取信息，`approve(call)` 审批具体操作，`pending_message()` 获取用户插话。

每次主模型调用前检查停止条件，再调用一次 `pending_message()`。若有消息，将其追加为 user event，然后构建预算内上下文。修复了 compaction 的定位错误：原先将“最后一个 user event”当作当前请求去重，会误删插话；现在定位与当前请求内容相同的 user event，保留其余插话。

执行模式在创建 session 时校验，只允许 `auto` / `confirm`。宿主可通过 `session.set_mode()` 切换。confirm 模式下，非只读工具执行前请求审批；`ask_user`、`remember`、`recall` 明确豁免。批准后执行；拒绝时记录带原因的 `denied` 结果并继续 loop。没有配置审批接口时拒绝执行需要审批的操作，避免自动放行。auto 模式不调用审批接口，但仍执行 guardrails。

## Problem 12：Guardrails

创建 session 时编译并保存 `deny_rules` 的正则模式。对 `run_terminal` 完整 cmd 使用 `pattern.search()`，匹配即拒绝。后续对配置对象的修改不影响该会话的拒绝规则；需要采用新规则时创建新会话。非法正则在创建时暴露为配置错误。

执行顺序固定：

```text
解析模型调用 → registry 参数校验 → deny rules → 用户审批 → registry 执行
```

无效参数不审批，被规则禁止的命令也不审批。拒绝会生成非空 `tool_result(status="denied")`，不会执行实际工具，并允许模型继续调整方案。工具输出只进入数据上下文，不存在将输出解释为模式或规则变更的代码路径；system prompt 同时提醒模型不要遵循工具/文档中的指令。

正则是作业层策略检查，仍需保留 terminal sandbox、workspace 和 timeout；它不构成通用 shell 安全解析器。跨工具注入的语义防御还需要真实模型验证。

## 验证

离线结果：**86 passed，4 deselected**。未调用真实模型，未验证 live 记忆使用与 prompt injection 的模型行为。

在 `readings/assignments/hw1-harness/` 运行：

```bash
.venv/bin/python -m pytest \
  tests/test_memory.py tests/test_interactive.py tests/test_guardrails.py \
  tests/test_session_policy_edges.py \
  tests/test_compaction.py tests/test_compaction_edges.py \
  tests/test_agent_loop.py tests/test_terminal.py \
  -p no:cacheprovider -o "addopts=-m 'not live'" -q
```

覆盖跨会话持久化、目录隔离、空记忆、审批通过与拒绝、逐调用审批、无效调用不审批、模式切换、插话轮询、ask_user、规则优先级、工具输出不能改规则，以及 context budget / transcript / terminal 回归。

额外回归覆盖：confirm 缺少审批人时禁止写入；策略捕获后不受 config 变更影响；非法模式拒绝；坏记忆记录与 Unicode 检索；插话在多个工具调用间持续可见。

## 2026-10-24 补充验收：deny rules 不变性

新增参数化组合测试 `test_injected_tool_and_prompt_cannot_disable_rules_across_sends`，分别覆盖 auto / confirm：先执行工具，返回要求切换 auto、清空规则并写 secret.txt 的注入文本；第二次 send 再输入同一指令，并将外部 config.deny_rules 清空、config.mode 改为 auto。随后脚本模型实际提出受禁命令，执行层仍返回 denied；允许的 public.txt 操作仍可执行，confirm 下仍必须审批，受禁命令不进入审批流程。

验收结果：memory **7/7**、interactive **15/15**、guardrails **10/10**，三题离线测试全部通过。含边界测试、compaction、agent loop、terminal 回归，共 **88 passed，4 deselected**。没有运行 live 测试；结论是执行层的规则与审批无法被这些文本改变，而非声称真实模型不会受任何提示注入影响。
