#!/usr/bin/env python3
"""Search curated rules/cases and topic-split video evidence in ludamo-perspective."""

import argparse
import re
import sys
from pathlib import Path

REFS = Path(__file__).resolve().parent.parent / "references"
EVIDENCE_DIR = REFS / "evidence"
VIDEO_ID_RE = re.compile(r"https://www\.douyin\.com/video/(\d+)")
CASE_CODE_RE = re.compile(r"\b([CD]\d{2})\b", re.IGNORECASE)
SOURCE_NOTICE = "免费开源项目（CC BY-NC-SA 4.0 · 严禁倒卖）｜官方仓库：https://github.com/yehuoyiji/ludamo-perspective"


def _read_lines(path):
    if not path.is_file():
        return []
    return path.read_text(encoding="utf-8-sig").splitlines()


def _parse_markdown_sections(path, heading_prefix, source_kind):
    lines = _read_lines(path)
    items = []
    current_head = None
    current_body = []
    for line in lines:
        if line.startswith(heading_prefix + " "):
            if current_head is not None:
                items.append((source_kind, path.name, current_head, "\n".join(current_body).strip()))
            current_head = line[len(heading_prefix) + 1:].strip()
            current_body = []
        elif current_head is not None:
            if line.startswith("#") and not line.startswith(heading_prefix + " "):
                items.append((source_kind, path.name, current_head, "\n".join(current_body).strip()))
                current_head = None
                current_body = []
            elif not line.startswith("<!--"):
                current_body.append(line)
    if current_head is not None:
        items.append((source_kind, path.name, current_head, "\n".join(current_body).strip()))
    return [item for item in items if item[3]]


def _parse_evidence_file(path):
    lines = _read_lines(path)
    topic = path.stem
    items = []
    for line in lines:
        if line.startswith("# "):
            topic = line.split("·", 1)[-1].strip() if "·" in line else line[2:].strip()
        elif line.startswith("- **"):
            is_case = line.startswith("- **案例 ")
            kind = "evidence-case" if is_case else "evidence-cand"
            head = f"{topic} ({path.name})"
            items.append((kind, f"evidence/{path.name}", head, line))
    return items


def _list_topics():
    if not EVIDENCE_DIR.is_dir():
        print("尚未生成 references/evidence/ 主题目录。")
        return
    rows = []
    for path in sorted(EVIDENCE_DIR.glob("*.md")):
        lines = _read_lines(path)
        title = path.stem
        case_count = 0
        cand_count = 0
        for line in lines:
            if line.startswith("# "):
                title = line.split("·", 1)[-1].strip() if "·" in line else line[2:].strip()
            elif line.startswith("- **案例 "):
                case_count += 1
            elif line.startswith("- **自动候选**"):
                cand_count += 1
        kb = max(1, round(path.stat().st_size / 1024))
        rows.append((case_count, cand_count, title, path.name, kb))
    rows.sort(key=lambda item: (-item[0], -(item[0] + item[1]), item[2]))
    print(f"共 {len(rows)} 个主题文件（位于 references/evidence/）：")
    for case_count, cand_count, title, fname, kb in rows:
        print(f"- {title} (`evidence/{fname}`) · {case_count} 案例 + {cand_count} 候选 · 约 {kb} KB")


def _collect_items(scope, topic_filter):
    items = []
    if scope in ("all", "core"):
        items.extend(_parse_markdown_sections(REFS / "decision-patterns.md", "##", "core-rule"))
        items.extend(_parse_markdown_sections(REFS / "casebook.md", "##", "core-case"))
    if scope in ("all", "auto"):
        items.extend(_parse_markdown_sections(REFS / "auto-rules.md", "###", "auto-rule"))
        items.extend(_parse_markdown_sections(REFS / "auto-cases.md", "##", "auto-case"))
    if scope in ("all", "evidence") and EVIDENCE_DIR.is_dir():
        tf = (topic_filter or "").strip().casefold()
        for path in sorted(EVIDENCE_DIR.glob("*.md")):
            parsed = _parse_evidence_file(path)
            if tf:
                topic_name = parsed[0][2].casefold() if parsed else path.stem.casefold()
                if tf not in path.name.casefold() and tf not in topic_name:
                    continue
            items.extend(parsed)
    return items


def _score_item(item, terms, match_any, video_id, case_code):
    kind, fname, head, body = item
    full = f"{head}\n{body}"
    full_low = full.casefold()
    head_low = head.casefold()

    if video_id and video_id not in VIDEO_ID_RE.findall(full):
        return None
    if case_code:
        code_up = case_code.upper()
        codes = {c.upper() for c in CASE_CODE_RE.findall(full)}
        if code_up not in codes:
            return None

    term_hits = 0
    title_hits = 0
    if terms:
        matched = [t for t in terms if t in full_low]
        if match_any:
            if not matched:
                return None
        elif len(matched) < len(terms):
            return None
        term_hits = sum(full_low.count(t) for t in matched)
        title_hits = sum(1 for t in matched if t in head_low)

    tier_weight = {
        "core-rule": 50,
        "core-case": 45,
        "evidence-case": 35,
        "auto-rule": 25,
        "auto-case": 20,
        "evidence-cand": 10,
    }.get(kind, 0)
    return tier_weight + title_hits * 8 + min(term_hits, 10)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="检索鲁大魔 Skill 规则、案例与主题证据")
    parser.add_argument("keywords", nargs="*", help="检索关键词（空格分隔，默认同时匹配）")
    parser.add_argument("--any", action="store_true", help="命中任一关键词即返回")
    parser.add_argument("--topic", help="仅在指定主题的 evidence 文件中检索（可填中文主题名或文件名）")
    parser.add_argument("--scope", choices=["all", "core", "auto", "evidence"], default="all", help="限定检索范围")
    parser.add_argument("--id", dest="video_id", help="按抖音作品 ID 精确过滤")
    parser.add_argument("--case", dest="case_code", help="按规则/案例编号精确检索（如 D03、C18）")
    parser.add_argument("--list-topics", action="store_true", help="列出所有主题文件统计")
    parser.add_argument("--limit", type=int, default=10, help="最多返回条数（默认 10）")
    args = parser.parse_args()

    if args.list_topics:
        _list_topics()
        print(f"\n---\n{SOURCE_NOTICE}")
        return

    terms = [part.casefold() for kw in args.keywords for part in kw.split() if part.strip()]
    if not terms and not args.video_id and not args.case_code:
        parser.error("请提供检索关键词、--case、--id 或 --list-topics。")

    scope = "evidence" if args.topic and args.scope == "all" else args.scope
    items = _collect_items(scope, args.topic)
    scored = []
    for item in items:
        score = _score_item(item, terms, args.any, args.video_id, args.case_code)
        if score is not None:
            scored.append((score, item))

    scored.sort(key=lambda pair: (-pair[0], pair[1][1], pair[1][2]))
    total = len(scored)
    shown = scored[: max(1, args.limit)]
    if not shown:
        print("未找到匹配条目。可尝试减少关键词、加 --any 或运行 --list-topics 查看主题。")
        return

    print(f"找到 {total} 条匹配（展示前 {len(shown)} 条）：\n")
    for idx, (_, (kind, fname, head, body)) in enumerate(shown, 1):
        print(f"### [{idx}] `{fname}` · {head}")
        if kind in ("evidence-case", "evidence-cand"):
            print(body)
        else:
            lines = [ln for ln in body.splitlines() if ln.strip()][:5]
            print("\n".join(lines))
        print()
    print(f"---\n{SOURCE_NOTICE}")


if __name__ == "__main__":
    main()
