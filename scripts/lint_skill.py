#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lint_skill.py — 检查 narrative-knowledge-builder 自身的一致性。

查五类问题：
  1. 版本号残留（V5.1 / V6 之类）
  2. 阈值越界（数字门槛跑到 params.md 之外的第二、第三个文件里）
  3. 导航死链（SKILL.md 里引用但不存在的文件）
  4. 体积超限（单文件与 SKILL.md）
  5. 重复 H2 标题

用法：
  python scripts/lint_skill.py
  python scripts/lint_skill.py --path "D:/somewhere/narrative-knowledge-builder"

退出码：有 error → 1；只有 warning → 0。
"""
import argparse
import os
import re
import sys

VERSION_PAT = re.compile(r"(?<![A-Za-z])V\d+(?:\.\d+)?(?![0-9])")
THRESHOLDS = {
    "5-8 个": "D1 概念数",
    "≥8 条": "D6 术语数",
    "≥4 道": "D7 自测数",
    "≥2 张": "D5 对比表数",
    "≥6 项": "深潜区项数",
    "≥30 行": "D3 代码行数",
}
LIMITS = {"SKILL.md": 12 * 1024}
DEFAULT_LIMIT = 45 * 1024
SKIP_DIRS = {"_backup", "__pycache__", ".git"}


def walk_md(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith("_backup")]
        for fn in filenames:
            if fn.endswith((".md", ".py")):
                yield os.path.join(dirpath, fn)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    args = ap.parse_args()
    root = args.path

    errors, warnings = [], []

    # 1 + 2 + 4 + 5
    thresh_files = {}
    for path in walk_md(root):
        rel = os.path.relpath(path, root).replace("\\", "/")
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        size = len(text.encode("utf-8"))

        limit = LIMITS.get(rel, DEFAULT_LIMIT)
        if size > limit:
            errors.append(f"[体积] {rel}: {size}B 超过上限 {limit}B")

        for m in VERSION_PAT.finditer(text):
            if rel == "scripts/lint_skill.py":
                break
            line_no = text[: m.start()].count("\n") + 1
            errors.append(f"[版本残留] {rel}:{line_no}: {m.group(0)}")

        if rel.endswith(".md") and not rel.startswith("scripts/"):
            for pat, name in THRESHOLDS.items():
                n = text.count(pat)
                if n:
                    thresh_files.setdefault(pat, []).append((rel, n))

        h2 = re.findall(r"(?m)^## (.+)$", text)
        dup = {t for t in h2 if h2.count(t) > 1}
        for t in dup:
            warnings.append(f"[重复H2] {rel}: ## {t}")

    for pat, hits in thresh_files.items():
        name = THRESHOLDS[pat]
        others = [(r, n) for r, n in hits if r != "references/params.md"]
        if len(others) > 1:
            detail = ", ".join(f"{r}({n})" for r, n in others)
            errors.append(
                f"[阈值分散] {name}「{pat}」出现在 params 之外 {len(others)} 个文件: {detail}；只允许 workflow.md 作镜像"
            )
        elif others and others[0][0] != "references/workflow.md":
            errors.append(f"[阈值错位] {name}「{pat}」出现在 {others[0][0]}，应只保留在 params 与 workflow")

    # 3 死链（只看 SKILL.md）
    skill = os.path.join(root, "SKILL.md")
    with open(skill, "r", encoding="utf-8") as f:
        skill_text = f.read()
    for ref in set(re.findall(r"`((?:references|templates|scripts|assets|examples)/[^`\s]+)`", skill_text)):
        if ref.endswith("/") or "*" in ref:
            continue
        if not os.path.exists(os.path.join(root, ref)):
            errors.append(f"[死链] SKILL.md 引用了不存在的 {ref}")

    # 6 frontmatter
    if not skill_text.startswith("---"):
        errors.append("[frontmatter] SKILL.md 缺少 frontmatter")
    else:
        head = skill_text.split("---")[1]
        for key in ("name:", "description:"):
            if key not in head:
                errors.append(f"[frontmatter] SKILL.md 缺少 {key}")

    for e in errors:
        print("ERROR  " + e)
    for w in warnings:
        print("WARN   " + w)
    print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
