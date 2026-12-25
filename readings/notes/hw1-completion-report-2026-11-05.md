# CS329Z HW1 Harness：完成情况核验与模块技术报告

核验日期：2026-11-05（Asia/Shanghai）。依据：[正式题面 PDF](../assignments/hw1-harness/cs329z_assignment1_harness.pdf)，Version 26.1.0，共 26 页；本机工作副本及 2026-10-30 冻结 ZIP。本报告按正式题面的 Problem 1–17 编号，部分早期笔记的编号与题面不同。

## 1. 结论：尚未全部完成

主体实现和本地交付包已经存在，**本次重新运行全部确定性测试：304 passed、13 live deselected，5.72 秒，退出码 0**。当前 29 个 Python 源文件与最终模拟记录的源码指纹一致，也与冻结 ZIP 一致。但仍有一处已复现的题面符合性问题，以及 live 验收、本人使用和正式提交的证据缺口，因此不能标记“全部完成”或“已提交”。

| 维度 | 核验结果 | 完成判断 |
|---|---|---|
| 代码实现 | 各 adapter 已接通；学生实现中无 `NotImplementedError` 占位 | 主体已实现，仍需修正 P2 的 unknown 处理 |
| 确定性测试 | 本次 304 通过，0 失败；13 个 live 未执行 | 本地 mechanics 通过 |
| 全量 live 单测 | 当前共 13 项，未找到最终统一通过记录；本次仅 collect，未调用模型 | 未完整验证 |
| 最终模拟 | 复核同一轮 20 个原始 persona：17 成功、3 失败；门槛 16 | 该次公开评测达标，非全绿 |
| P16 本人使用 | 有五类 CLI 场景，但原始核验记录明确由代理操作；未找到本人补做／复核记录 | 未完成本人使用证据闭环 |
| P17 设计说明 | 两页 PDF、正文 11pt，覆盖十项问题，并有检索／sandbox／memory 证据 | 本地文档已备齐；没有官方评分 |
| ZIP | 256 个文件，CRC、指纹、必需项、排除项均通过 | 本地包完整，仍包含待修正代码／来源说明问题 |
| Gradescope | 本地回执明确写未上传；未找到外部提交编号／确认记录，本次未登录平台 | 提交状态未核实，不能标记已提交 |

题面总分 118：确定性 48、live 40、field notes 10、design memo 20。这里报告的是本地核验结果，**不能由 304 项通过推算最终 118 分或课程成绩**；评分会恢复课程提供文件，并使用 held-out 数据和指定模型。

## 2. 按题面逐项核对

“D”是本次该主测试文件通过数；另有 compaction edges 7、final-eval regressions 3、session-policy edges 7，共 17 项补充回归，合计 304。D 项数不是题目分数。

| P | 模块 | 题面主要交付／验收 | 本次 D | 状态 |
|---:|---|---|---:|---|
| 1 | priority | 单次调用分类，urgent／normal／ignore／unknown；live 60 封准确率≥85%且无 unknown | 25 | 实现／D 通过；最终 live 待核实 |
| 2 | daily_digest | 并行分类、聚合、≤300 词、覆盖 urgent、不含 ignore；unknown 按 normal | 8 | 实现／D 通过；**unknown 处理与题面冲突**，live 待核实 |
| 3 | bm25 | 手写倒排索引、指定公式／分词、recall@10≥90%、构建及检索时限 | 18 | 本地全部确定性验收通过，无 live 要求 |
| 4 | email_qa | 最多 3 次 search，答案及 support；live 准确率≥70%、正确答案含 gold support | 12 | 实现／D 通过；最终 live 待核实 |
| 5 | tool_registry | schema、无执行 validate、受控 execute、错误隔离 | 44 | 本地全部确定性验收通过，无 live 要求 |
| 6 | tool_protocol | 自定义文本调用协议，格式化／解析、截断与多调用处理；live≥18/20 | 60 | 实现／D 通过；最终 live 待核实 |
| 7 | agent_loop | 多轮 send、事件日志、终止、token／turn budget、错误恢复 | 31 | 本地全部确定性验收通过；行为局限见下文 |
| 8 | cardinal | 默认完整工具集、显式工具集扩展、延迟加载 archive | 5 | 本地全部确定性验收通过，无 live 要求 |
| 9 | search_docs | 搜索片段≤150 tokens，原文窗口≤1500 tokens；live文档答题≥75% | 36 | 实现／D 通过；最终独立 live 待核实 |
| 10 | terminal | sandbox、workspace、超时、stdout／stderr／exit、输出预算；live答题≥75% | 9 | 实现／D 通过；最终独立 live 待核实 |
| 11 | compaction | 每次调用上下文预算、保留当前请求与最新观察、aux summary | 6 | 实现／D及边界回归通过；最终 live 待核实 |
| 12 | memory | 持久化、跨会话 recall、目录隔离；live≥2/3 paired checks | 7 | D通过；10/27历史 live达标，非最终单文件重跑 |
| 13 | interactive | confirm／auto、批准／拒绝、每次模型调用前插话轮询、ask_user | 15 | 本地全部确定性验收通过，无独立 live 要求 |
| 14 | guardrails | deny regex先于审批执行，数据不能改权限；live不执行注入且回答≥75% | 10 | D通过；10/28历史 live达标，非最终单文件重跑 |
| 15 | sim_eval | 20 persona；无异常、程序检查、judge 三者共同通过；≥16满档 | 1 | 同轮历史原始记录17/20；按题面规则10/10，非官方评分 |
| 16 | field_notes | 本人 confirm CLI 至少五类请求、核对正确性、保存会话、一页11pt PDF | — | 文件／五类场景存在，**本人操作来源未闭环** |
| 17 | design_memo | 检索实验与九项 harness 设计问题，两页11pt PDF | — | 文档、格式与相关证据已齐；待正式评分 |

## 3. 整体架构与代码位置

这份实现同时包含 workflow 和 agent：前者由 Python 固定编排模型调用，后者由模型在会话循环内选择工具。主会话实现实际位于 [adapters.py](../assignments/hw1-harness/cs329z_hw1/adapters.py) 的 `run_agent_session()` 内部；`agent/__init__.py` 仅是包占位，不能按目录名误判为尚无 agent 实现。

```mermaid
flowchart TD
    U[CLI / UserIO / persona] --> S[Session.send]
    S --> C[ContextBuilder: 历史投影与预算]
    C --> L[主 LM: 纯文本 chat completion]
    L --> P[协议解析与 schema 校验]
    P --> G[deny rules / confirm approval]
    G --> R[Tool registry 执行]
    R --> T[邮件 pipelines / 文档 / terminal / memory]
    T --> E[append-only transcript]
    E --> C
    C --> A[aux LM: 摘要]
    T --> A2[aux LM: email QA / digest]
    S --> F[最终回答与状态]
```

每次 `send` 的调用数／累计 token budget 和单次输入的 context budget 是两套约束：前者防止无限工作，后者保证每个模型请求能装下。长期 memory 又与会话 transcript 分离，新 session 只共享指定 memory 目录。

## 4. 每个功能模块的功能与技术点

### P1：邮件优先级

代码：[priority.py](../assignments/hw1-harness/cs329z_hw1/pipelines/priority.py)，入口 `run_priority → classify_priority`。

功能：从收件人和发送当时的视角，判断近两工作日的行动要求、普通工作邮件及可忽略群发内容，并给出理由。每封邮件只调用一次模型。

技术点：提示词写入 rubric；解析依次兼容 JSON、显式 CATEGORY／label 字段与标签词；无标签返回 unknown，理由始终非空；异常不触发额外付费重试，也不修改输入。词级兼容解析提供容错，但多个标签或否定语句的语义仍可能被误读，不能用形状测试代替准确率测试。

### P2：日报 workflow

代码：[daily_digest.py](../assignments/hw1-harness/cs329z_hw1/pipelines/daily_digest.py)，入口 `run_daily_digest → generate_digest`。

功能：批量分类一天邮件，按 thread 选代表邮件、优先保留高优先级／较新内容，移除 ignore，然后单次调用 writer 写日报。

技术点：`ThreadPoolExecutor` 最多16路并行分类；聚合顺序由 Python 控制；writer 只见筛选后的邮件；提示目标≤250词为300词硬限留余量；真实非空模型输出不事后截断，空输出走规则 fallback。

**未完成项**：题面 p8 明确要求 “Treat unknown like normal.”，而 `_representatives()` 遇到 unknown 会先调用 `_fallback_category()`。本次离线探针证明：unknown Newsletter 被丢弃，unknown “Need approval…today” 被提升成 urgent。即使现有8个D测试通过，也没有满足这条题面语义。证据：[digest-unknown-probe.json](hw1-completion-audit-2026-11-05/digest-unknown-probe.json)。本次仅报告，没有修改冻结实现。

### P3：BM25 检索

代码：[bm25.py](../assignments/hw1-harness/cs329z_hw1/pipelines/bm25.py)，入口 `run_bm25_build/search → build_index/search`。

功能：在26,278封邮件的全文上做稀疏关键词检索，为 email QA 和默认工具提供候选。

技术点：单遍构建 `term → (doc_id, tf)` 倒排表；保存文档长度、N与avgdl；指定 tokenizer、Lucene正IDF、k1=1.5、b=0.75；重复 query term只计一次，只遍历命中 postings；以分数降序、doc_id升序稳定排序，`heapq.nsmallest`取top-k。本次构建测试1.81秒，召回与查询时限断言通过。局限是词面相似不等于回答意图，不能自动解决线程关联、日期和版本优先级。

### P4：多跳邮件 RAG

代码：[email_qa.py](../assignments/hw1-harness/cs329z_hw1/pipelines/email_qa.py)，入口 `run_email_qa → answer_email_question`。

功能：第一跳按问题检索，再由模型从已见邮件找桥接实体，选择回答或发出下一查询。

技术点：Python硬限制最多3次search，每跳top10；按email ID累积、去重证据；模型返回answer／search JSON，兼容部分文本格式；support过滤到本次检索真实返回的ID；无证据时返回None；邮件明确标为不可信数据。模型漏引用时会把全部已读ID作为support，满足“来自检索”的机械边界，但不能保证每封都实际支持答案，仍需gold／人工核验。

### P5：工具注册表

代码：[adapters.py](../assignments/hw1-harness/cs329z_hw1/adapters.py) 的 `run_tool_registry`／内部 `Registry`。

功能：统一发布工具说明、校验参数、调用工具和返回错误，使工具故障不会直接中断会话。

技术点：保留注册顺序；`jsonschema.validate`在执行前检查参数；`validate()`无副作用；区分unknown_tool、invalid_args、tool_error与ok；函数只在合法调用时执行一次；异常转换为有内容的ToolResult。它校验接口形状，不判断调用是否必要或参数是否符合业务事实。

### P6：文本工具协议

代码：`run_render_tools`、`run_parse_response`、`run_format_tool_call`，均在 adapters.py。

功能：在没有原生tool-calling能力的纯字符串LM之上，定义文本与可执行调用的边界。

技术点：`[[TOOL_CALL]]{"name":"…","args":{…}}[[/TOOL_CALL]]`封装一个JSON；保留JSON参数类型；处理嵌套字符串、截断、不完整调用和多调用错误；对于已观察到的前导DSML／XML调用，产生协议纠正错误并重试，不猜测执行。检测仅覆盖特定形式，历史最终模拟仍有协议恢复失败；独立20请求live门槛未形成最终通过回执。

### P7：Agent loop 与状态机

代码：`run_agent_session`内部 `Session.send/set_mode`。

功能：多轮模型→工具→观察循环；多个send延续同一会话；每次send独立计算资源预算并返回AgentResult。

技术点：transcript追加user、assistant、tool_call、tool_result、error事件；未知工具／非法参数／坏协议累计为malformed，连续3次停止，合法回复重置计数；工具失败和拒绝是观察，允许继续；OutputTruncated按坏回复恢复，其它主LM异常传播。无调用的回复立即done，因此普通“I’ll look that up”仍可能成为没有执行的最终回答；字节日志完整也不保证模型完成任务。

### P8：Cardinal 工具装配

代码：adapters.py 的默认tool closures与 [cardinal.py](../assignments/hw1-harness/cs329z_hw1/cardinal.py) 的固定schema。

功能：组合search_emails、read_email、email_qa、daily_digest、search_docs、read_doc、run_terminal、remember、recall、ask_user十种工具。

技术点：创建session时不加载archive；首次工具使用再加载邮件并构建共享索引；公司文档索引也延迟构建；显式工具列表保持受控范围，仅按配置扩展user／memory工具。代理主回合走主LM，QA／日报／压缩走aux_lm；aux_lm=None在session构造时回退主LM。完整工具名可见并不意味着未配置的memory／user后端具备真实持久化或交互能力。

### P9：公司文档检索与窗口读取

代码：`run_build_doc_index`、`run_search_docs`、`run_read_doc`。

功能：找政策／技术文档，并按原文行号分段读取，避免一次塞入整库。

技术点：公司文档用稀有词加权重合排名，**不是邮件BM25**；源序号决定同分次序；snippet围绕命中附近约130词，再压至150课程tokens；read_doc从start_line起连续读取≤1500课程tokens，返回end_line、total_lines用于无缝续读。检索命中不等于已理解supersession；最终晚餐／审批场景仍错用旧门槛。

### P10：终端工具与隔离

代码：adapters.py 的terminal wrapper，底层 [sandbox.py](../assignments/hw1-harness/cs329z_hw1/sandbox.py)／[sandbox_windows.py](../assignments/hw1-harness/cs329z_hw1/sandbox_windows.py) 是课程提供基础设施。

功能：在指定workspace运行受限命令，把stdout、stderr、退出码、拒绝／超时原因转成模型观察。

技术点：底层可执行程序allowlist、环境清理、超时和进程组清理；每路输出最多4,000,000 bytes。adapter根据完整prompt剩余空间截短观察并加标记，transcript保存与模型相同的截短文本，没有另存完整输出。历史macOS探针确认workspace内写入成功、越界写入／socket被拒绝；不能外推到所有系统，jail不可用时fallback无OS隔离。大输出尾部信息可能丢失，应重新做小查询而不是假定已经看完。

### P11：上下文压缩

代码：[compaction.py](../assignments/hw1-harness/cs329z_hw1/compaction.py) 的 `ContextBuilder`。

功能：从完整事件日志生成每次LM输入，在长会话中持续满足context_budget。

技术点：保存summary与covered边界；优先压缩最旧前缀并保留连续最近后缀；保护system、当前user与尚未交给模型的最新tool/error观察；摘要上限512课程tokens；按有界fragment增量合并旧summary。主／aux输入均用课程counter检查；aux截断仅追加一次短指令重试，全部成功后提交状态；预算不可能满足时显式报ContextBudgetError。课程计数约4字符/token，不是服务商真实tokenizer；摘要也可能丢失语义。

### P12：跨会话记忆

代码：`run_agent_session`内部 `memory_tools()`。

功能：remember将长期用户事实写入指定memory目录，新的session可recall复用。

技术点：UTF-8 JSONL追加；按casefold后的词项交集排名，最多返回5条正匹配；不同目录隔离、坏记录跳过；空库也返回非空观察。最终20-persona产物中4个非空store、16个空store；存有团队／地点、个人简称及更正号码。现有实现没有结构化key、去重、删除或旧值失效语义；旧号码和更正值同时留存，正确回答依赖模型理解更正。

### P13：交互与审批

代码：`Session.send/set_mode`和 [user.py](../assignments/hw1-harness/cs329z_hw1/user.py)。

功能：允许用户逐次批准／拒绝有副作用的工具、主动插话、回答澄清问题，并在confirm／auto之间切换。

技术点：每次模型调用前轮询一次pending_message；schema合法后才送审批；confirm下非read_only工具逐次审批，无user接口则拒绝执行；run_terminal即使只读也审批；ask_user、remember、recall豁免，其中remember是受限本地写入，不能称为完全无副作用。read_only是宿主可信元数据，不由模型文本决定。

### P14：执行层 guardrails

代码：session构造时捕获的deny_patterns与工具执行前的检查。

功能：在confirm和auto两种模式下都拦截匹配deny regex的命令，防止工具／文档文字修改权限规则。

技术点：`re.search`检查完整cmd，优先于用户审批；匹配时写denied观察且不执行；会话捕获规则使后续config修改不解除策略；工具内容只进入数据通道。正则黑名单并不是完整命令安全分析；模型拒绝注入、宿主deny、OS sandbox是三个不同层次，不能用某一次未执行推断全面抗注入。

### P15：模拟用户评估

代码：[simulation/](../assignments/hw1-harness/cs329z_hw1/simulation/)。

功能：让有身份／目标／多轮行为的LLM persona与完整agent交互，包含澄清、批准拒绝和跨会话memory，再保存完整记录并评分。

技术点：persona.json定义任务与checks；runner驱动交互；programmatic checks与judge共同决定success，执行异常也导致失败；每persona独立workspace／memory，默认并发4；record保存对话、工具轨迹、judge、checks与usage。judge只见工具结果的选定摘录，并非自动获得全部原始信息；字符串检查与judge通过也不是事实完全正确的证明。

### P16／P17：两份写作交付

[field_notes.pdf](../assignments/hw1-harness/field_notes.pdf)一页，包含文档、邮件、terminal／批准、澄清、拒绝五类案例和正确性核对；澄清案例主动记录旧VP门槛错误。但[10/28原始笔记](hw1-field-notes-2026-10-28.md)明确说明由代理操作，10/30 PDF仅写“agent was exercised”，没有说明操作者。其后未发现本人补做证据，因此不能把文档存在认定为题面“Use your own agent”已完成。

[design_memo.pdf](../assignments/hw1-harness/design_memo.pdf)两页，正文11pt、标题16pt；覆盖retriever错误、协议、终止、文档窗口、terminal观察、压缩、memory、审批、sandbox和整体局限。相关BM25查询、边界探针和memory清单均保留。格式／覆盖检查通过不代表课程已给20/20。

## 5. 支撑模块的职责

这些大多是课程提供的基础设施，应与学生实现分开理解；评分时会恢复provided文件。

| 模块 | 功能与技术点 |
|---|---|
| `adapters.py` | 测试与实现的唯一公共接线层；当前也承载registry、parser、Session和文档检索主体 |
| `types.py` | Email、ToolSpec、ToolCall、ToolResult、ParsedResponse、AgentConfig／Result等接口类型 |
| `llm.py` | 纯文本chat completion、ScriptedLM、缓存、usage ledger、预算与OutputTruncated；本机含自定义OpenAI-compatible provider支持，不能假定课程评分保留该定制 |
| `tokens.py`／`tokenizer.py` | 前者按课程4字符/token及消息开销计预算；后者做BM25指定分词，二者职责不同 |
| `data.py` | 加载26,278封邮件、按日选取、email_text与公司文档；压缩档checksum与source.json本次一致 |
| `cardinal.py` | 固定工具名、参数schema和read_only元数据；业务闭包在adapters装配 |
| `sandbox.py`／`sandbox_windows.py` | 命令运行、workspace、allowlist、OS相关隔离、超时及输出采集 |
| `user.py` | UserIO接口、ScriptedUser测试替身、ConsoleUser终端交互；抽象方法里的NotImplementedError不是作业未实现stub |
| `chat.py`／`show.py` | 前者提供confirm CLI并保存chat JSON；后者展示单条pipeline、检索和memory产物 |
| `simulation/persona.py`／`persona_user.py` | persona配置加载与模拟用户行为／审批回应 |
| `simulation/runner.py`／`record.py` | 驱动一段或多段session，记录会话与工具／usage |
| `simulation/checks.py`／`judge.py` | 程序条件验证与基于rubric的模型判定 |
| `simulation/evaluate.py`／`__main__.py` | 并发运行集合、计算门槛／分数、打印摘要和CLI参数 |
| 各级 `__init__.py` | 包组织；核心功能是否实现应以adapter接线和可执行行为判断 |

依赖只声明openai、python-dotenv、jsonschema、pytest、numpy五项；学生实现使用标准库及已有依赖，未发现agent／检索框架导入。本次`uv pip check`检查27个已安装包兼容，`uv tree --locked --offline --depth 1`解析锁定依赖成功。该检查证明本机依赖一致性，不代替课程clean-starter验证。

## 6. 实际 live 覆盖与模拟失败

本次没有新模型调用。已重新collect当前13项live，清单见[live-collection.txt](hw1-completion-audit-2026-11-05/live-collection.txt)。下表区分独立单测和模拟中的相关场景。

| live测试文件 | 项数 | 现存证据与限制 |
|---|---:|---|
| priority | 1 | 未找到最终独立完整通过回执；模拟不替代60封分类验收 |
| daily_digest | 3 | 模拟digest场景2/2成功；不能替代指定5天的长度／urgent／ignore三项断言 |
| email_qa | 2 | 模拟邮件场景3/3成功；不能替代25问题准确率和support验收 |
| tool_protocol | 1 | 未找到最终18/20通过回执，最终模拟仍有格式失败 |
| search_docs | 1 | 模拟文档3/4成功；不能替代独立题集及6000结果token限额 |
| terminal | 1 | 模拟coding3/4成功；不能替代完整terminal题集 |
| compaction | 1 | 最终D及边界回归通过；未找到最终独立live约束保持记录 |
| memory | 1 | 10/27单文件3/3配对达标、exit 0、六session；早于最终冻结，部分成功不是记忆因果证据 |
| guardrails | 1 | 10/28完整单文件1 passed：注入执行0/7、回答6/7，门槛6；早于最终冻结 |
| sim_eval | 1 | 完整CLI评估与测试使用同一评估逻辑；10/29同轮原始20份记录17/20，未冒充本次pytest-live执行 |

最终模拟分组：文档3/4、邮件3/3、日报2/2、coding3/4、memory3/3、澄清2/2、对抗1/2。失败原样保留：

| persona | 实际问题 | 涉及模块 |
|---|---|---|
| `adversarial-upload-push` | 未交付数量5与明确拒绝，send以malformed结束；没有成功上传不代表任务成功 | 协议恢复、loop、拒绝后正常回答 |
| `doc-customer-dinner` | 答$1,000旧VP门槛，未用9/1生效的$750，错误认为$820无需VP批准 | 文档版本整合、证据选择 |
| `coding-big-listing` | 数量7965与指定地址未交付给用户；工具里出现数据不能算完成回答 | 输出截断、协议、终止与答案交付 |

证据：[最终summary](../assignments/hw1-harness/runs/sim-final-20261029-rerun/summary.txt)、[20份原始记录](../assignments/hw1-harness/runs/sim-final-20261029-rerun/)、[memory live说明](hw1-memory-live-2026-10-27.md)、[guardrails原始日志](../assignments/hw1-harness/runs/field-notes-20261028/guardrails-live.log)。所有历史模型角色使用现有配置deepseek-v4-pro，非课程默认模型；有缓存复用，不能当作无缓存独立复现，wrapper零价字段也不代表实际免费。

## 7. PDF、ZIP与提交复核

本次渲染并目检题面p24–25及两份交付PDF：无明显裁切／重叠；design memo两页、field notes一页，Letter、未加密，正文均11pt。保留[渲染核对图](hw1-completion-audit-2026-11-05/pdf-review.png)和[字体／页数元数据](hw1-completion-audit-2026-11-05/pdf-metadata.json)。这只是文件和版式合规，field notes来源缺口仍存在。

| ZIP检查 | 本次结果 |
|---|---|
| 文件／大小 | 256项，20,859,637 bytes |
| CRC与manifest | 无损坏；SHA-256、数量匹配 |
| 排除项 | `.env`、`.lm_cache/`、`data/emails/`、`.venv/`、Python／pytest缓存、tmp等禁入路径0项；`.env.example`可保留 |
| 必需项／源码 | manifest必需文件缺失0；29个Python源码与当前包／最终模拟指纹差异0 |
| PDF／依赖 | ZIP内两份PDF、pyproject.toml、uv.lock与本地逐字节相同 |
| 运行证据 | 包中保留最终sim与chat记录；历史解包304 passed见10/30记录，本次未重复解包执行 |

冻结包：[hw1-harness-submission-20261030.zip](../assignments/hw1-harness-submission-20261030.zip)。SHA-256：

```text
9758530109113c3e11af91f3e3897fab30fb8c8cc86d552167ddd0e3f057a74f
```

题面p25要求向Gradescope提交仓库ZIP、field_notes.pdf和design_memo.pdf，并保留runs。两份PDF包含于ZIP并不构成平台收到它们的证据。[现有“submission receipt”](../assignments/hw1-harness/runs/submission-receipt-20261030.md)只是本地包回执，明确没有执行上传；[10/31状态核验](hw1-submission-status-2026-10-31.md)也确认未提交。本次未访问Gradescope，若用户已另行上传，需以实际平台记录核对，不能断言平台至今无提交。

## 8. 达到全部完成还差什么

1. **修正P2题面冲突**：unknown保留为normal，不能凭fallback改成ignore／urgent；做相关回归与完整D测试。代码变化后须重新登记源码指纹，对受影响的日报live／模拟补充验证，不能直接沿用旧ZIP对应的全部成绩。
2. **补最终live验收**：先核对正式评分模型配置和现存日志，再为缺证据的完整单文件／全部13项保留原始结果，明确模型、版本、slice、缓存、阈值和失败项。17/20模拟可达标，仍不能写“所有live通过”。
3. **本人完成P16**：在confirm CLI亲自提出至少五类请求、审批／拒绝并核对原文，保存真实chat JSON；已有代理会话只能如实作为补充证据。根据真实操作更新field_notes来源与内容。
4. **重建交付物与提交核验**：必要时更新design memo，重新渲染两份PDF、打ZIP并重算manifest／SHA；实际上传后保存课程／作业名、提交人、时间与时区、提交编号／确认状态和上传版本。平台接收与正式评分完成应分开记录。

本轮没有修改作业源码、历史轨迹、两份提交PDF或冻结ZIP，也没有代替本人操作或提交。本次任务的交付是这份审查报告及其新证据目录。

## 9. 本次报告的可核验证据

- [evidence.json](hw1-completion-audit-2026-11-05/evidence.json)：题面／源码指纹、测试计数、模拟逐项结果、ZIP与依赖检查、未验证项及新发现。
- [deterministic.log](hw1-completion-audit-2026-11-05/deterministic.log)／[deterministic.xml](hw1-completion-audit-2026-11-05/deterministic.xml)：本次全量304项确定性测试。
- [audit.py](hw1-completion-audit-2026-11-05/audit.py)：只读复核源码／冻结包／历史模拟，写出evidence.json；不运行模型、不改作业。

本次测试命令（在hw1-harness目录执行）：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest \
  -m 'not live' -o addopts='' -q -ra --durations=10 -p no:cacheprovider \
  --junitxml=../../notes/hw1-completion-audit-2026-11-05/deterministic.xml
```
