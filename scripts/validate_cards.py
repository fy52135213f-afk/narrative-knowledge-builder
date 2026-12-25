#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
validate_cards.py — 叙事卡片一键质量校验（对标 AgentSkills 校验范式）

用途：
  校验 Obsidian 知识库中叙事卡片的质量：
    1. frontmatter 存在且闭合（--- ... ---）
    2. 必填字段齐全（叙事卡片强校验 9 个叙事字段；普通笔记宽松校验通用字段）
    3. 年份格式（宽松：含数字/世纪即可；--strict：要求 4 位年/区间/世纪）
    4. 双链 [[...]] 指向存在（按文件名匹配知识库内笔记）
    5. Mermaid 代码围栏成对（时间线总图等）
    6. created / source / status 基本格式
    7. 知识锚点（K1 key_result / K2 code_ref / K3 application / K4 paper_url）：
       叙事卡片须 ≥2 件，缺失报 warning（--strict-knowledge 升级为 error）；
       paper_url 非 http(s) 链接直接报 error；code_ref 超 400 字符报 warning
    8. 动手任务（K5 hands_on_task，P0-2 动觉闭环）与锚点表格化（P0-3，R 读写型 4 行表）：
       叙事卡片须带 hands_on_task 字段，缺失报 warning（--strict-knowledge 升级为 error）；
       正文缺"动手任务"小节或缺 4 行锚点表（无 "| K" 表格行）报 warning
    9. 章标题主线坐标（P1-5）：叙事卡片标题建议形如 {人物}与{成果}（Q1 · 1/10），
       缺 Qn·m/N 坐标报 warning
    10. 叙事结构（P3-3）与分歧体现（P2-8）与缩写展开（P2-9）：
       叙事卡片正文应为人物故事体（连贯自然段、禁 ①②③ 编号小节；含人物名＋背景/问题＋后继/继承要素），
       故事中体现当时分歧（或无争议注明），正文首 200 字符出现常见缩写（LLM/GPT/CNN…）未展开 → warning
    11. 待核实清账（P1-7）：--audit-pending 列出含"待核实"标记的文件与位置；
       --require-clean 存在"待核实"即返回 error（收尾清零门）
    12. 去 AI 味（P3-2，对标 humanizer）：正文出现 AI 腔表达（膨胀词/升华句/虚拟反驳/伪深刻，
       见 AI_PATTERNS）→ warning；知识锚点 4 行表兼容 callout（"> | K" 行）
    13. 知识密度门（P3-4，对标 hello-algo/TheAlgorithms/jwasham/STORM）：
       --density 下，叙事卡片须含"知识深潜"区且 D1-D8 元素 ≥6 项（D1 概念/D2 公式/D3 代码/D4 例题/
       D5 对比/D6 术语/D7 自测/D8 延伸），否则 error——防"听故事不建库"
    14. Gatekeeping 语言（Zero Gatekeeping，对标 aiskillstore/technical-clarity）：
       正文出现 minimizers（显然/众所周知/不难看出/只需/仅仅…或 obviously/simply/of course）→ warning——
       此类词轻视读者、假设读者已知道，from_zero 档尤其要避免（见 references/quality-rubric.md ④可读性）
    14. 细节断言溯源（P3-5，防凭记忆写史实细节）：
       正文含年份断言（"1936 年"）但 source 缺失/待核实 → warning；
       正文含年龄断言（"28 岁"）→ warning（建议附内联来源如 [MacTutor]）——
       实踩：麦卡锡 28 岁写成 25 岁、罗森布拉特被写进达特茅斯会场（实未参会）

用法：
  # 校验整个知识库（默认）
  python validate_cards.py

  # 校验单个主题目录
  python validate_cards.py --theme 考研高数

  # 校验单个文件
  python validate_cards.py --file "E:\obsidian\rein\考研高数\知识点\牛顿-微积分.md"

  # 严格年份模式 + JSON 输出（供 CI / 其他平台解析）
  python validate_cards.py --theme 高等数学 --strict --json

  # 覆盖度检查（阶段 5：对照时间线总图节点，未覆盖项进复习清单待补）
  python validate_cards.py --theme 高等数学 --coverage

  # 严格完成门：存在未覆盖节点即返回 error
  python validate_cards.py --theme 高等数学 --coverage --require-full

  # 严格知识锚点门：叙事卡片知识锚点不足 2 件即返回 error
  python validate_cards.py --theme 高等数学 --strict-knowledge

  # 知识密度门（P3-4）：叙事卡片须含"知识深潜"区且 D1-D8 元素 ≥6 项
  python validate_cards.py --theme 高等数学 --density

  # 检索点门（C3）：每章 ≥3 处先答后看（预测试效应，Kornell 等 2009）
  python validate_cards.py --theme 高等数学 --retrieval

退出码：有 error 返回 1；只有 warning 返回 0；--coverage --require-full 下有未覆盖节点返回 1。
兼容豆包 / Codex / OpenClaw（纯标准库，Python 3.8+）。
"""

import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_ROOT = Path(r"E:\obsidian\rein")

NARRATIVE_FIELDS = [
    "year", "figure", "achievement", "problem_solved",
    "legacy", "predecessor", "successor", "conflict", "metaphor",
]
# 进程字段（阶段 3 跨章回扣用，可选但推荐；缺失只警告）
PROGRESS_FIELDS = {
    "chain_node": r"^Q\d+$",
    "chapter_status": r"^(draft|complete)$",
    "next_chapter": r"\S+",
}
# 知识锚点字段（K1-K4，阶段 3 每章必含 ≥2 件）
KNOWLEDGE_FIELDS = {
    "key_result": "K1 重要结论",
    "code_ref": "K2 关键代码/公式",
    "application": "K3 成果运用",
    "paper_url": "K4 论文链接",
}
# 动手任务字段（K5，P0-2 动觉闭环：每章必带，from_zero 档为可跑最小 demo）
HANDS_ON_FIELD = "hands_on_task"
# 叙事要素关键词（P3-3 人物故事体：正文以连贯自然段呈现，禁编号小节）
STORY_CONTEXT_KEYS = ("背景", "问题")
STORY_SUCC_KEYS = ("后继", "继承", "下一章", "接棒", "接过", "接他")
STORY_DEBATE_KEYS = ("正反方", "两派", "争论", "争议", "分歧", "反对", "无争议")
# 常见技术缩写（P2-9：正文首 200 字符出现须展开全称；已含中文展开的同句豁免）
COMMON_ABBREVS = ["PPO", "SFT", "RLHF", "CNN", "RNN", "GPT", "LLM", "MLP", "SGD", "ReLU", "NLP", "minimax"]
# 缩写 → 中文全称关键词（首 200 字符内若同时出现该关键词，视为已展开，不再提示）
ABBREV_CN = {
    "PPO": "近端策略", "SFT": "监督微调", "RLHF": "人类反馈", "CNN": "卷积",
    "RNN": "循环神经", "GPT": "生成式预训练", "LLM": "大语言模型", "MLP": "多层感知",
    "SGD": "随机梯度", "ReLU": "线性修正", "NLP": "自然语言处理", "minimax": "极小极大",
}
# AI 腔表达（P3-2 去 AI 味，对标 humanizer：膨胀词/升华句/虚拟反驳/伪深刻；正文任一处命中即 warning）
AI_PATTERNS = [
    "不仅仅是", "不只是", "这才是真正的关键", "这才是", "真正的意义在于",
    "你可能会问", "你或许会问", "有人会质疑", "归根结底", "从本质上来看", "说到底",
    "赋能", "革命性", "无缝", "里程碑式", "深刻体现", "彰显", "标志着新时代",
]
# Gatekeeping 语言（Zero Gatekeeping，对标 aiskillstore/technical-clarity 的 minimizers：
# 轻视读者、假设读者已知的词；from_zero 档尤其要避免；见 references/quality-rubric.md ④可读性）
GATEKEEPING_CN = ["显然", "众所周知", "不难看出", "明摆着", "无需多言", "只需", "仅仅", "很简单", "毫无疑问"]
GATEKEEPING_EN = ["obviously", "simply", "of course"]
# 知识深潜区元素（P3-4 知识密度门：对标 hello-algo/TheAlgorithms/jwasham/STORM；D1-D8）
DIVE_ELEMENTS = {
    "D1 核心概念": "核心概念",
    "D2 公式与推导": "公式",
    "D3 完整代码": "完整代码",
    "D4 例题带练": "例题",
    "D5 对比/对照": "对比",
    "D6 术语表": "术语表",
    "D7 自测题": "自测",
    "D8 延伸阅读": "延伸",
}
DIVE_MIN_COUNT = 6
# 检索点门（C3）：每章 ≥3 处先答后看。依据：预测试效应要求随后给正确答案
# (Kornell, Hays & Bjork 2009)；提而不答不算检索练习。
RETRIEVAL_MIN = 3
# 每章底线五件（任何章节都能给）：概念/对比/术语/自测/延伸
DIVE_MUST_HAVE = ["核心概念", "对比", "术语表", "自测", "延伸"]
COMMON_FIELDS = ["tags", "source", "created", "status"]
CREATED_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
URL_RE = re.compile(r"^https?://\S+$", re.IGNORECASE)
# 严格年份：1665 / 1665-1684 / 18世纪 / 公元前221年 / 221 BCE
STRICT_YEAR_RE = re.compile(
    r"^(\d{3,4}([−\-]\d{3,4})?|(\d{1,2}世纪[前后]?)|公元前\d+年?|.*B\.?C\.?E?\.?)$", re.IGNORECASE
)
WIKILINK_RE = re.compile(r"\[\[([^\[\]|#]+?)(?:#[^\[\]|]*)?(?:\|[^\[\]]*)?\]\]")
# P3-5 细节断言：正文年份断言（如 "1936 年"/"1956 年"）与年龄断言（如 "28 岁"）
FACT_ASSERT_RE = re.compile(r"(?<!\d)(\d{3,4})\s*年|(\d{1,2})\s*岁|公元前\s*\d+\s*年")


def parse_frontmatter(text):
    """返回 (meta, ok, message)。仅做轻量解析，不依赖 PyYAML。"""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, False, "缺少 frontmatter（文件应以 --- 开头）"
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return {}, False, "frontmatter 未闭合（缺少结尾 ---）"
    meta = {}
    for line in lines[1:end]:
        m = re.match(r"^([A-Za-z_][\w]*):\s*(.*)$", line)
        if m:
            val = m.group(2).strip()
            # 去掉 YAML 单/双引号包裹（如 created: "2026-09-06"）
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
                val = val[1:-1]
            meta[m.group(1)] = val
    return meta, True, ""


def tags_of(meta):
    raw = meta.get("tags", "")
    if not raw:
        return []
    if raw.startswith("[") and raw.endswith("]"):
        return [t.strip() for t in raw[1:-1].split(",") if t.strip()]
    return [raw]


def is_narrative_card(meta):
    return "narrative" in tags_of(meta) or "figure" in meta


def check_year(value, strict):
    if not value:
        return "warn", "year 为空"
    if strict:
        return ("ok", "") if STRICT_YEAR_RE.match(value) else ("warn", f"year 格式存疑（严格模式）: {value}")
    if re.search(r"\d", value) or "世纪" in value or "公元前" in value or re.search(r"BCE?", value, re.IGNORECASE):
        return "ok", ""
    return "warn", f"year 不含数字或世纪字样: {value}"


def extract_wikilinks(body):
    targets = []
    for m in WIKILINK_RE.finditer(body):
        t = m.group(1).strip()
        if t:
            targets.append(t)
    return targets


def build_index(root):
    """返回 {文件名(去扩展名): True} 索引。"""
    index = {}
    for p in root.rglob("*.md"):
        index[p.stem] = True
    return index


def resolve_wikilink(target, index):
    t = re.sub(r"\.md$", "", target.strip(), flags=re.IGNORECASE)
    t = t.replace("\\", "/")
    name = t.split("/")[-1].strip()
    return name in index


def check_mermaid_blocks(text):
    """代码围栏成对检查（粗查）。返回 (ok, msg)。"""
    fences = [i for i, line in enumerate(text.splitlines()) if line.strip().startswith("```")]
    if len(fences) % 2 != 0:
        return False, "mermaid/代码围栏未成对闭合"
    return True, ""


def check_file(path, root, index, strict, json_mode, strict_knowledge=False, density=False, retrieval=False):
    """校验单个文件，返回 (errors, warnings, record)。"""
    errors, warnings = [], []
    record = {"file": str(path.relative_to(root)) if path.is_relative_to(root) else str(path)}
    try:
        # utf-8-sig：兼容 Windows 工具产生的 UTF-8 BOM 文件，无 BOM 时行为同 utf-8
        raw = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        return [f"文件非 UTF-8 编码（存在乱码风险）"], [], {**record, "encoding": "bad"}
    except OSError as e:
        return [f"无法读取: {e}"], [], {**record, "read": "fail"}

    meta, ok, msg = parse_frontmatter(raw)
    if not ok:
        errors.append(msg)
        record["frontmatter"] = "missing" if "开头" in msg else "unclosed"
    else:
        record["frontmatter"] = "ok"
        record["tags"] = tags_of(meta)

        if is_narrative_card(meta):
            missing = [f for f in NARRATIVE_FIELDS if f not in meta]
            if missing:
                errors.append(f"叙事卡片缺少必填字段: {', '.join(missing)}")
                record["narrative_fields"] = f"{len(NARRATIVE_FIELDS) - len(missing)}/{len(NARRATIVE_FIELDS)}"
            else:
                record["narrative_fields"] = f"{len(NARRATIVE_FIELDS)}/{len(NARRATIVE_FIELDS)}"
            for f in NARRATIVE_FIELDS:
                if f in meta:
                    if f == "year":
                        sev, note = check_year(meta[f], strict)
                        (warnings if sev == "warn" else []).append(note)
            # 叙事字段不允许为空串
            for f in NARRATIVE_FIELDS:
                if f in meta and not meta[f]:
                    warnings.append(f"字段 {f} 为空值")
            # 进程字段：缺失→提示；格式错→警告
            for f, pattern in PROGRESS_FIELDS.items():
                if f not in meta or not meta[f]:
                    warnings.append(f"进程字段 {f} 缺失（跨章回扣/覆盖度检查会受影响）")
                elif not re.match(pattern, meta[f]):
                    warnings.append(f"进程字段 {f} 格式存疑: {meta[f]}")
            # 知识锚点字段（K1-K4）：每章必含 ≥2 件
            kfields = {k: (meta.get(k, "") or "").strip() for k in KNOWLEDGE_FIELDS}
            present = [k for k, v in kfields.items() if v and v != "待核实"]
            record["knowledge_anchors"] = f"{len(present)}/{len(KNOWLEDGE_FIELDS)}"
            if len(present) < 2:
                missing_k = "、".join(f"{k}({KNOWLEDGE_FIELDS[k]})" for k in KNOWLEDGE_FIELDS if k not in present)
                msg = f"知识锚点不足 2 件（现有 {len(present)}/4，缺: {missing_k}）——每章须沉淀 重要结论/代码·公式/成果运用/论文链接 至少 2 项"
                if strict_knowledge:
                    errors.append(msg)
                else:
                    warnings.append(msg)
            if kfields["paper_url"]:
                if not URL_RE.match(kfields["paper_url"]):
                    errors.append(f"paper_url 不是合法 http(s) 链接: {kfields['paper_url']}")
            if kfields["code_ref"] and len(kfields["code_ref"]) > 400:
                warnings.append(f"code_ref 超过 400 字符（{len(kfields['code_ref'])}），请精简到 ≤15 行核心片段")
            # 动手任务字段（K5，P0-2 动觉闭环）
            ho = (meta.get(HANDS_ON_FIELD, "") or "").strip()
            record["hands_on_task"] = "有" if ho else "无"
            if not ho:
                msg = "动手任务字段 hands_on_task 缺失（K 动觉闭环：from_zero 档每章须带可跑最小 demo 附预期输出）"
                if strict_knowledge:
                    errors.append(msg)
                else:
                    warnings.append(msg)
        else:
            record["narrative_fields"] = "-"

        for f in COMMON_FIELDS:
            if f not in meta or not meta[f]:
                if f == "source":
                    warnings.append("source 为空（史实须可溯源）")
                else:
                    warnings.append(f"通用字段 {f} 缺失或为空")
            elif f == "created" and not CREATED_RE.match(meta[f]):
                warnings.append(f"created 格式应为 YYYY-MM-DD: {meta[f]}")

    # 双链检查（frontmatter 之后的部分）
    parts = raw.split("\n---\n", 1)
    body = parts[1] if len(parts) > 1 else raw
    if body:
        broken = [t for t in extract_wikilinks(body) if not resolve_wikilink(t, index)]
        if broken:
            errors.append(f"双链指向不存在: {', '.join(broken[:8])}" + (" 等" if len(broken) > 8 else ""))
            record["broken_links"] = broken
        else:
            record["broken_links"] = []

    # P0-2 / P0-3 / P1-5 正文格式（仅叙事卡片）
    if ok and is_narrative_card(meta) and body:
        if "知识锚点" in body and not re.search(r"^\s*(>\s*)?\|.*K[1-4]", body, re.M):
            warnings.append("知识锚点建议用 4 行紧凑表（K1-K4 一行一条，P0-3 R 读写型；可放 callout 内）")
        if "动手" not in body:
            warnings.append("正文缺少动手任务小节（P0-2：from_zero 档每章带可跑 demo 附预期输出）")
        title_line = next((l for l in body.splitlines() if l.startswith("# ")), "")
        if title_line and not re.search(r"Q\d+\s*·\s*\d+/\d+", title_line):
            warnings.append("叙事卡片标题建议带主线坐标（P1-5）：如 {人物}与{成果}（Q1 · 1/10）")
        # P3-3 人物故事体（论文故事类）：连贯自然段，禁编号小节；五拍要素齐全
        if re.search(r"^\s*(#{1,4}\s*)?[①②③④⑤⑥]\s|^#{2,3}\s*[①②③]", body, re.M):
            warnings.append("叙事正文出现编号小节（P3-3 人物故事体禁止 ①②③ 编号，请改写为连贯自然段）")
        else:
            paras = [p.strip() for p in body.split("\n\n") if p.strip() and not p.lstrip().startswith("#")]
            title_h1 = next((l for l in body.splitlines() if l.startswith("# ")), "")
            fig = meta.get("figure", "")
            figure_ok = bool(fig) and (fig in body or fig in title_h1)
            has_context = any(k in body for k in STORY_CONTEXT_KEYS)
            has_succ = any(k in body for k in STORY_SUCC_KEYS)
            if not (len(paras) >= 2 and figure_ok and has_context and has_succ):
                warnings.append("叙事正文建议人物故事体（P3-3）：2 段以上连贯自然段，含人物名＋背景/问题＋后继/继承要素（禁编号小节）")
        # P2-8 当时的分歧/争论（故事体内自然体现；无争议节点注明"无争议"）
        if not any(k in body for k in STORY_DEBATE_KEYS):
            warnings.append("故事中建议体现当时的分歧/争论（P2-8），无争议节点注明'无争议'")
        # P2-9 缩写首次出现展开全称（首 400 字符；已含中文展开的豁免）
        head = body[:400]
        hit_abbrevs = [a for a in COMMON_ABBREVS if re.search(rf"\b{a}\b", head)
                       and not (a in ABBREV_CN and ABBREV_CN[a] in head)]
        if hit_abbrevs:
            warnings.append(f"常见缩写首次出现请展开全称（P2-9）: {', '.join(hit_abbrevs)}")
        # P3-2 去 AI 味（对标 humanizer 可检查模式：膨胀词/升华句/虚拟反驳/伪深刻）
        ai_hits = [p for p in AI_PATTERNS if p in body]
        if ai_hits:
            warnings.append(f"疑似 AI 腔表达（P3-2 去 AI 味，见 references/presentation.md）: {', '.join(ai_hits)}")
        # Gatekeeping 语言（Zero Gatekeeping，对标 technical-clarity minimizers：轻视读者/假设已知）
        gk_hits = [p for p in GATEKEEPING_CN if p in body]
        for p in GATEKEEPING_EN:
            if re.search(rf"\b{re.escape(p)}\b", body, re.IGNORECASE):
                gk_hits.append(p)
        if gk_hits:
            warnings.append(f"疑似 Gatekeeping 语言（minimizers，Zero Gatekeeping 原则，见 references/quality-rubric.md ④可读性）: {', '.join(gk_hits)}")
        # P3-5 细节断言溯源：正文年份/年龄断言须有来源支撑（防凭记忆写史实细节）
        fact_hits = [m.group(0) for m in FACT_ASSERT_RE.finditer(body) if m.group(0)]
        if fact_hits:
            src = meta.get("source", "")
            if (not src or "待核实" in src) and any("年" in h for h in fact_hits):
                warnings.append(
                    "正文含年份断言（" + "、".join(fact_hits[:3]) + "）但 source 缺失/待核实（P3-5 细节核查：年份/成果归属不得凭记忆，须 quick check 或补来源）"
                )
            # 年龄断言：按行检查是否已附内联来源（如 [MacTutor]）；已附则豁免，未附才提示
            age_lines = [ln for ln in body.splitlines() if re.search(r"\d{1,2}\s*岁", ln)]
            uncovered_age = [ln for ln in age_lines if not re.search(r"\[[A-Za-z]+\]", ln)]
            if uncovered_age:
                warnings.append(
                    "正文含年龄断言但未附内联来源（P3-5 细节核查，曾实错：麦卡锡 28 岁写成 25 岁）："
                    + "；".join(ln.strip()[:40] for ln in uncovered_age[:2])
                    + (" 等" if len(uncovered_age) > 2 else "") + "——补 [MacTutor] 等来源或删去具体年龄"
                )
        # P3-4 知识密度门（对标 hello-algo/TheAlgorithms/jwasham/STORM）：知识深潜区 D1-D8 ≥6 项
        if density:
            if "知识深潜" not in body:
                errors.append("缺少知识深潜区（P3-4 知识密度门：须含 ## 知识深潜 区，见 templates/narrative-card.md）")
            else:
                present = [kw for kw in DIVE_ELEMENTS.values() if kw in body]
                record["dive_elements"] = f"{len(present)}/{len(DIVE_ELEMENTS)}"
                missing_must = [kw for kw in DIVE_MUST_HAVE if kw not in present]
                if len(present) < DIVE_MIN_COUNT:
                    errors.append(
                        f"知识密度不足（P3-4）：深潜区元素 {len(present)}/{DIVE_MIN_COUNT} 项"
                        f"（D1-D8: 概念/公式/代码/例题/对比/术语/自测/延伸），"
                        f"缺: {', '.join(kw for kw in DIVE_ELEMENTS.values() if kw not in present)}"
                    )
                if missing_must:
                    errors.append(f"知识密度底线缺失（P3-4）：D1 概念+D5 对比+D6 术语+D7 自测+D8 延伸 五件底线必给，缺: {', '.join(missing_must)}")
        # 检索点门（C3）：每章 ≥3 处先答后看，且揭晓要给答案
        if retrieval:
            n_pre = len(re.findall(r"先猜后看", body))
            n_callout = len(re.findall(r">\s*\[!question\]", body))
            n_checkbox = len(re.findall(r"^\s*[-*]\s*\[ \]", body, re.M))
            points = n_pre + n_callout + n_checkbox
            record["retrieval_points"] = points
            if points < RETRIEVAL_MIN:
                errors.append(
                    f"检索点不足（C3）：{points}/{RETRIEVAL_MIN} 处（先猜后看 {n_pre} + 折叠答案 {n_callout} + 待答条目 {n_checkbox}）"
                    "——每章需章首预测/章中核对/章末回忆各一，且揭晓必附正确答案与常见错法（Kornell 等 2009）"
                )
            if n_pre and not (n_callout or "答案" in body):
                warnings.append("有'先猜后看'但未见答案区（C3：预测试效应以随后给出正确答案为前提，只提问不算）")

    # Mermaid 围栏
    mok, mmsg = check_mermaid_blocks(raw)
    if not mok:
        warnings.append(mmsg)

    record["errors"] = errors
    record["warnings"] = warnings
    return errors, warnings, record


def collect_files(root, theme, single):
    if single:
        p = Path(single)
        return [p] if p.is_file() else sys.exit(f"错误: 文件不存在 {single}")
    base = root / theme if theme else root
    if not base.exists():
        sys.exit(f"错误: 目录不存在 {base}")
    return sorted(base.rglob("*.md"))


def _coverage_key(value):
    """只归一化格式，不推断人物、成果的别名或近义词。"""
    import unicodedata
    value = unicodedata.normalize("NFKC", value or "").casefold()
    value = value.translate(str.maketrans({"−": "-", "–": "-", "—": "-"}))
    return " ".join(value.split())


def _node_covers(label, fig, ach, node_year, card_year):
    """只有人物、成果与年份都一致才算覆盖；不确定的卡片留待复核。"""
    # 时间线模板使用「人物 · 成果」。保留成果中的后续分隔符。
    person, sep, achievement = label.partition("·")
    expected = tuple(map(_coverage_key, (person, achievement, node_year)))
    actual = tuple(map(_coverage_key, (fig, ach, card_year)))
    return bool(sep and all(expected) and expected == actual)


def run_coverage(root, theme, require_full):
    """覆盖度检查：对照时间线总图节点与已沉淀叙事卡片，输出覆盖率矩阵。

    对标 agent-skills-toolkit 的 CI 覆盖报告：'讲完'不等于'完成'，
    未覆盖节点必须可见、可追踪。--require-full 时未覆盖视为 error。
    """
    if not theme:
        sys.exit("错误: --coverage 必须搭配 --theme 使用")
    base = root / theme
    total_file = base / f"{theme}-叙事时间线总图.md"
    if not total_file.exists():
        sys.exit(f"错误: 未找到时间线总图 {total_file}")
    text = total_file.read_text(encoding="utf-8-sig")
    # 提取 mermaid timeline 节点行：  {年份} : {人物} · {成果}
    nodes = []
    for m in re.finditer(r"^\s*(\d{3,4}(?:[−\-]\d{2,4})?)\s*:\s*(.+?)\s*$", text, re.M):
        label = m.group(2).strip()
        if label:
            nodes.append({"year": m.group(1), "label": label})
    # 收集该主题下叙事卡片
    cards = []
    kp = base / "知识点"
    if kp.exists():
        for p in sorted(kp.glob("*.md")):
            try:
                meta, ok, _ = parse_frontmatter(p.read_text(encoding="utf-8-sig"))
            except (UnicodeDecodeError, OSError):
                continue
            if ok and is_narrative_card(meta):
                cards.append({
                    "file": p.stem,
                    "figure": meta.get("figure", ""),
                    "achievement": meta.get("achievement", ""),
                    "year": meta.get("year", ""),
                })
    covered, uncovered = [], []
    for n in nodes:
        hit = False
        for c in cards:
            if _node_covers(n["label"], c["figure"], c["achievement"], n["year"], c["year"]):
                hit = True
                break
        (covered if hit else uncovered).append(n)
    total = len(nodes)
    rate = round(len(covered) / total * 100, 1) if total else 0.0
    print(f"覆盖度报告: {theme}")
    print(f"时间线节点 {total} | 已覆盖 {len(covered)} | 未覆盖 {len(uncovered)} | 覆盖率 {rate}%")
    print("-" * 56)
    for n in nodes:
        mark = "✅" if n in covered else "⬜"
        print(f"{mark} {n['year']} : {n['label']}")
    if uncovered:
        print("-" * 56)
        print("未覆盖节点（列入复习清单待补区）:")
        for n in uncovered:
            print(f"  - {n['year']} : {n['label']}")
    if not total:
        print("未解析到时间线节点，无法确认覆盖完整。")
    return 1 if (require_full and (uncovered or not total)) else 0


def run_audit_pending(files, require_clean):
    """来源清账（P1-7）：列出含'待核实'标记的文件与位置。require_clean 时存在即返回 error。"""
    hits = []
    for p in files:
        try:
            lines = p.read_text(encoding="utf-8-sig").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for i, ln in enumerate(lines, 1):
            if "待核实" in ln:
                hits.append((p, i, ln.strip()[:80]))
    if not hits:
        print("✅ 无'待核实'标记，来源清账通过")
        return 0
    print(f"⚠️ 发现 {len(hits)} 处'待核实'标记（P1-7 清账清单，逐条处置后清零才可收尾）:")
    for p, i, ln in hits:
        print(f"  - {p} :{i}  {ln}")
    return 1 if require_clean else 0


def main():
    ap = argparse.ArgumentParser(description="叙事卡片质量校验")
    ap.add_argument("--root", default=str(DEFAULT_ROOT), help="知识库根目录（默认 E:\\obsidian\\rein）")
    ap.add_argument("--theme", help="只校验指定主题目录（如 考研高数）")
    ap.add_argument("--file", help="只校验单个文件")
    ap.add_argument("--strict", action="store_true", help="年份严格模式")
    ap.add_argument("--json", action="store_true", help="JSON 结构化输出")
    ap.add_argument("--coverage", action="store_true", help="覆盖度检查（对照时间线总图节点与叙事卡片，须搭配 --theme）")
    ap.add_argument("--require-full", action="store_true", help="配合 --coverage：存在未覆盖节点时返回 error（严格完成门）")
    ap.add_argument("--strict-knowledge", action="store_true", help="叙事卡片知识锚点不足 2 件时返回 error（严格知识门）")
    ap.add_argument("--audit-pending", action="store_true", help="列出含'待核实'标记的文件（P1-7 来源清账）")
    ap.add_argument("--require-clean", action="store_true", help="存在'待核实'标记时返回 error（收尾清零门，配合 --theme/--file）")
    ap.add_argument("--density", action="store_true", help="知识密度门（P3-4）：叙事卡片须含'知识深潜'区且 D1-D8 元素 ≥6 项（对标 hello-algo/TheAlgorithms/jwasham/STORM）")
    ap.add_argument("--retrieval", action="store_true", help=f"检索点门（C3）：叙事卡片须有 ≥{RETRIEVAL_MIN} 处先答后看（先猜后看/折叠答案/待答条目），依据预测试效应（Kornell 等 2009）")
    args = ap.parse_args()

    if args.coverage:
        sys.exit(run_coverage(Path(args.root), args.theme, args.require_full))

    root = Path(args.root)
    files = collect_files(root, args.theme, args.file)
    if args.audit_pending or args.require_clean:
        sys.exit(run_audit_pending(files, args.require_clean))
    index = build_index(root)

    all_errors, all_warnings, records = [], [], []
    for f in files:
        errors, warnings, record = check_file(f, root, index, args.strict, args.json, args.strict_knowledge, args.density, args.retrieval)
        all_errors.extend(errors)
        all_warnings.extend(warnings)
        records.append(record)

        if args.json:
            continue
        sev = "❌" if errors else ("⚠️" if warnings else "✅")
        print(f"{sev} {f.relative_to(root) if f.is_relative_to(root) else f}")
        for e in errors:
            print(f"    ❌ {e}")
        for w in warnings:
            print(f"    ⚠️ {w}")

    summary = {
        "checked": len(files),
        "errors": len(all_errors),
        "warnings": len(all_warnings),
        "files": records,
    }
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print("-" * 56)
        print(f"校验 {len(files)} 个文件 | 错误 {len(all_errors)} | 警告 {len(all_warnings)}")
        if not files:
            print("（未找到 .md 文件）")

    sys.exit(1 if all_errors else 0)


if __name__ == "__main__":
    main()
