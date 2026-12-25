# 8. 中期 demo video／脚本

状态：**脚本已冻结；素材已运行；视频尚未录制**

**P0 证据边界更正**：本视频只能演示固定 artifact 的 scorer 回放。`trace.json` 是 `make_fixtures.py` 编写的事件，不是真实 Agent 工具执行；`max_steps` 是构造值。完整任务的可判定性门禁尚未通过，见 [13-swe-smith-decidability.md](13-swe-smith-decidability.md)。

目标时长：**约 4 分钟**。录屏只使用仓库根目录终端和编辑器，不启动完整 Harbor、Docker 或外部模型。录制前先把终端窗口放在仓库根目录，字体保持可读，并关闭无关通知。

## 录制前固定检查（不计入视频）

```bash
cd /Users/lufeng/Workspace/learn/webook2/podcasts
python3 'courses/核心/CS329Z/midterm/04-scorer/run_smoke.py'
cat 'courses/核心/CS329Z/midterm/09-demo-evidence/smoke-result.json'
```

应看到 T02 为 `pass / 1.0`，T03 为 `fail / 0.0 / ASSERTION_FAILED`。如结果不同，停止录制并保留错误输出，不用手工修改结果。

## 分镜与口播

| 时间 | 画面／动作 | 口播要点 | 证据定位 |
|---|---|---|---|
| 0:00–0:30 | 打开 `03-tasks.json`，定位 T02、T03 | “这是 HW2 中期最小切片。每个任务冻结 request、environment、stopping criteria、artifact 和 scorer；本 demo 只验证本地确定性管线。” | `03-tasks.json` |
| 0:30–0:55 | 打开 `04-scorer/code_scorer.py`，展示 `SCORER_VERSION` 和 `check_one` | “scorer 不调用模型，只读取 attempt manifest 和 artifacts；输出 pass/fail、分数、失败码和哈希证据。” | `code-scorer-0.1.0` |
| 0:55–1:10 | 运行 `python3 .../run_smoke.py` | “现在从固定 fixture 重放一次 smoke。脚本写出预设 artifact 和事件后运行 scorer，没有实际执行 CSV 读取或 Agent。” | `12-smoke-replay.md` |
| 1:10–1:55 | 展示 T02 终端结果，再打开 `T02.../trace.json` | “这是 artifact 评分的 happy path。两条事件、exit_code=0 和 success 都是构造数据，用来演示证据格式；不代表 Agent 实际完成了这两步。” | `T02-csv-summary-pass/trace.json` |
| 1:55–2:25 | 打开 `T02.../artifacts/summary.json` 和 `code-score.json` | “scorer 逐项核对 rows=3、total=12、mean=4.0，三项都通过，因此分数为 1.0。” | `T02.../code-score.json` |
| 2:25–2:55 | 打开 `T03.../trace.json` 和 `config.json` | “这是注入的错误 artifact：debug 仍为 true。max_steps 是 fixture 标签，不表示真实达到预算，尚无 runner 计步证据。” | `T03-config-repair-fail/trace.json` |
| 2:55–3:25 | 打开 T03 `code-score.json`，放大 actual/expected | “失败不是文件缺失，也不是进程崩溃；actual 的 debug=true 与 expected 的 false 不一致，评分器给出 ASSERTION_FAILED 和 0.0。” | `T03.../code-score.json` |
| 3:25–3:45 | 打开 `run-manifest.md` 和 `smoke-result.json` | “manifest 记录版本、Python、平台、任务集合、命令和哈希；第二次 smoke 与第一次逐字节一致。” | `run-manifest.md`；`smoke-result.json` |
| 3:45–4:10 | 打开 `judge.json` 任一份 | “judge 接口也已冻结，但本轮没有 LLM 响应，所以明确记录 not_run，不把 judge 当作确定性真值。” | `judge.json` |
| 4:10–4:30 | 打开 `13-swe-smith-decidability.md` | “重放一致不等于评分正确。P0 审计发现误接收、误拒和 fail/1.0；下一步先补输入、预算 runner 和 verifier 校验，再做正式模型实验。” | `13-swe-smith-decidability.md` |

## 可直接朗读的开场

> 这次 demo 展示 CS329Z HW2 的固定 artifact 评分回放。我们用一个正确 artifact 和一个错误 artifact 演示确定性 scorer，保留真实评分器输出；事件轨迹由 fixture 脚本编写。任务输入和停止条件还未接入实际 runner，因此不把这次 smoke 当作真实 Agent 能力。

## 可直接朗读的收尾

> 这两个固定 artifact 分别得到 1.0 和 0.0，重复评分的 JSON 相同。但 P0 审计还发现其他反例，所以评分正确性门禁尚未通过。judge 保持 not_run。我们先补输入、runner 限额和 verifier fidelity，再进入 Harbor、oracle 和正式模型尝试。

## 录制验收

- [ ] 时长在 3–5 分钟内，且包含 T02 happy path 和 T03 失败案例。
- [ ] 画面读得到 `pass/1.0`、`fail/0.0`、`ASSERTION_FAILED` 和 `max_steps`。
- [ ] 展示一次 `run_smoke.py` 命令和一次 manifest／哈希证据。
- [ ] 明确说出 judge 是 `not_run`，没有把 smoke 说成正式 HW2 成绩。
- [ ] 说明事件是 fixture、未真实执行 Agent；补充 P0 发现的评分缺口。
- [ ] 录制文件名、时长、分辨率和 SHA-256 在录制后追加到 `run-manifest.md`。

