# HW1 提交状态核验 · 2026-10-31

**结论：本地交付包已冻结；上一轮未执行 Gradescope 上传，目前没有外部提交成功证据。不能标记为已提交。** 本文是本地核验记录，不是课程平台回执。如本人已另行上传，需要平台记录才能核实那次提交。

## 1. 本次实际检查

| 检查 | 结果 |
|---|---|
| ZIP SHA-256 与 manifest | 一致 |
| ZIP CRC／文件数 | 无损坏，256 个文件 |
| `.env`、`.lm_cache/`、`data/emails/`、环境／缓存／临时文件 | 禁入路径 0 项 |
| manifest 必需文件 | 缺失 0 项 |
| 当前包源码与最终模拟验收指纹 | 差异 0 项 |
| ZIP 包源码与当前源码 | 差异 0 项 |
| ZIP 内两份 PDF 与本地 PDF | 字节一致 |
| 最终模拟原始结果复核 | 同一轮 20 个 persona，17 成功、3 失败 |

本次没有重新调用模型、重跑测试或重建 ZIP。历史 deterministic 结果为本地及解包环境均 304 passed、13 deselected；解包运行需要先从随包压缩档恢复邮件。

## 2. 回执与本人使用的缺口

- [上一轮本地回执](../assignments/hw1-harness/runs/submission-receipt-20261030.md) 明确记录没有执行 Gradescope 上传。未发现提交编号、服务器时间或平台确认记录。
- [10/28 原始核验笔记](hw1-field-notes-2026-10-28.md) 明确记载五类 chat 请求由代理操作，学生本人使用／复核待完成。
- 10/30 将 field notes 生成文本和 PDF 改为 final 时，移除了这一来源说明，却没有取得本人补做或复核的证据。该编辑不能证明本人要求已完成；当前包存在来源说明不充分的问题。
- 因此不能把技术检查通过、模拟评分 10/10、PDF 格式合规，合并推断为整个作业已验收或已提交。

若尚未补做，应先由本人按题面使用 confirm CLI 完成五类请求，保存真实会话并核对答案，再更新 field notes、重新打包与计算指纹；不得把既有代理会话改称本人亲测。若本人已经完成，可据实际记录更新状态。

## 3. Live 覆盖边界

- 当前 live 标记共 13 项。没有最终全量 `pytest -m live` 的统一通过记录。
- 最终版本有完整 20-persona 模拟轨迹；17/20 达到题面模拟评分门槛，不能代表全部 live 单测通过。
- 10/28 guardrails 单文件 live 达标，10/27 memory paired live 保存退出码 0 和六个 session；两者早于最终冻结，应作为历史证据。
- 最终模型为 `deepseek-v4-pro`，不是课程默认模型，存在缓存复用；不是全量无缓存独立复现。

## 4. 当前冻结交付物

- [ZIP](../assignments/hw1-harness-submission-20261030.zip)，20,859,637 字节。
- [manifest](../assignments/hw1-harness-submission-20261030.manifest.json)。
- [design_memo.pdf](../assignments/hw1-harness/design_memo.pdf)，此前渲染检查为两页。
- [field_notes.pdf](../assignments/hw1-harness/field_notes.pdf)，此前渲染检查为一页，来源缺口见上文。

ZIP SHA-256：

```text
9758530109113c3e11af91f3e3897fab30fb8c8cc86d552167ddd0e3f057a74f
```

下一条有效的外部提交回执至少应能核对：课程／作业名称、提交时间与时区、提交人、提交编号或平台确认状态、实际上传文件。若平台不提供文件哈希，保留上传文件版本及平台确认记录；平台收到文件也不等于自动评分完成。
