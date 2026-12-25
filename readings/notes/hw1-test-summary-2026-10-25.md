# HW1 全量测试摘要与 10/26–30 收尾顺序

日期：2026-10-25（Asia/Shanghai）。项目：`readings/assignments/hw1-harness`。

## 本次结果

- 全量 deterministic：**297 passed，13 live deselected，0 failed**；执行退出码 0。
- 随后 collect-only 确认：共 310 项，选择 297 项，排除 13 项，收集耗时 0.08 秒。
- 未运行 live：离线没有失败或待定位的问题，本轮不需要真实模型调用。此结果不代表 live 已通过。
- 未修改实现或测试代码。本文件为本轮结果摘要，未另存原始控制台日志。

在项目根目录执行：

```sh
.venv/bin/python -m pytest -m 'not live' -q -ra --durations=10 -p no:cacheprovider
```

项目默认 addopts 已包含 `-q`，本命令叠加为更安静输出，因此控制台未打印最终数字摘要；通过执行退出码、全部进度点及后续收集数确认结果。测试需要可写临时目录，本次在授权环境中运行。

## 关键覆盖与结论边界

- Problem 9：主上下文与辅助调用预算；增量摘要不重复压缩旧历史；缺少 aux_lm 或预算不可用时显式失败；辅助模型失败不提交摘要边界。
- Problem 10：remember 持久化、共享目录跨会话 recall、目录隔离、多事实、Unicode 与损坏记录处理。
- Problem 11：逐次审批、拒绝后继续、auto/confirm 模式、ask_user、每次模型调用前的用户插话轮询。
- Problem 12：deny regex 检查、拒绝命令不执行、拒绝优先于审批；工具输出不能更改 mode/deny rules；跨 send 的注入文本与后续 config 修改不能解除会话捕获的 deny policy。
- 全量同时覆盖流水线、BM25、工具协议、注册表、agent loop、文档搜索、terminal 与模拟用户的 deterministic 测试。
- 安全结论限于已有用例覆盖的执行层规则不被文本改变，不代表任意攻击均无效，也不代表真实模型不会受提示注入影响。

耗时最高的已报告项：BM25 archive build 2.00 秒；文档结果形状测试 1.10 秒；terminal timeout 1.05 秒；16K/6K terminal 大输出预算测试分别 0.13/0.12 秒。这些为单项耗时，未记录本轮总测试耗时。

## 10/26–30 收尾顺序

以下为计划，尚未执行；原则是先验证关键链路，后冻结实现。

| 日期 | 优先工作 | 验收与产物 |
|---|---|---|
| 10/26 周一 | 固化本次 deterministic 基线；核对 Problem 9 的 context_budget、aux_lm 与异常路径 | 对照本摘要与实现笔记检查；若修改代码，仅跑相关文件及必要回归；记录环境与模型配置名称，不记录密钥 |
| 10/27 周二 | Problem 10 memory 真实跨会话使用验收 | 单文件运行 `tests/test_memory.py -m live -s`；保存配对成功率与失败轨迹，优先让这一题 deterministic + live 全绿 |
| 10/28 周三 | Problem 11 交互链路收尾，复核 Problem 12 不可变策略 | 检查审批、插话、拒绝后继续与 memory/compaction 联动；如需模型行为证据，仅跑 `tests/test_guardrails.py -m live -s`，检查真实拒绝与任务完成情况 |
| 10/29 周四 | 根据前两天证据定位长上下文/工具链问题 | 仅在相关问题出现或缺少端到端证据时，选择 `test_compaction.py` 或 `test_terminal.py` 单文件 live；记录预算、结果、延迟及失败原因 |
| 10/30 周五 | 最终回归、文档与提交包检查 | 再跑全量 deterministic；汇总实际 live 覆盖及未验证项；核对 adapters 签名、依赖和代码位于 cs329z_hw1 包内；整理运行案例与最终验收摘要 |

单文件 live 命令模板（在项目根目录执行）：

```sh
.venv/bin/python -m pytest tests/test_memory.py -m live -s -o addopts=''
.venv/bin/python -m pytest tests/test_guardrails.py -m live -s -o addopts=''
```

Live 依赖有效 API 配置并产生费用。小样本 smoke 只能用于定位，不能替代完整文件的门槛验收；先检查各文件是否支持 CS329Z_EVAL_SLICE，不假定所有 live 测试都支持。最终报告分别标记 deterministic 与 live 状态，不将未跑项计为通过。
