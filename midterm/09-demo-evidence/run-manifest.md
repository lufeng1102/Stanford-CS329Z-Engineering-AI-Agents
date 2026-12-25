# 9. Demo 运行清单

状态：**artifact scorer 已运行；fixture 事件非真实 Agent 轨迹**

| 字段 | 值 |
|---|---|
| run_id | `midterm-minimal-2026-11-04` |
| 日期／时区 | 2026-11-04 America/New_York |
| commit／源码指纹 | 官方 harness `be78339f6e74d58cd426f272f61885d619f6edd1`；本地 scorer `code-scorer-0.1.0`（`code_scorer.py` SHA-256 `02eecbb0d8a643f8e3a4e299edd1b5d244abafcfc76fe75a1bae017e4a5a9b49`），judge `minimal-judge-0.1.0`（SHA-256 `187f58877914cb1f5a7ca1a65d706191df1da5d14c96ec4a58b8495d58172a59`） |
| 环境指纹 | macOS；Python 3.14.7；标准库；network=off（设计约定） |
| Agent／模型版本 | fixture agent `raw-trace-0.1`；无外部模型 |
| 命令 | `python3 04-scorer/make_fixtures.py`; 逐任务运行 `code_scorer.py`; 运行 `minimal_judge.py` |
| 任务集合 | T01/T02/T03（dev），T04（test） |
| 结果摘要 | 全量最小切片 code: 3 pass / 1 fail；一次 smoke（T02+T03）为 1 pass / 1 fail；judge: 4 `not_run`（无 API 响应） |
| 轨迹路径 | `traces/` |
| 截图路径 | `screenshots/` |
| 视频状态 | 脚本已冻结；尚未录制视频 |
| 视频脚本 | [08-demo-script.md](../08-demo-script.md) |
| demo 片段 | 0:00 schema；0:55 smoke；1:10 T02 happy path；2:25 T03 failure；3:25 manifest；4:10 limitations |
| 证据来源更正 | `make_fixtures.py` 直接写出 artifact 和事件；未执行 CSV 读取/配置修复 Agent，也未实际触发 step 限额 |
| P0 审计命令 | `python3 04-scorer/audit_decidability.py`（在 midterm/ 下） |
| P0 审计结果 | 10 个注入探针 / 20 次 scorer 调用；全部两次字节一致；6/10 符合审计期望；另 1 个 status/reward 不一致 |
| P0 证据 | [audit-result.json](decidability-v1/audit-result.json)；[四元组与验收门禁](../13-swe-smith-decidability.md) |
| P0 结果 SHA-256 | `67cf2619654f2f0a678a5fb24aa9a3a23e674cba30b6d908666d44424d9c3e4a`；整轮再次重放结果字节一致 |
| P0 审计脚本 SHA-256 | `587d09dff947f0552bae6bc9c2aa7a320d0149efca63fc44378cb2af10683b5a` |
| 完整任务是否可判定 | 未通过：缺输入资产、runner 预算执行与 verifier fidelity；旧分数只描述固定 artifact |

每条轨迹须能从 manifest 反查到输入、输出、评分器版本和停止原因。

重放检查：T02 scorer 输出与保存的 `code-score.json` 通过 `cmp`，SHA-256 均为 `2e58b1151132585b3260c6e0c1cc7a766322ab17f61f8e4732cbe16d5dabd2f7`。

任务 schema SHA-256：`9db594d180c77f88fb39ab66f399599e5b9eaeb311fc137af4a493617da91a21`；handout PDF SHA-256：`294491b79a0f8b76f3db7293dcc2ae147a0573a6368693799b7f162552b743b5`。

独立 smoke 回执见 [12-smoke-replay.md](../12-smoke-replay.md)；其结果文件 SHA-256 为 `6b5ea2d443169dc984fe65f336f90d6bacf5a2f8831159e8eb6994686107283a`。

录制回执字段在视频实际生成后补写；在此之前不把“脚本已验证”表述为“视频已录制”。

