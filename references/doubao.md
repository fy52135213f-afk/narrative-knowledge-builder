# 豆包（Doubao）适配层

本文件说明在豆包工作模式（Doubao Work）下如何执行本 skill。豆包是本 skill 的主源环境：skill 本体安装在 `C:\Users\Lenovo\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\narrative-knowledge-builder\`。

## 运行环境

- 系统：Windows 本机（用户真实系统，完全访问模式）。
- 知识库：`E:\obsidian\rein\`（直接文件操作，不依赖 Obsidian 应用）。
- 豆包会自动按 SKILL.md 的 name/description 匹配触发，无需手动加载。

## 工具映射

| 工作流动作 | 豆包工具/方式 |
|---|---|
| 搜索史实、年份、人物、来源 | `general_search`（并行 ≤3 个 query）；学术主题可 `tool_search` 出 `scholar_search` |
| 读取个人镜像自动定深（阶段 1） | `Read` `E:\obsidian\rein\_个人镜像\05_自适应服务参数.md` 与 `_注入摘要.md`（领域→深度档位映射，定 from_zero／能复述／能应用／能教）；镜像不可达（如云端无 E 盘）时降级反问 1 个问题定档 |
| 写回镜像（阶段 6） | 先 `Read` 现文再 `Edit` 追加（只追加不覆盖）：03_错题卡点日志 顶部加 `#E{n}`、04_成长轨迹 周报区顶部加"手动追加"、05_自适应服务参数 与 02_认知与人格画像 的待确认区登记；01_能力画像 等级勿手改（扫描器会覆盖） |
| 核查知识锚点 K4 论文链接 | 优先 `web_fetch` 直读原始论文页/官方博客（arXiv/ACM/OpenAI 博客/期刊页），确认 URL 真实可访问；拿不准标"待核实"，禁止凭记忆填链接 |
| 卡片细节 quick check（P3-5） | 正文写"X 岁/某年/谁参加了某会"前，`web_fetch` 目标页（MacTutor/维基人物页/事件页）核证；核不了改模糊表述或标"待核实"；关键断言带内联来源（`[MacTutor]` 等）——防麦卡锡年龄、罗森布拉特参会类错误 |
| 查看既有知识库结构 | PowerShell `Get-ChildItem E:\obsidian\rein`（只读） |
| 写叙事卡片/时间线总图/复习清单 | `Write` 工具直接写 `E:\obsidian\rein\{主题}\...\*.md` |
| 修改 MOC/log（追加） | 先 `Read` 现文，再 `Edit` 追加，禁止覆盖 |
| 骨架确认（P0）、节奏确认 | 对话中直接展示并等待用户回答；多选决策可用 `interaction.ask`（1-4 个问题） |
| 可选：沉淀为飞书文档 | 若用户要求，走 `lark-doc` skill 创建在线文档 |

## 执行要点

1. **先探查再动手**：每次任务开始先 `Get-ChildItem E:\obsidian\rein -Directory` 确认目标主题目录是否存在（增量 or 新建），并读 `_个人镜像` 定深度档位。
2. **骨架确认必须等待**：展示问题链+时间线+大类树后，未收到用户确认不得进入讲述。
3. **每章讲完即沉淀**：不要在讲完所有章节后才写库；一章一卡，保持"讲一句、落一卡"。
4. **写后回读**：每批卡片写入后回读抽查（文件存在、frontmatter 闭合、Mermaid 语法、双链指向存在）。
5. **红线**：只写 `E:\obsidian\rein\`；不覆盖、不删除、`_log.md` 只追加；史实带来源。
6. **学完回写镜像**：整轮学习结束（阶段 5 完成后）执行阶段 6——卡点进 03、成长进 04、档位校准登记 05 待确认区；只写实际观察到的，不编造。
7. **每章带动手任务**：from_zero 档每章附可跑最小 demo（Python，附预期输出）；用户说"跑一下"即在本机执行验证，结果记入本章卡片"动手任务"区与阶段 6 镜像成长记录。
8. **去 AI 味 + 先猜后看（P3-1/P3-2）**：每章讲完先按 `references/presentation.md` 自查清单过一遍（无"不是 X 而是 Y"堆砌/无升华结尾/无黑名单膨胀词/加粗 ≤6 处/无装饰 emoji/句长段落克制）再发出；然后给"先猜后看"回顾题，用户作答后再揭晓答案。
9. **MD 视觉**：卡片正文用 callout（`> [!summary]-` 知识锚点 / `> [!example]-` 动手任务 / `> [!question]-` 复习答案），零插件渲染；`.obsidian/snippets/narrative-kb.css`（skill assets/ 下）已就位时阅读视图自动美化。
10. **细节核查（P3-5）**：写卡 30 秒前过一遍——年龄/参会/成果归属断言是否 quick check 过（sources.md 五·五节）；没核过就删年龄或标"待核实"，禁止"先写后侥幸"。
11. **产出后打分（Rubric）**：每张卡写完后按 `references/quality-rubric.md` 7 维×28 项打分（≥25 优秀/≥20 合格/<20 重写），得分追加到 `{主题}-_log.md`；重复缺陷进 Gotchas。校验命令加跑 `--retrieval`（检索点门）。

## 与既有豆包 skill 协同

- `topic-storm-builder`（同目录下）：先发散建库、后叙事串顺；或先叙事理解、再发散补库，按用户需求决定先后。
- `doubao-newmedia-writing` 等：若用户要求把讲解转为公众号/小红书内容，可交接。
