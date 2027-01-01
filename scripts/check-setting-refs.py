#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""设定条目反查（W-14）：按 设定索引.md 扫正文，列出每个条目出现在哪些节、各几次。

用法：
  python3 check-setting-refs.py <正文.md> <设定索引.md>
  python3 check-setting-refs.py <正文.md> --word 林知夏 --word 押金

设定索引.md 格式（每行一条，Markdown 表格）：
  | 条目 | 类别 | 内容 | 检索词 |
  |---|---|---|---|
  | R01 | 人物 | 林知夏，花艺师 | 林知夏、知夏 |
  | R02 | 金额 | 九万里押金五万 | 九万、押金 |

说明：
- 检索词用 、，,/；或空格分隔；同一条目的多个检索词命中的次数累加。
- 正文按 Markdown 标题（# 开头）分节；没有标题时按全文一节统计。
- 改设定 / 改事实类正文前先跑一遍：看受影响节号 → 逐节按 W-06 回查；
  改完再跑一遍：旧条目应清零、新条目应到位。
- 纯标准库，本地运行，不联网。
"""

import argparse
import re
import sys

HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s*(.+?)\s*$")
SPLIT_RE = re.compile(r"[、,，;；/｜|\s]+")
SEP_RE = re.compile(r":?-{2,}:?")


def split_sections(text):
    """按 Markdown 标题切节，返回 [(节名, 正文), ...]。"""
    sections = []
    label = None
    buf = []
    for line in text.splitlines():
        m = HEADING_RE.match(line)
        if m:
            if label is not None:
                sections.append((label, "\n".join(buf)))
            elif "\n".join(buf).strip():
                sections.append(("导语", "\n".join(buf)))
            label = m.group(1).strip() or "（未命名）"
            buf = []
        else:
            buf.append(line)
    if label is not None:
        sections.append((label, "\n".join(buf)))
    elif "\n".join(buf).strip():
        sections.append(("全文", "\n".join(buf)))
    if not sections:
        sections = [("全文", text)]
    return sections


def parse_index(text):
    """解析 设定索引.md 的表格，返回 [(条目, 类别, 内容, [检索词]), ...]。"""
    entries = []
    for raw in text.splitlines():
        s = raw.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 3:
            continue
        if all(not c or SEP_RE.fullmatch(c) for c in cells):
            continue  # 分隔行
        if cells[0] in ("条目", "编号", "条目号", "ID", "id"):
            continue  # 表头
        if len(cells) >= 4:
            eid, cat, content, kw = cells[0], cells[1], cells[2], cells[3]
        else:  # | 条目 | 内容 | 检索词 |
            eid, cat, content, kw = cells[0], "—", cells[1], cells[2]
        words = [w for w in SPLIT_RE.split(kw) if w]
        if not eid or not words:
            continue
        entries.append((eid, cat, content, words))
    return entries


def clip(text, n=18):
    text = text.strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def scan(sections, entries):
    rows = []
    for eid, cat, content, words in entries:
        hits = []
        total = 0
        for label, body in sections:
            n = sum(body.count(w) for w in words)
            if n:
                hits.append((label, n))
                total += n
        rows.append((eid, cat, content, hits, total))
    return rows


def render(rows, body_path, sections, words_mode=False):
    out = []
    out.append("# 设定引用索引（正文：%s ｜ %d 节）" % (body_path, len(sections)))
    out.append("")
    if words_mode:
        out.append("| 关键词 | 命中节号（次数） | 合计 |")
        out.append("|---|---|---|")
        for _eid, _cat, content, hits, total in rows:
            loc = "、".join("%s（%d）" % (label, n) for label, n in hits) or "—"
            out.append("| %s | %s | %d |" % (content, loc, total))
        out.append("")
        out.append("提示：逐条看命中节上下文，确认要改的句子与不用动的地方（W-06 / W-07）。")
        return "\n".join(out)

    out.append("| 条目 | 类别 | 内容 | 命中节号（次数） | 合计 |")
    out.append("|---|---|---|---|---|")
    for eid, cat, content, hits, total in rows:
        loc = "、".join("%s（%d）" % (label, n) for label, n in hits) or "—"
        out.append("| %s | %s | %s | %s | %d |" % (eid, cat, clip(content), loc, total))
    zeros = [eid for eid, _c, _t, _h, total in rows if total == 0]
    out.append("")
    out.append("未命中条目（0 次）：" + ("、".join(zeros) if zeros else "无"))
    out.append("提示：改设定前先看受影响节，逐节按 W-06 回查；改完再跑一遍，旧条目应清零、新条目应到位。")
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description="设定条目反查（W-14）：按设定索引扫正文，输出条目出现的节号与次数。")
    p.add_argument("body", help="正文文件（.md，按 # 标题分节）")
    p.add_argument("index", nargs="?", help="设定索引文件（.md 表格）")
    p.add_argument("--word", action="append", default=[], help="直接查关键词，可重复；不带索引文件时使用")
    p.add_argument("--strict", action="store_true", help="有未命中条目时返回码 1")
    args = p.parse_args(argv)

    if not args.index and not args.word:
        p.error("需要提供 设定索引.md，或用 --word 指定关键词")

    try:
        with open(args.body, encoding="utf-8") as f:
            body = f.read()
    except OSError as e:
        print("读取正文失败：%s" % e, file=sys.stderr)
        return 2

    entries = []
    words_mode = False
    if args.index:
        try:
            with open(args.index, encoding="utf-8") as f:
                idx_text = f.read()
        except OSError as e:
            print("读取设定索引失败：%s" % e, file=sys.stderr)
            return 2
        entries.extend(parse_index(idx_text))
        if not args.word and not entries:
            print("设定索引里没有解析到表格条目（需要 | 条目 | 类别 | 内容 | 检索词 | 四列）", file=sys.stderr)
            return 2
    if args.word:
        if not entries:
            words_mode = True
        for i, w in enumerate(args.word, 1):
            entries.append(("W%02d" % i, "关键词", w, [w]))

    sections = split_sections(body)
    rows = scan(sections, entries)
    print(render(rows, args.body, sections, words_mode=words_mode))

    if args.strict and any(total == 0 for _e, _c, _t, _h, total in rows):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
