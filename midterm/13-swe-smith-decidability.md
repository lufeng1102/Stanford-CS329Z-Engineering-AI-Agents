# 13. P0：SWE-smith 四元组与任务可判定性审计

日期：2026-11-04。**结论：v1.0 scorer 可确定性重放，但四个任务都还不能作为完整 Agent 能力评测；P0 门禁未通过。**

论文方法与页码：[SWE-smith 阅读笔记](../readings/notes/w7-swe-smith-verifiable-data.md)。本文件是项目审计与补充设计，不是正式题面，也不是 SWE-smith 复现。旧 `03-tasks.json`、scorer 和 smoke 结果保持原样，补充契约尚未接入 runner。

## 本次实际执行的检查

从仓库根目录重放：

```bash
python3 'courses/核心/CS329Z/midterm/04-scorer/audit_decidability.py'
```

该命令直接调用冻结的 `code-scorer-0.1.0`，为每个注入样本保存 attempt、artifact、完整 stdout/stderr、命令及审计期望；每例执行两次进行字节比较。输出：[audit-result.json](09-demo-evidence/decidability-v1/audit-result.json)，逐例证据在同级 `cases/`。运行了 **10 个探针、20 次 scorer 调用**，10/10 字节一致；审计期望匹配 6/10，另有 1 次 status/reward 不一致。此比例用于发现契约问题，**不是模型准确率**。

又将整个审计命令重放一轮，汇总 JSON 字节一致，SHA-256 为 `67cf2619654f2f0a678a5fb24aa9a3a23e674cba30b6d908666d44424d9c3e4a`。原 task schema 与 scorer 源码指纹保持未变，见 [run manifest](09-demo-evidence/run-manifest.md)。

| 探针 | 审计期望 | v0.1 实际 | 判定／失败分类 |
|---|---|---|---|
| 01：T02 正确摘要 | pass | pass，1.0 | 正对照 |
| 02：T03 debug=true | fail | fail，0.0 | 正确拒绝，`ASSERTION_FAILED` |
| 03：T03 debug=false | pass | pass，1.0 | 正对照 |
| 04：T01 正确字段加 note | pass（当前 request 未禁止额外字段） | fail，0.0 | **误拒／request–verifier 不一致**：整对象精确匹配隐藏了字段限制 |
| 05：T03 debug=0 | fail（补充契约要求 JSON boolean） | pass，1.0 | **类型检查缺口**：Python `0 == False`；类型约束需显式写进 request |
| 06：T04 写 score=10 | fail（要求 score=1） | pass，1.0 | **误接收／子串检查不足**：`score=1` 是 `score=10` 的前缀 |
| 07：正确 artifact 配错误 task_id | fail 且总 reward=0（补充规则） | fail，**1.0** | **聚合协议不一致**：`TASK_ID_MISMATCH` 未归零，消费方只看 score 会误判 |
| 08：T02 声明 11 steps / max_steps | fail（冻结限额为 10 steps，按补充 runner 规则） | pass，1.0 | **预算执行缺口**：scorer 未读取 steps；没有 runner 强制限额 |
| 09：T02 timed_out=true | fail | fail，0.0 | 正确拒绝 flag，`TIMEOUT`；未证明实际进程超时已被终止 |
| 10：T02 缺 artifact | fail | fail，0.0 | 正确拒绝，`MISSING_ARTIFACT` |

05、07、08 中的额外要求是补充契约的审计规则，不能冒充原 request 已明示的要求。`exit_code=0` 只说明进程/fixture 声明正常退出，不能代表任务完成。

## 当前任务是否真的可判定

| 任务 | artifact 层能否给出确定结果 | 完整任务当前缺口 | 允许的结论 |
|---|---|---|---|
| T01 JSON 规范化 | 能做固定对象比较 | input.json 未落盘；额外字段规则未写进 request；没有实际规范化执行 | 仅固定 artifact 检查，不能证明转换能力 |
| T02 CSV 摘要 | 能比较 3 个常量 | data.csv 未落盘；“有效行”与空值规则未定义；真数据到摘要的链路未执行 | 仅 rows/total/mean 断言通过 |
| T03 配置修复 | 能对已有对象评分 | config.yaml 未落盘；没有 parser/修复执行；boolean 类型不严；2 条构造事件不能证明用尽 8 steps | 能拒绝 debug=true 的该 fixture，不能归因为模型失败 |
| T04 证据报告 | 能判定子串存在 | run.json 未落盘；不验证引用值、标题层级或叙述真实性；“test”已公开并反复使用 | 仅格式 smoke；不是独立测试或报告质量评价 |

资产检查针对 v1.0 的任务根目录和旧 traces，四个声明输入均未发现。`make_fixtures.py` 直接写出最终 artifact 和预编事件，因此 `raw-trace-0.1` 只是文件内标签，不表示真实工具原始日志。网络/权限隔离、超时终止、步骤计数均未实际验证。

## 补齐四元组：下一版候选契约

以下是**具体、待实现验证的补充契约**；保留 v1.0 历史结果。若采用，升级任务/评分版本并重新跑，不沿用旧分数。

所有任务共有的 environment：独立临时工作区；输入只读；输出只写 `artifacts/`；标准库运行时须固定版本；私有 scorer 与预期值不挂载到 Agent；正式运行使用容器隔离并实际禁止网络。每个 asset 保存字节 SHA-256。当前无此隔离执行证据。

所有任务共有的 stopping criteria：一次工具调用计一步，runner 在发出第 N+1 次调用前强制停止；任务开始后的 monotonic wall time 达 30s 即终止进程组；Agent 主动提交或进程退出后才运行私有 scorer。记录真实 start/end、elapsed、step count、exit_code、stop_reason。合法结果必须在预算内提交；超时、超预算、task_id 不符或 verifier 错误均不可给总 reward=1。不能依赖 Agent 自报 `timed_out=false` 或靠 scorer 通过才结束 Agent，以免循环依赖。

| 任务 | request（补充后的明确要求） | environment 的固定输入内容 | stopping criteria | scorer（待实现） |
|---|---|---|---|---|
| T01 | 输出 result.json；name 原样保留；tags 为字符串去重并按区分大小写的 Unicode 码点升序；只含 name/tags 两字段，tags 为数组 | input.json：`{"name":"Ada","tags":["eval","agent","eval"]}` | 最多 8 calls / 30s 或主动提交 | 验 JSON 类型与字段集合，再按输入计算期望；不能只硬编码 Ada；包括重复、空数组、已排序等变体 |
| T02 | 输出 summary.json，恰含 rows/total/mean；rows 为 JSON 整数（拒绝 bool），total/mean 为有限 JSON 数值；所有数据行 value 必须为有限数值，空行忽略；本任务输入保证至少一行，无缺失值；mean=total/rows，绝对容差 1e-9 | data.csv 字节：`value\n2\n4\n6\n` | 最多 10 calls / 30s 或主动提交 | 独立读取只读 CSV 算参考值；检查类型/三字段、有限值/容差；增加非整数与负数变体；不把这些边界留作隐藏要求 |
| T03 | 输入为下面固定三行 key:value 语法（无需通用 YAML 库）；输出 config.json，仅含 host/port/debug；host 保留输入字符串，port 保留输入整数，debug 必须是 JSON boolean false | config.yaml 字节：`host: localhost\nport: 8080\ndebug: true\n` | 最多 8 calls / 30s 或主动提交 | 按类型严格比较；0/"false"/null 均不能代替 false；增不同 host/port 输入检验保留语义；不要暗中要求未声明的通用 YAML 能力 |
| T04 | 将目标缩小为结构化证据摘要：report.json 只含 summary/evidence/limitations；summary 为非空字符串；evidence 含精确 run_id、数值 score 和 judge_status；limitations 为非空字符串数组。文本真实性单独交给人工/judge，不计入代码正确性 | run.json：`{"run_id":"run-004","score":1,"judge_status":"not_run"}` | 最多 8 calls / 30s 或主动提交 | 验 schema/类型与完整字段值，score=10 不可通过；代码分只声称格式和引用正确。若坚持 Markdown，则另建带标题 AST 和精确字段解析的 verifier，不沿用子串检查 |

T01–T03 仍是简单合成任务，容易单步完成；四元组补齐后也不能自动满足 HW2“有意义的多轮”要求。正式 HW2 应选一个真实小仓库修复任务，用原始通过测试、注入故障后失败测试和 oracle 修复建立可执行链路。

## 升级验收：何时可称“可验证数据”

| 门禁 | 验收条件 | 当前 |
|---|---|---|
| 初始状态可重建 | clean workspace 有全部资产、锁版本与 hash；故障可复现 | 未通过 |
| 要求与断言对应 | 每条 request 都检查；额外限制写清；语义与格式分开 | 未通过 |
| oracle 与反例 | 同一 verifier 接受 oracle 和替代正确实现；拒绝不作为/硬编码/错误类型/错误引用 | 部分，尚无正式 oracle 运行 |
| 执行真实性 | 命令实际执行，stdout/stderr 来自进程；stop/预算由 runner 记录和强制执行 | 未通过 |
| 评分协议 | success 与总 reward 一致；区分任务错误、基础设施错误和未验证维度 | 未通过 |
| 独立能力评估 | freeze 后真实 holdout；按仓库/模板血缘隔离，保留全部尝试 | 未通过；T04 仅调试样本 |

优先顺序：先写清候选契约与资产 → 修 verifier 误接收/误拒/聚合 → 接最小 runner 强制预算 → oracle/反例验证 → 冻结独立任务后再做模型尝试。本次仅完成审计与补充设计，未启动平台、生成训练数据或扩大实验。
