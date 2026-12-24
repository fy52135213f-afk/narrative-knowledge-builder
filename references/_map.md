# 文件地图与单一事实源

改这个 skill 之前先看这一页，别靠记忆找文件。

## 一、谁管什么

| 文件 | 唯一职责 | 不该放什么 |
|---|---|---|
| `SKILL.md` | 路由：定位、触发、红线、六阶段梗概、硬规则清单、文件地图 | 具体数值、字段字典、长示例 |
| `references/params.md` | **所有数值门槛**（档位字数、D1–D8、检索点、评分阈值、脚本开关） | 规则的理由 |
| `references/workflow.md` | 阶段 0–6 的执行动作与 Exit Criteria、章节 DoD、质量关卡、Gotchas | 规则的理由（放 evidence-base）、数值定义（放 params） |
| `references/data-model.md` | frontmatter 字段语义、卡片与索引模板骨架 | 门槛数字（引 params） |
| `references/presentation.md` | 呈现层：五类禁用、可读性、小说体写法、先猜后看格式、呈现自查 | 内容层门槛（引 workflow DoD） |
| `references/quality-rubric.md` | 7 维 × 28 项打分条目与轨道豁免 | 分级阈值（引 params P19–P21） |
| `references/evidence-base.md` | 规则 → 哲学谱系 → 实证效应，含〇节总表与"不宣称的部分" | 执行步骤 |
| `references/sources.md` | 史实源分级与双源核查清单 | 叙事写法 |
| `references/content-craft.md` | 句级节奏与统计信号（词频、句长） | 与 presentation 重复的禁用清单 |
| `references/{doubao,codex,openclaw}.md` | 平台适配差异 | 通用规则 |
| `templates/` | 可直接套的空壳 | 规则说明 |
| `scripts/validate_cards.py` | 卡片验收（8 个开关） | skill 自身检查 |
| `scripts/lint_skill.py` | skill 自身一致性检查 | — |

## 二、单一事实源登记

改这几样东西，只改一个文件：

| 内容 | 唯一出处 |
|---|---|
| 任何数字门槛 | `params.md`（workflow 是它的镜像，改完同步并跑 lint） |
| 规则为什么成立 | `evidence-base.md` |
| 一章要满足什么 | `workflow.md` 章节 DoD |
| 卡片有哪些字段 | `data-model.md` |
| 写成什么样算好读 | `presentation.md` |
| 怎么打分 | `quality-rubric.md` |

## 三、加载顺序

1. 接活：`SKILL.md`（定位与触发）→ 需要数字时查 `params.md`。
2. 开讲前：`workflow.md` 的读取导航 → 只读当前阶段。
3. 写卡：`data-model.md` + `templates/`。
4. 输出前：`presentation.md` 五节清单。
5. 落库后：`validate_cards.py` → `quality-rubric.md` 打分。

## 四、修改章程

1. 改阈值：只动 `params.md`，再同步 `workflow.md` 里的镜像并跑 `lint_skill.py`。
2. 加规则：先写进 `evidence-base.md`（标明实证/理论/经验），再进 `SKILL.md` 硬规则，最后进 `workflow.md` 的 DoD。
3. 改写法规范：只动 `presentation.md`，DoD 只引不抄。
4. 每次改完跑：`python scripts/lint_skill.py` 与 `python scripts/validate_cards.py --theme {主题}`。
5. 备份：改动超过三个文件，先在 `_backup_{YYYYMMDD}/` 存快照。
