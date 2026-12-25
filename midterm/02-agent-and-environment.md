# 2. Agent 与环境

状态：**最小管线已运行；正式模型未运行**

| 字段 | 内容 |
|---|---|
| Agent 名称／版本 | 本地 fixture agent（raw-trace-0.1）；正式题面指定 mini-SWE-agent（仓库 `pinned_agent.py`） |
| 提示词版本 | 任务 request 原文，冻结于 `03-tasks.json` |
| 模型与参数 | 本轮无外部模型；judge `model=UNCONFIGURED`, `temperature=0.0` |
| 工具与权限 | 仅本地文件读写；网络关闭（设计约定） |
| 环境镜像／依赖 | Python 3 标准库；官方正式环境为 Harbor 0.18.0 / Docker |
| 固定随机种子 | 不适用：本地 scorer 无随机性 |
| 成本／限额 | 本轮无 API 成本；每任务 8–10 steps、30s |

保存环境指纹、依赖锁定文件和启动命令；模型名称、缓存命中与费用若不可得，明确写未记录。

