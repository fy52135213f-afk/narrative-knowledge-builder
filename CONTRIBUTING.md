# 贡献

改动前先读 `references/_map.md`。它写了每个文件管什么、哪些内容只允许写在哪一处。

## 三类改动

1. **改阈值**（字数、D1–D8 门槛、检索点数、评分线）：只改 `references/params.md`，再同步 `references/workflow.md` 里那一处镜像，跑 `python scripts/lint_skill.py`。
2. **加规则**：先写进 `references/evidence-base.md`，标明实证／理论／经验三种强度之一；再进 `SKILL.md` 的硬规则表；最后进 `workflow.md` 的章节 DoD。
3. **改写法规范**：只动 `references/presentation.md`。DoD 里引用它，不抄它的条目。

## 提交前

```bash
python scripts/lint_skill.py
python -m py_compile scripts/validate_cards.py scripts/lint_skill.py
```

卡片校验需要有主题库才能跑：

```bash
python scripts/validate_cards.py --theme {你的主题} --density --retrieval
```

## Pull Request

说明改了什么、为什么、跑了哪几条命令。涉及规则的改动，附依据出处；没有实证就给经验设定的标注，别包装成科学结论。
