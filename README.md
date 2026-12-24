# 发生学叙事 · Narrative Knowledge Builder

把一个学习主题按"它怎么来的"讲成有因果的故事：先出问题链与时间线，再一章一章讲，每章落一张能检索的 Obsidian 卡片，最后用脚本验收。

面向支持 `SKILL.md` 的 agent：Claude Code、Codex、OpenClaw、豆包等。

## 30 秒上手

```bash
git clone https://github.com/fy52135213f-afk/narrative-knowledge-builder.git
cp -r narrative-knowledge-builder ~/.claude/skills/
python ~/.claude/skills/narrative-knowledge-builder/scripts/lint_skill.py
```

最后一条应输出 `0 error(s), 0 warning(s)`。

放到其他 agent 的 skills 目录同理。豆包在本机是 `.doubao/agent_mode/workspace/.user_skills/`。

## 它解决什么

| 常见毛病 | 这个 skill 的做法 |
|---|---|
| 只记得定义，不知道概念卡在哪 | 每章从原始困惑出发；问题链做骨架，上一章的遗留就是下一章要解决的问题 |
| 故事听着爽，学不到东西 | 每章固定一节"知识深潜"，D1–D8 八个方向按门槛填，只讲故事判不合格 |
| 生成的东西没法验收 | `validate_cards.py` 查卡片结构与密度，`lint_skill.py` 查 skill 自身一致性 |
| 一讲就滑进刷题 | 默认框架轨，不含真题与难度分级；明确说要备考才切应试轨 |

## 一章长什么样

一章 = 一个时间线节点：

1. 小说式标题（`{人物}·{场景/事件}`）加进度勾选表；
2. 五拍故事：出场、背景与问题、尝试、结果与解决、后继与关系，写成连贯自然段；
3. 故事里至少一处完整计算或推导，概念、公式、术语随对话与场景出现；
4. 知识深潜区 D1–D8：核心概念、公式推导、可跑代码、例题、对比表、术语表、自测题、延伸阅读；
5. 动手任务一个；
6. 三处"先猜后看"，揭晓必给答案与常见错法。

`examples/gaoshu/` 是高等数学走完一遍的样例：骨架、第一章讲述、卡片、知识锚点。

## 两轨

| 轨道 | 什么时候用 | 交付 |
|---|---|---|
| `frame`（默认） | 想理清概念与发展脉络 | 速览 + 故事 + 理由层 + 对比表；练习只到"自己复述、自己推一步" |
| `exam` | 明确说要备考、要刷题 | 上面全部，加真题、分档难度、错题复盘、按目标日倒推的复习节奏 |

判定写进卡片 `track` 字段，框架轨不许偷加真题，应试轨不许省理由层。

## 怎么触发

- 按发生学讲 计算机网络
- 讲讲 TCP 是怎么来的
- 把 408 建成学习知识库
- 按人物故事复盘 高数
- 用讲故事的方式学 信号与系统

## 质量门

| 命令 | 查什么 |
|---|---|
| `python scripts/validate_cards.py --theme {主题}` | 卡片结构、必填字段、双链、年份格式 |
| `--density` | 知识深潜区存在，D1–D8 不少于 6 项 |
| `--retrieval` | 先答后看不少于 3 处 |
| `--strict-knowledge` | 知识锚点不少于 2 件 |
| `--coverage --require-full` | 时间线节点是否都有卡 |
| `--audit-pending` / `--require-clean` | "待核实"标记清账 |
| `python scripts/lint_skill.py` | 版本残留、阈值分散、导航死链、体积超限、重复标题 |

知识库根默认 `E:\obsidian\rein`，换库加 `--root`。有 error 返回 1，只有 warning 返回 0。

## 仓库结构

```
SKILL.md              入口：定位、触发、红线、六阶段、硬规则
references/
  _map.md             文件地图、单一事实源、修改章程
  params.md           全部数值门槛（改阈值只改这里）
  workflow.md         阶段 0–6 执行规范、章节 DoD、Gotchas
  data-model.md       frontmatter 字段与模板骨架
  presentation.md     去 AI 味五类禁用、小说体写法、先猜后看格式
  quality-rubric.md   7 维 × 28 项打分
  evidence-base.md    规则 → 哲学谱系 → 实证效应
  sources.md          史实来源分级与双源核查
  content-craft.md    句级节奏与统计信号
  doubao.md / codex.md / openclaw.md   平台适配
templates/            卡片、时间线、复习清单、知识树、分享卡
scripts/              validate_cards.py、lint_skill.py
assets/               Obsidian 阅读样式
examples/gaoshu/      高数样例
```

哪个阶段读哪个文件，见 `references/_map.md`。

## 设计取舍

- **规则要能查依据。** 每条硬规则在 `evidence-base.md` 有出处，标了实证／理论／经验。密度门槛那几项是经验设定，文件里写明没有直接实证。
- **数值只写一处。** `params.md` 定门槛，`workflow.md` 是它的执行镜像，`lint_skill.py` 检查有没有人在第三个文件里抄第二遍。
- **验收交给脚本。** 格式、密度、检索点、覆盖度能机器判；内容真不真，脚本判不了，只能靠双源核查与"待核实"标记。
- **默认不刷题。** 理解与应试是两种交付，组件配比不同，混装互相挤占。这个仓库默认前者。

## 边界

- 不承诺学习效果。没有对照实验，别把"按这个学就能记住"当结论。
- 脚本查结构不查真伪。链接真不真、人物年龄对不对，靠检索与人工核对。
- 作者自用配置。知识库路径、个人镜像层（`_个人镜像/05_自适应服务参数.md`）与场景嫁接方向按作者自己的库写，自用请改。
- 只面向 Obsidian。卡片是 Markdown + frontmatter + 双链，换笔记软件要改链接语法。

## 许可

MIT。
