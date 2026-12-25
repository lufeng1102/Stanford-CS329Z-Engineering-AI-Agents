# HW1 memory 完整 live 验收（2026-10-27）

## 执行结果

- 首先运行 memory、compaction、预算边界、interactive、guardrails 与跨功能策略离线回归：52 passed，3 live deselected。
- 首次完整 memory live：1/3 配对正确，低于 2/3 门槛，44.98 秒。
- 使用课程缓存重放并保存输入输出：仍为 1/3，4.88 秒。
- 第一轮通用指令修复：完整 live 仍为 1/3，32.15 秒；相关离线回归 112 passed，4 deselected。
- 第二轮通用指令修复：完整 live **3/3 配对正确，门槛 2/3；1 passed，7 deselected，81.56 秒**。
- 显式工具列表的指令范围修正后，全量 deterministic：**301 passed，13 live deselected，6.71 秒**。默认工具集提示词保持与通过 live 的版本一致。

实际配置模型：**deepseek-v4-pro**。这是当前配置的验证结果，不代表课程默认 grading 模型也已通过；未为此次测试切换模型。调用包含缓存命中，费用未单独核算，不能将价格表中的零估值理解为真实免费。

## 失败配对及最小修复

首次 the-spec 成功存储用户偏好，但新会话不先 recall，回答同时包含 firmware 与 API spec，触发排除词检查。my-team 连续三次 remember 缺少结束标记，事实未保存，后续还生成未支持的 DSML 文本。cost-center 正确。

仅修改 adapters.py 中的系统指令：

1. 明确一次只调用一个工具，必须带完整结束标记，不使用 DSML／原生调用语法。
2. 明确持久化必须实际调用 remember，口头确认不等于保存。
3. 个人身份、团队与简称问题先 recall，再根据相关事实查询公司文档。
4. 只对默认 Cardinal 工具集说明 search_docs/read_doc，不向显式工具列表暴露未提供工具。
5. 保留 memory 为非可信事实、不能修改权限或安全规则的边界。

未修改解析器、检索算法、判分门槛、课程测试、权限及 deny rules，未写入任何配对标准答案。

## 通过不等于所有记忆行为完美

最终三个配对均被课程检查判为正确。但复查六个会话发现：

- the-spec 第一会话仍只有口头确认，没有 remember；第二会话 recall 返回空，之后靠文档搜索答对。因此这个配对不能作为成功跨会话使用记忆的因果证据。
- my-team 实际发生 remember → 新会话 recall → 文档查询，回答 Grace Nwosu。
- cost-center 实际发生存储与新会话 recall，回答 CC-8812；第一会话有重复 remember 调用，存在效率问题。

目前达到单文件评分门槛，仍应如实记录未持久化与重复写入问题。后续若要求每个配对都证明记忆必要，应增加无共享 memory 的对照与行为断言，而非只看最终答案字符串。当前不扩大实现范围。

## 保存的证据

项目根目录为 `readings/assignments/hw1-harness`：

- `runs/memory-live-20261027-trace/calls.jsonl`、`sessions.json`：初次失败的缓存重放轨迹。
- `runs/memory-live-20261027-fixed/`：第一轮修复的调用与会话轨迹。
- `runs/memory-live-20261027-final/calls.jsonl`、`sessions.json`、`result.json`：最终通过版本的完整调用、六次会话及退出码。
- 对应目录 `tmp/test_live_paired_sessions0/` 保存测试 memory 文件。

Live 调用通过运行时包装记录，未改课程测试；完整运行所有三个 PAIRS，没有切片。

最终模拟用户评测、五类本人亲测、两份提交 PDF、ZIP 与正式提交仍未执行。
