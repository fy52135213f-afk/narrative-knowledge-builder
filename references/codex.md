# Codex CLI 适配层

本文件说明在 OpenAI Codex CLI 环境下如何执行本 skill。Codex 安装于本机，skill 本体安装在 `C:\Users\Lenovo\.agents\skills\narrative-knowledge-builder\`（厂商中立路径，多个智能体可识别）。

## 运行环境

- 系统：Windows 本机；终端交互（无 GUI 对话框）。
- 加载方式：`~/.agents/skills/` 是 Codex 默认技能目录之一；项目级可用 `codex --instructions .` 指向技能目录。Codex 仅凭 frontmatter 的 `name` + `description` 判断触发。
- 无飞书、无豆包交互组件；一切确认走终端对话。

## 工具映射

| 工作流动作 | Codex 方式 |
|---|---|
| 搜索史实、年份、人物、来源 | `web_search` 工具；必要时 `curl` 抓取权威页面 |
| 查看既有知识库结构 | `Get-ChildItem E:\obsidian\rein`（PowerShell）或 `ls` |
| 写叙事卡片/时间线总图/复习清单 | 直接写文件到 `E:\obsidian\rein\{主题}\...\*.md`（Write/编辑工具） |
| 修改 MOC/log（追加） | 先读现文再追加，禁止覆盖 |
| 骨架确认（P0）、节奏确认 | 终端输出骨架并等待用户输入"确认/继续/下一个/跳到X" |
| 批量生成卡片（多张同模板） | 可用 `scripts/` 风格脚本或循环生成，保持模板一致性 |

## 执行要点

1. **对话驱动**：每章讲完在终端给出指令菜单（继续／下一个／跳到 X／再讲深点／先建库），等待用户回复。
2. **路径注意**：Windows 路径含反斜杠；Markdown 笔记内统一用 `E:\obsidian\rein\{主题}\知识点\...` 形式；`{主题}` 是占位符，需替换为真实主题名。
3. **增量优先**：目标主题目录已存在（如"考研高数"）则只补时间线总图与叙事卡片，不重建。
4. **史实核实**：年份、人物归属必须经 `web_search` 核实并记录来源 URL；拿不准标"待核实"。
5. **frontmatter 单行**：卡片模板中的 YAML 字段用单行键值，避免解析问题（与 OpenClaw 兼容）。

## 与项目级 AGENTS.md 配合

- 若在某个项目（如 `E:\obsidian\rein`）内使用，可在该目录放置 `AGENTS.md` 简要声明"叙事学习工作流遵循 ~/.agents/skills/narrative-knowledge-builder"。
- 保持 skill 本体只读；产出物一律写入 `E:\obsidian\rein\`，不污染 skill 目录。
