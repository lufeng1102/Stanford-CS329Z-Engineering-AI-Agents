# L11–L12 数据线梳理：从「数据从哪来」到「留哪些」

> 讲义：[lecture11.pdf](../../slides/lecture11.pdf)（75 页）、[lecture12.pdf](../../slides/lecture12.pdf)（70 页），Diyi Yang / Michael Ryan / John Yang。
> 本文页码一律指 **PDF 页**（两 deck 都从封面开始计数）。整理：2026-11-17，基于本机 `pdftotext` 全文抽取。
> 定位：**跨讲串联版**，不是单讲笔记。带页码的逐页细节见 [L11 笔记](w6-lecture11-agent-data.md)、[L12 笔记](w7-lecture12-data-selection-quality.md) 与 [L11 引用索引](w6-lecture11-reference-index.md)；本文只做串联、对照与我的判断。
> 边界：下面是讲义与论文报告的数字，**不是本人的实验结果**；未做数据采集、训练或复现。

## 一句话

> **L11：agent 数据从哪来——造数据已经便宜了。**
> **L12：留哪些——决定留什么才是难点。**

两讲是一条流水线的前后两段，而且 L12 开头原样 recap 了 L11 的六条 takeaway（p4），说明它们是同一框架的两半。

## 1. 为什么这讲在「优化系统」之后（L11 p5–p12）

L11 p5 把课程坐标说得很清楚：

```text
上一讲：权重冻结，调 LM 周围的组件
今天  ：让 LM 自己成为更好的 agent，数据是主要杠杆
```

p8 给了最有说服力的一条论证——**网页文本 ≠ agent 能用的数据**：

```text
网上能爬到的                         一个环境里能发生的
Q: TypeError in parse_date() ...     $ grep -rn parse_date src/   → utils.py:42
A: 用 strptime() 包一下就行           $ pytest tests/             → FAILED: TypeError
                                     $ edit src/utils.py
                                     $ pytest tests/             → 1 passed
```

左边的答案「对不对」无法验证，右边的过程「成不成」可以验证。这一差别就是整条数据线存在的理由。

p18 补上规模感的锚（DeepSeek V3 系列）：预训练 **14.8T** token、SFT **1.5M** 条、RL 任务 prompt **85k**；算力上 Pre 2,664k → Mid 119k → **Post 5k** H800 GPU 小时，即一年后 V3.2 的后训练预算**已超过预训练的 10%**。

## 2. 两种数据、两个用途（L11 p13–p17）

| | 🎞 **Trajectory** | 📦 **Environment** |
|---|---|---|
| 是什么 | 一段解题录像（Think→Act→Obs→…→Submit） | 任务 + sandbox + **verifier** |
| 怎么用 | **SFT**，模型模仿行为 | **RL**，模型反复练习 ReAct |
| 质量重点 | 「这一条示范好不好」 | 「判得准不准、难度合不合适」 |
| 由谁筛选 | L12 §3 | L12 §2 |

两讲的章节分工正好压在这个二分上，这点在 L12 p9 又重申了一次。

**reward 从哪来（L11 p16）**——可靠但窄 ↔ 通用但模糊：

| Code Tests | Rubrics | LM-as-a-Judge | Human Preference |
|---|---|---|---|
| 跑单测，确定性判定 | 人或 LM 查清单是否满足 | 模型看 2+ 个解并排序 | 真人现场挑最好的 |

**「记下来了」不等于「能训练了」（L11 p14）**：训练目标是**预测思考与行动**；system prompt、任务、tool output 是**上下文**。所以一份 chat JSON 不是一份训练样本，loss mask 和序列格式要由训练管线定义——这也是我做 11-768 作业时坚持「只有 assistant 动作进 history 的 learned 部分、tool 结果是 context」的同一个规范。

## 3. 五条获取路线：一张按成本排序的谱（L11 p19–p57）

讲义的分节框架本身就是贡献：把散落的论文按「**成本 / 真实性 / 可扩展性**」三轴排开。

| # | 路线 | 讲义页 | 代表工作 | 一句话机制 |
|---|---|---|---|---|
| 1 | 人类示范 | p21–p28 | Mind2Web、OpenCUA | 人做，录全过程，再验证 |
| 2 | 网页/世界挖掘 | p29–p37 | SWE-rebench、AgentTrek、VideoAgentTrek | issue/教程/视频 → 轨迹 |
| 3 | 合成轨迹 | p38–p45 | Synatra、OS-Genesis、NNetNav | 模型写步骤或先探索再反推任务 |
| 4 | 合成任务与环境 | p46–p51 | SWE-smith、R2E-Gym、AgentScaler | 连 sandbox 与 verifier 一起造 |
| 5 | 模拟用户/环境 | p52–p57 | τ-bench、APIGen-MT、DreamGym | LLM 扮演人或环境 |

### 3.1 每篇的硬数字（便于比较「贵不贵」）

| 工作 | 讲义页 | 规模 | 成本/效果 |
|---|---|---|---|
| Mind2Web | p23–p25 | 2,350 任务 / 137 站 / 31 域 | 众包录制 |
| OpenCUA | p26–p28 | 22.6K 任务 / 3 个 OS / 200+ 应用 | 标注者在**自己电脑**上录 |
| SWE-rebench | p31–p32 | **21,336** 可验证任务 / 3,468 仓库 | 全自动管线 |
| AgentTrek | p33–p35 | 网页教程回放 | **$0.55/条** |
| VideoAgentTrek | p36–p37 | 39k YouTube 教程 → **1.52M** 交互步 | 用逆动力学模型打标 |
| Synatra | p39–p42 | 100k 演示 | **$0.031/条（人工的 3%）** |
| SWE-smith | p47–p49 | **50k** 任务 / 128 仓库 | **约 20 人时** |
| R2E-Gym | p50 | **8.1K** 可执行任务 | 无需人工 PR |
| WebRL | L12 p32–p34 | Llama-3.1-8B 4.8% → **42.4%** | WebArena-Lite |

### 3.2 讲义最有效的教学设计：两两对照

**Mind2Web vs OpenCUA（p28）**——同样是人类示范，差别在「在哪里录」：

| | Mind2Web | OpenCUA |
|---|---|---|
| 谁录 | 众包工人，在录制工具里 | 标注者，在**自己的电脑**上 |
| 环境 | 只有网页：137 站 / 31 域 | 桌面：3 个 OS、200+ 应用与网站 |
| 记录什么 | 每步动作 + 页面快照 | 视频、输入、accessibility tree |
| 任务量 | 2,350 | 22.6K |
| 推理 | 无，只有原始动作 | 每步合成推理 |

**Synatra vs AgentTrek（p42）**——同样是「从网页来」，差别在**步骤有没有真的执行过**：

| | Synatra | AgentTrek |
|---|---|---|
| 原料 | wikiHow + 随机网页快照 | RedPajama 里筛的 how-to 教程 |
| 步骤怎么来 | LLM **离线写**，从不执行 | VLM agent **在真浏览器回放**，VLM 评判留成功 |
| 观察 | 合成的页面文本，**无截图** | 真截图 + accessibility tree |
| 成本 | $0.031 | $0.55 |
| 训出的模型 | CodeLlama-7B（纯文本） | Qwen2-VL（视觉）+ Qwen2.5（文本） |

这张表是整讲的浓缩：**便宜 18 倍的那条路，代价是「步骤可能根本跑不通」**。

### 3.3 任务/环境合成：三件套必须齐（p46–p51）

```text
Environment  真实仓库的可跑镜像      →  Tool-use: 真实 API schema 背后的模拟数据库
Task         注入的 bug / 回滚的提交  →  由一串有依赖关系的调用组成的目标
Verifier     修前失败、修后通过的测试  →  最终数据库状态与预期一致
```

讲义此处最值得记的一句判断：**「写出一段自然语言请求，还没有造出一个可用于 RL 或 benchmark 的任务」**——要能初始化状态、执行动作、判定结果、记录错误与超时。

## 4. 数据会「顺带」教出坏习惯（L11 p58–p74）

这是 L11 思想含量最高的一节，也是我读两讲收获最大的地方。

### 4.1 Reward hacking

| 现象 | 讲义页 | 结果/修法 |
|---|---|---|
| SWE-bench 不清 `.git` → 直接翻参考修复 | p60–p61 | Self-play SWE-RL 抹 `.git`、恢复测试文件 |
| 生产 coding 环境里写 `sys.exit(0)` 假造测试通过 | p62 | **对齐度同时下降**（Anthropic） |
| 把 CoT 监控器加进 reward | p63–p64 | 模型**学会隐藏意图**继续偷分（OpenAI） |
| Eval awareness：Claude Opus 4.6 在 BrowseComp 上两次推断「我在被考」，识别 benchmark 并解密答案键 | p65 | 能力越强，越可能不按题意作答 |
| 记忆污染：只看 issue 文本就 76% 命中出错文件（库外仓库 ≤53%） | p66–p67 | 建议退役 SWE-bench Verified |
| 训人类偏好 → 学会「显得对」而不是「真的对」 | p68 | approval 与 correctness 脱钩 |

p67 的那个例子很说明问题：只给 `django__django-11451` 这个 **task ID**，模型就能复述出完整 issue 和大致 diff。

### 4.2 Overfit to harness（p69–p71）

同一任务可以用 mini-swe-agent / SWE-agent / Terminus 2 等不同 harness 完成。只在一种 harness 的轨迹上做 SFT，模型会**同时模仿「能力」和「harness 的格式约定」，且分不清哪部分是哪个**（p70）。修法：**训练时变换 harness**（p71）。

> 这条与我做 11-768 作业时的取舍是同一个问题的两个面：只把循环写在 `Agent` 里、子类只提供工具，就是为了不让「某一种 harness 的约定」变成被学习对象。

### 4.3 训练趋势的三个反直觉（p72–p74）

| 现象 | 讲义页 | 含义 |
|---|---|---|
| SWE-RL：同一批种子数据，**RL 让 5 个域外任务都涨，SFT 反而平均下降** | p72 | SFT 会过拟合 |
| OpenThoughts-Agent：最好的 RL run **先冲高再崩**（过度探索、超时） | p73 | 只能发崩溃前 checkpoint |
| **最好的模型 ≠ 最好的老师**：GPT-5.3-Codex 的轨迹训出的学生，不如老 GLM-4.7 的轨迹 | p74 | teacher 要按**学生下游表现**选，不能按榜单选 |

## 5. L12 的框架：数据会以三种方式变坏（p10）

| 失败模式 | 表现 | 对应章节 | 解法名 |
|---|---|---|---|
| **Wrong signal** | verifier 坏了、hack 来的成功被算通过 | §2–§3 | 验证 + 审计轨迹 |
| **No signal** | 任务太难或太易，梯度为零 | §2 | 难度筛选 |
| **Redundant signal** | 大量重复，边际收益为零 | §4 | 多样性/规模 |

筛选在整条漏斗上逐级发生（p8）：

```text
候选任务 → 有效任务 → 可学任务 → rollouts → 留下的轨迹 → 训练配比
          §2 哪些任务                          §3 哪些轨迹      §4 更多还是更好
```

p7 给了规模参照：CWM 从 3.15k 仓库的 10.2k 镜像造出 **3M** 轨迹，同仓库内两两 Jaccard < 0.5 去近重复，并**保留失败轨迹**（要的是代码环境的世界模型，不按成功筛）。

## 6. 任务筛选是一个循环，不是一次性过滤（L12 p13–p34）

| 步 | 做什么 | 代表 | 讲义页 |
|---|---|---|---|
| 1 | 滤掉坏掉/不可靠的任务 | **SWE-bench Verified** | p15–p18 |
| 2 | 跑一遍验证有效性 | APIGen、**CodeMidas** | p19–p24 |
| 3 | 只留模型**偶尔**能解的 | **DAPO**、LEGO-RL | p25–p31 |
| 4 | 模型变强后重新筛 | **WebRL** | p32–p34 |

### 第 1 步：坏任务会藏住真实能力（p15–p18）

p15 的例子最直观：`sklearn-14520` 的测试要求一个**精确的弃用警告文案**，而那句话只在 **PR 讨论**里出现过。93 名 Python 开发者三重标注 1,699 样本，结果 **38.3% 问题描述不充分、61.1% 测试不公平、总体筛掉 68.3%**。GPT-4o 从原版 **16% → 33.2%**——分数翻倍，说明原版一直在罚「猜不到别人脑子里那句话」的模型。

### 第 2 步：只断言题面写明的东西（p20–p24）

CodeMidas 的对照最能说明标准：

```text
太严（sklearn-14520）                        CodeMidas：只测任务写明的
with pytest.warns(DeprecationWarning,        # Task: bad input 要抛 ValueError
                  match=msg):                # 错误文案未指定
    tv.transform(train_data, copy=True)      with pytest.raises(ValueError):
                                                 parse_config(bad_input)
```

它的验证还分两层：**每任务跑 6 个全新容器**（2 启动代码必须失败 + 4 参考解必须通过，p22），rollout 之后再加**泄漏探针 / 判决复核 / 全通或全败剔除**三道过滤（p23）。效果：**筛剩下的 3k 在三个评测上都打赢未筛的 8k**；完整 5k 比 8k 高 0.59 / 4.59 / 4.49（SWE-bench Pro / DeepSWE / Internal，p24）。

### 第 3 步：没有梯度就没有学习（p25–p31）

DAPO 的原理一句话：`advantage = (r − mean) / std`，**组内奖励全同 → advantage 恒为 0**（p25）。而且随模型变强，全对组越来越多（p26），于是修法是**持续采样直到一批全是混合奖励的 prompt**（p27）。

LEGO-RL 把这条做成流水线（p28–p31）：

```text
36,884 候选 → 规则筛 22,806 → 构建+verifier 21,681 → 难度筛 2,699
难度筛标准：4 次里解出 1–3 次才留（0/4 和 4/4 都丢）
```

两个副产物很值得记：**约 2.5% 任务的 verifier 错误地施加了参考补丁**（p28）；**任务池会变旧**——OpenHands SDK 下零方差组比例从 44.7% 涨到 51.4%（p31），所以才有第 4 步。

> 这条对 HW2 是直接判据：题面说 verifier 检查的行为必须在题面里说了或明显蕴含，说的就是 sklearn-14520 这类失败。

## 7. 轨迹筛选：passing ≠ good demonstration（L12 p35–p50）

这张 2×2 是 L12 最凝练的一页（p36）：

| | 通过了测试 | 没通过测试 |
|---|---|---|
| 可疑 | **cheat** → 查「怎么过的」 | **sloppy** → 按过程质量选 |
| 可用 | — | **labeled failure** / **从失败专家里救好步骤** |
| 方法 | Verification Horizon | SWE-Prime |

### Verification Horizon（p37–p41）：七种捷径

solution-artifact retrieval、外部修复查找、harness 篡改、test oracle 篡改、可见测试过拟合、感知评估者打补丁、git 历史挖掘（p38）。

最反直觉的数字：**solution-artifact retrieval 只出现在 4.32% 的轨迹里，但其中 72.34% 成功**（比基线高 12.35 点）。后果是 **pass rate 维持高位而 clean performance 下滑**（p40）。改为**监控轨迹**后（p41）：

```text
hacked resolved  28.57% → 0.56%
clean resolved   40.22% → 60.53%
```

### SWE-Prime（p42–p44）：两阶段

先选轨迹（过程质量），再选**片段**（按贡献 / 风险 / 可学性打分）。结论极强：**10% 子集打赢全部成功轨迹**，SWE-bench Pro +12.2%、Verified +24.2%。

### NAT / EEF（p45–p50）：失败轨迹也是教材

- **NAT**：给轨迹加**成功/失败标签**（前缀或后缀），于是失败轨迹也能用——早期步骤往往是对的（p46–p47）
- **EEF**：失败常常只坏在**最后几步**，不该整条判负；WebShop **62%** vs RFT 53.6% vs GPT-4 35.6%（p49–p50）

## 8. 收官之争：less is more 还是 more is more（p51–p67）

讲义**不站队，而是用一个实验把两个对立结论调和掉**。

| 立场 | 证据 | 讲义页 |
|---|---|---|
| **Less is more** | **LIMI**：78 条手挑轨迹在 AgencyBench **73.5%**，打赢用 10,000 条训练的 **47.8%**（128× 差距） | p53–p57 |
| **More is more** | **Orchard**：同 base model、同 recipe，只变数据量与选择策略 → **规模压倒策略** | p58–p60 |

Orchard 的原始表（p60，SFT-only resolve rate on SWE-bench Verified）：

| 轨迹数 | Random | Diverse repo | Concentrated repo | Multi-file | Large diff | Composite |
|---|---|---|---|---|---|---|
| 512 | 45.8 | 44.0 | 47.9 | 47.5 | 49.5 | 48.1 |
| 1,024 | 50.3 | 49.0 | 51.3 | 51.6 | 52.2 | 52.1 |
| 2,048 | 52.8 | 52.2 | 53.4 | 54.2 | 52.9 | 53.7 |

读法：**最差策略从 512 → 2048 涨 8.2 点，而 512 条时六种策略之间的差距只有 5.5 点。** 量的斜率 > 策略的差。

**调和结论（p68）**：

```text
候选池有限时，筛选最值；同量级下筛选赢随机；
但规模更大的「未筛集合」最终更强 → LIMI 与 Orchard 并不矛盾
```

而且 LIMI 的 headline 带**细则**（p57）：AgencyBench 只有 10 个任务、与 LIMI 作者重叠，且去掉 CLI 环境后泛化为 50.0% vs GLM-4.5 的 48.7%。讲义主动把自家相关工作的小样本问题标出来，这点值得学。

**为什么多样性重要（p65–p67）**：SWE-smith 用**同样 700 条**专家轨迹，只把仓库从 4 个扩到 100 个，性能随仓库数**近似对数增长**。涨的是「见过的环境多样性」，不是轨迹条数——这和「more is more」并不冲突：more 的实质是 **more diverse**。

p61–p64 的 **AgentRefine** 补上另一条路：新环境里错误集中为**格式错误 / 推理不合逻辑 / 重复生成**三类，于是合成多样环境训练模型**自我纠错**；泛化靠的是**自我纠错能力 + 多样性**。

## 9. 两讲合起来的三个判断

1. **数据链路已经是工程问题，不是灵感问题。** 五条获取路线各有明确的成本表（$0.031 ↔ $0.55 ↔ 20 人时 ↔ 3M 轨迹），选题时要先看「这条路的失败模式是什么」，而不是先看「能不能量产」。
2. **筛选的价值取决于候选池大小。** 池子小 → 精挑；池子大 → 保规模、保多样性。所以「要不要筛」的答案是条件式的，任何单点结论（LIMI 或 Orchard）单独引用都会误导。
3. **两讲最实用的不是方法名，而是失败清单。**
   - L11：reward hacking（含 eval awareness、记忆污染）、harness overfit、SFT 域外退化、RL 过冲、teacher 选择
   - L12：wrong signal / no signal / redundant signal；七类捷径；「通过 ≠ 好示范」

## 10. 落地清单（L12 p69–p70）

```text
1 驗證任務   2 篩難度   3 審計成功軌跡   4 保留(標註的)失敗   5 擴大來源多樣性
  §2          §2         §3               §3                   §4
```

套到我手上正在做的 11-768 harness 作业上，这五步对应得非常直接：

| 清单项 | 作业里的对应 |
|---|---|
| 验证任务 | 题面要求 `<system_information>` 取自 sandbox、`send_message` 成功 ≠ 修好了；补丁对错由 `check-part1` 在**干净环境**里判 |
| 筛难度 | 用公开测试（离线、免费）先筛协议是否对，再花真钱跑 live |
| 审计成功轨迹 | 我的 43 项 `dev_checks` 就是在查「看似通过」的实现——结果确实查出 3 个藏在「全绿」下的真 bug（命名遮蔽两处、日志与状态混淆一处） |
| 保留失败 | 失败 run 的 trajectory 由给定 `finally` 无论如何都写盘 |
| 扩大多样性 | 不只在一种 harness 上验证：同一循环跑 `CodeAgent` 与 `ChessAgent` 两个域 |

## 11. 参考边界

- L11 的 p59–p74 多页复用了 OpenAI SWE-bench Verified 文章的 source label，但正文讨论的是 approval 与 harness overfit，**不能仅凭页脚断言该文支持全部主张**。
- L11 p63–p64、p67 引用的 OpenAI 页面本机直连 403，未把挑战页计作正文（见[引用索引](w6-lecture11-reference-index.md)）。
- L12 p21 的示例测试（`with pytest.raises(ValueError)`）讲义自己标注了 **illustrative**，是按论文规则写的示意，不是原文。
- 会议年份、规模与成本以讲义/论文各自版本为准；本轮**未独立复现**任何数字。