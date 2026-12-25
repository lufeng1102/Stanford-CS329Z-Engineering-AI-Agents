# 12. 可重放 smoke、版本与失败分类

状态：**已运行；结果可重放**

P0 复查补注：本 smoke 重建的是脚本构造的 artifact/事件，不会实际读取 CSV 或执行配置修复。字节一致证明确定性，不证明 verifier 正确或真实能力；已发现的问题及补充四元组见 [13-swe-smith-decidability.md](13-swe-smith-decidability.md)。

## 重放命令

从仓库根目录执行：

```bash
python3 'courses/核心/CS329Z/midterm/04-scorer/run_smoke.py'
```

命令会重建固定 fixture，然后用同一份 `03-tasks.json` 依次评分一个通过样本和一个失败样本；不调用 Docker、Harbor 或外部模型。完整 JSON 结果保存在 [smoke-result.json](09-demo-evidence/smoke-result.json)，标准输出副本在 [smoke-result.stdout.json](09-demo-evidence/smoke-result.stdout.json)。

## 本次结果

| task | 轨迹 | code status | score | failure code |
|---|---|---:|---:|---|
| `T02-csv-summary` | `T02-csv-summary-pass` | `pass` | `1.0` | — |
| `T03-config-repair` | `T03-config-repair-fail` | `fail` | `0.0` | `ASSERTION_FAILED` |

重放第二次后，`smoke-result.json` 与第一次逐字节一致；SHA-256：`6b5ea2d443169dc984fe65f336f90d6bacf5a2f8831159e8eb6994686107283a`。

## 版本与指纹

| 项目 | 值 |
|---|---|
| smoke | `smoke-0.1.0` |
| scorer | `code-scorer-0.1.0` |
| scorer 源码 SHA-256 | `02eecbb0d8a643f8e3a4e299edd1b5d244abafcfc76fe75a1bae017e4a5a9b49` |
| task schema SHA-256 | `9db594d180c77f88fb39ab66f399599e5b9eaeb311fc137af4a493617da91a21` |
| Python | `3.14.7` |
| 平台 | `macOS-27.0.1-arm64-arm-64bit-Mach-O` |
| 外部模型 | 未使用 |
| 官方 harness commit | `be78339f6e74d58cd426f272f61885d619f6edd1` |

## 失败分类

| failure code | 判定条件 | 本次是否观察到 | 证据／处理 |
|---|---|---:|---|
| `ASSERTION_FAILED` | artifact 存在且可解析，但声明的值或文本断言失败 | 是 | T03 `config.json` 的 `debug=true`，期望 `false`；保留为可解释失败 |
| `NONZERO_EXIT` | attempt manifest 的 `exit_code != 0` | 否 | scorer 会加入失败码并将分数置 0 |
| `TIMEOUT` | attempt manifest 的 `timed_out=true` | 否 | scorer 会加入失败码并将分数置 0 |
| `MISSING_ARTIFACT` | 声明的 artifact 不存在 | 否 | scorer 会加入失败码并将分数置 0 |
| `INVALID_ARTIFACT` | JSON 无法解析、字段缺失或路径越出 `artifacts/` | 否 | scorer 捕获异常并返回失败证据 |

这些 failure code 是评分器协议，不把未观察到的分支写成实验结果。judge 在本 smoke 中没有运行；本结果仅验证确定性 code scorer 和轨迹重放。
