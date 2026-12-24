# 史实数据源清单与阶段 2 强制核查

本文件解决一个核心问题：**叙事骨架里的年份、人物、成果从哪里来、如何保证可信**。阶段 2 生成时间线主线时，本文件的清单与流程为强制要求，不是建议。

## 一、数据源分级（按可信度从高到低）

### A 级 · 权威一手源（史实基准，冲突时以此为准）

| 数据源 | 地址 | 覆盖 | 用途 |
|---|---|---|---|
| **MacTutor 数学史**（圣安德鲁斯大学） | `mathshistory.st-andrews.ac.uk` | 数学家传记＋年代索引＋领域史 | 人物生卒年、成果年份、师承关系的一手权威传记 |
| **zbMATH Open**（FIZ Karlsruhe） | `zbmath.org` | 数学文献索引与评论 | 论著核实、领域归属、按年份检索 |
| **zbMATH Open Knowledge Graph** | GitHub: `zbMATHOpen/zbmath-open-kg`（Zenodo DOI 10.5281/zenodo.21497975） | 数百年人物-成果-关系图谱 | 节点扩充与人物-成果关系核查 |
| **原始文献/官方档案** | 视主题而定 | 一手史料 | 最高优先级；引用原文页码/年份 |

### B 级 · 参考级（时间线数据，适合快速搭骨架）

| 数据源 | 地址 | 特点 | 用途 |
|---|---|---|---|
| **Mathigon Timeline of Mathematics** | `mathigon.org/timeline` | 交互式时间线，年份+人物+事件 | 快速生成骨架候选节点 |
| **tutorda Math History Timeline** | `tutorda.org/pages/tools/tool-math-timeline.html` | 节点含 **Influenced by / Influenced** 字段 | 直接映射 predecessor / successor 字段 |
| **mathhistory.space / mathreading.org** | 同上类型 | 可视化时间线 | 交叉比对候选年份 |

### C 级 · 学术与图谱（进阶核查、扩充节点）

| 数据源 | 地址 | 用途 |
|---|---|---|
| **TheoremGraph**（命题依赖图谱） | arXiv 2609.00969 | 概念/定理依赖关系核查 |
| **Wikipedia / Britannica** | 对应语言版本 | 聚合参考，必须与 A 级交叉，禁止单独作为依据 |
| **学科权威著作** | 如 Kline《数学史》、Katz《数学史概论》 | 深度核查与故事化细节 |

## 二、分学科数据源补充

| 主题域 | 优先源 | 补充源 |
|---|---|---|
| 数学（通用） | MacTutor、zbMATH Open | Mathigon、tutorda |
| 计算机/AI | 原始论文（arXiv/ACM）、维基 Computing 史 | Stanford Encyclopedia of Philosophy 的 AI 条目 |
| 物理/力学 | MacTutor（覆盖物理学家）、原始论文 | Britannica |
| 工程/控制 | 原始论文、学会档案（IEEE/IFAC） | 维基对应条目 |
| 其他学科 | 学科权威学会档案＋一手文献 | 百科仅作索引 |

## 三、阶段 2 强制核查流程（每个时间线节点）

**规则：节点三要素（年份、人物、成果）缺一不可，且必须可溯源。**

1. **候选收集**：先用 B 级时间线（Mathigon / tutorda）快速生成候选节点，再补 A 级核实。
2. **双源交叉**：每个节点至少 2 个**独立**来源交叉验证（A+A 或 A+B 均可；B+B 不够）。同一网站的不同页面不算独立。
3. **冲突裁决**：来源冲突时，以 A 级为准，并在卡片 source 中保留双方并标注差异（如"年份以 MacTutor 为准，Wikipedia 记为 1684/1686"）。
4. **无法核实**：标"待核实"，禁止编造年份或成果归属。
5. **来源记录**：每张卡片 frontmatter 的 `source` 填实际核验过的 URL（1-3 个），格式 `[URL1, URL2]`；不得填未访问过的链接。

## 四、各平台调用方式

| 平台 | 检索动作 | 直接抓取数据源 |
|---|---|---|
| 豆包 | `general_search`（并行 ≤3 query）；学术主题可 `scholar_search` | `web_fetch` 直接读 Mathigon/tutorda/MacTutor 页面 |
| Codex | `web_search` | `curl` / fetch 抓数据源页面 |
| OpenClaw | `web_search`，或协同既有 `exa-search`、`volcengine-web-search` skill | fetch 工具读数据源页面 |

**通用做法**：优先 `web_fetch` 直接读数据源页面（MacTutor 传记页、Mathigon 时间线页、tutorda 节点页），比搜索引擎摘要更可靠；搜索引擎用于发现"该查哪个源"。

## 五、与既有资产衔接

- 阶段 2 产出的时间线总图与卡片 `source` 字段，即未来复核/增量时的溯源入口。
- 用户已建主题库（如"线性代数""考研高数"）中的既有笔记若含来源，可复用其已核验链接，减少重复检索。
- 拿不准的史实一律标注"待核实"，进入 `{主题}-复习清单.md` 的待办区，绝不静默编造。

## 五·五、卡片细节核查纪律（P3-5，阶段 3 写卡时强制）

**骨架节点已双源核查，但卡片正文的细节曾凭记忆出错——实踩两例：**
- 麦卡锡 1955 年写达特茅斯提案时 **28 岁**，被写成 25 岁；
- 罗森布拉特（1957 才到 Cornell、1958 才发感知机论文）**未参加 1956 达特茅斯会议**，被写进会场（实为塞尔弗里奇）。

**规则（写卡前 30 秒执行，防止再踩）：**

1. **年龄断言**：正文写"X 岁"前，用 `web_fetch` 打开人物条目（MacTutor / Wikipedia 人物页）核出生年，再算年龄；核不了就删去具体年龄或改"青年时期"。
2. **参会名单/在场人物**：写"谁参加了某会议/某活动"前，查该事件条目（Wikipedia 事件页通常列参会名单）；不确定就写"参会者包括 A、B 等"并只写确证的。
3. **成果归属/先后次序**：写"某人某年发明 X"前，对照原始论文或事件条目；拿不准标"待核实"。
4. **内联来源**：正文关键断言建议带 `[来源名]`（如 `[MacTutor]`、`[arXiv]`、`[Wikipedia]`），让读者一眼看到出处；frontmatter `source` 仍是正式溯源入口。
5. **脚本兜底**：`validate_cards.py` 会提示年份/年龄断言（P3-5 warning）；收到提示不要删断言了事，而是补来源或改模糊表述。

## 六、深度参考库（P3-4 知识密度对标：让每章"知识深潜"区达到教材级密度）

知识深潜区（D1-D8）的内容可引用以下高星学习项目/权威课程的"知识单元组织方式"，按需抓取公式、代码、例题、对比与术语：

| 参考源 | 地址 | 借鉴什么 | 适用章节 |
|---|---|---|---|
| **hello-algo（krahets，12万+ star）** | `github.com/krahets/hello-algo` | 概念图解+一键运行代码+每章练习；图为主文字为辅 | 算法/数据结构/数学类章节的 D1-D4 |
| **TheAlgorithms/Python（18万+ star）** | `github.com/TheAlgorithms/Python` | 每个算法=文档+多语言实现+复杂度表 | 代码类章节的 D3 完整实现 |
| **jwasham/coding-interview-university（30万+ star）** | `github.com/jwasham/coding-interview-university` | 知识项=概念+为什么重要+参考资源+自测题（"Can you…"） | D1/D7 自测题设计 |
| **STORM（stanford-oval/storm）** | `github.com/stanford-oval/storm` | 层级大纲+多视角覆盖+内联引用；百科全书式密度 | D8 延伸与多视角补全 |
| **3Blue1Brown（数学动画）** | `youtube.com/@3blue1brown` | 直觉可视化：公式的几何/物理直觉 | D2 公式直觉 |
| **CS231n（Stanford 视觉）** | `cs231n.github.io` | 深度学习/CNN 完整讲义+assignment | AI/视觉章节 |
| **CS224n（Stanford NLP）** | `web.stanford.edu/class/cs224n` | Transformer/注意力机制深度讲义 | LLM/Transformer 章节 |
| **深度学习花书（Goodfellow）** | `github.com/Machine-Learning-Tokyo/DL-ebook` 或原书 | 深度网络数学基础 | AI 章节 D2 |
| **PRML（Bishop，模式识别）** | `microsoft.com/en-us/research/.../prml` | 统计学习原理级推导 | 数学/概率章节 D2 |
| **MIT OCW 控制类课程** | `ocw.mit.edu` | 状态空间/卡尔曼滤波教材级讲义 | 控制工程主题 |

用法：阶段 3 写某章知识深潜区前，若该概念在上述源有成熟讲法（如注意力机制的 CS224n 讲义），可 `web_fetch` 抓取公式/术语做参照，再按 from_zero 档重写成"直觉先行"版本；来源 URL 写入卡片 D8 延伸阅读。
