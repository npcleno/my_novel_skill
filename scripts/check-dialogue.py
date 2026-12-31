#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话质量自检：按个人规则 D-01 ~ D-09 检测「新手对话通病」的疑似项。

用法：
    python3 check-dialogue.py <章节文件.md>
    cat <章节文件.md> | python3 check-dialogue.py

检查项：
    [PURE]   连续 >=3 行纯台词，没有任何动作 / 神态 / 环境细节
    [TAG]    句尾「XX说 / XX道」式裸标签
    [NOACT]  较长台词（>=20 字）附近没有动作 / 神态词
    [REPEAT] 动作衔接词高频重复（同一词 >=3 次）
    [RATE]   带动作神态的对话行占比过低
    [FORMAT] 格式事故：单字逗号链、字间分隔符/空格、Markdown 分割线、中文混半角标点、异常连续标点、连续空行

说明：脚本只报疑似项，不做终审；有意保留的冷感短句风格可在交付说明里注明。
[FORMAT] 为硬问题，交付前必须修（对应规则 D-10）。
退出码恒为 0，不阻塞流程。
"""

import re
import sys
from collections import Counter

QUOTE_RE = re.compile(r'[“"]([^”"]+)[”"]|「([^」]+)」|『([^』]+)』')

# 动作 / 神态 / 环境微变化的常见字词（用于判断一行里有没有画面锚点）
ACTION_WORDS = [
    "眼", "眉", "唇", "嘴角", "手", "指", "肩", "背", "头", "颈", "喉", "胸口", "下颌", "脸",
    "攥", "握", "捏", "揪", "扯", "垂", "抬", "偏", "侧", "靠", "倚", "退", "俯", "弯",
    "笑", "叹", "咬", "颤", "抖", "呼吸", "顿", "停", "僵", "绷", "盯", "瞥", "睨", "看", "望",
    "转身", "低头", "抬头", "点头", "摇头", "沉默", "压低", "哑", "轻哼", "嗤", "蹙", "皱",
    "眸光", "视线", "目光", "脸色", "神色", "神情", "声音", "语气", "语调",
]

# 句尾裸标签：「……她说。」「……XX 道。」
TAG_END_RE = re.compile(
    r'[”」』"]\s*[，,]?\s*[\u4e00-\u9fa5]{1,3}\s*(?:说道|说|道|问|答|喊|叫|吼)[。！？!?…]*\s*$'
)

# 格式事故（交付前硬检查，对应 D-10）
FMT_COMMA_CHAIN = re.compile(r'(?:[\u4e00-\u9fa5]，){4,}')
FMT_SEP = re.compile(r'(?:[\u4e00-\u9fa5][·・|｜/／]){2,}[\u4e00-\u9fa5]')
FMT_SPACED = re.compile(r'(?:[\u4e00-\u9fa5][ \t]){4,}[\u4e00-\u9fa5]')
FMT_DIVIDER = re.compile(r'^\s*[-—*_=]{3,}\s*$')
FMT_HALF = re.compile(r'[\u4e00-\u9fa5][,.;:!?][\u4e00-\u9fa5]')
FMT_MIX = re.compile(r'[，。、；：]{2,}')

FMT_LABEL = {
    "COMMA": "单字逗号链，疑似字间加逗号",
    "SEP": "字间分隔符",
    "SPACE": "字间多余空格",
    "DIVIDER": "单独成行的分割线（---/***/___/———）",
    "HALF": "中文句中混用半角标点",
    "MIX": "异常连续标点",
    "BLANK": "连续空行",
}

# 常见动作衔接词（重复堆叠检测）
LINK_WORDS = [
    "停了停", "顿了顿", "缓了缓", "抿了抿唇", "垂头笑了笑", "垂眼", "沉默片刻", "静了几秒",
    "深吸一口气", "扯了扯唇角", "理了理袖口", "攥紧衣角", "偏头", "抬眼",
]


def quote_text(line):
    """返回该行所有引号内容的拼接。"""
    parts = []
    for m in QUOTE_RE.finditer(line):
        parts.append(next(g for g in m.groups() if g is not None))
    return "".join(parts)


def strip_quotes(line):
    return QUOTE_RE.sub("", line)


def is_punct_only(s):
    return re.fullmatch(r'[\s，。！？、；：…—\-\.,!?;:"“”‘’()（）《》] *', s) is not None


def has_action(s):
    return any(w in s for w in ACTION_WORDS)


def check_format(text):
    """格式事故扫描：返回 [(cat, line_no, 片段或说明)]。"""
    found = []
    lines = text.splitlines()
    for i, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line:
            continue
        m = FMT_COMMA_CHAIN.search(line)
        if m:
            found.append(("COMMA", i, f"{FMT_LABEL['COMMA']}「{m.group(0)[:16]}…」"))
        m = FMT_SEP.search(line)
        if m:
            found.append(("SEP", i, f"{FMT_LABEL['SEP']}「{m.group(0)}」 -> 删掉分隔符"))
        m = FMT_SPACED.search(line)
        if m:
            found.append(("SPACE", i, f"{FMT_LABEL['SPACE']}「{m.group(0)[:16]}」"))
        if FMT_DIVIDER.match(line):
            found.append(("DIVIDER", i, f"{FMT_LABEL['DIVIDER']}「{line[:12]}」 -> 删掉该行，用空行分节"))
        m = FMT_HALF.search(line)
        if m:
            found.append(("HALF", i, f"{FMT_LABEL['HALF']}「{m.group(0)}」 -> 改全角"))
        m = FMT_MIX.search(line)
        if m:
            found.append(("MIX", i, f"{FMT_LABEL['MIX']}「{m.group(0)}」"))
    blank_runs = [m for m in re.finditer(r'\n[ \t]*\n[ \t]*\n', text)]
    for m in blank_runs[:5]:
        ln = text.count('\n', 0, m.start()) + 2
        found.append(("BLANK", ln, f"{FMT_LABEL['BLANK']}（{m.group(0).count(chr(10)) - 1} 个空行）-> 压成一个空行"))
    return found


def check(text):
    lines = text.splitlines()
    issues = []
    dialog_lines = []
    tag_lines = []
    pure_run = []
    action_count = 0

    for i, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line:
            if len(pure_run) >= 3:
                issues.append(("PURE", pure_run[0], pure_run[-1], len(pure_run)))
            pure_run = []
            continue

        qt = quote_text(line)
        outside = strip_quotes(line)
        is_dialog = len(qt) >= 2

        if is_dialog:
            dialog_lines.append(i)
            if has_action(outside) or has_action(qt):
                action_count += 1
            is_pure = (not has_action(outside)) and (
                is_punct_only(outside) or len(re.sub(r'\s', '', outside)) <= 4
            )
            if is_pure:
                pure_run.append(i)
            else:
                if len(pure_run) >= 3:
                    issues.append(("PURE", pure_run[0], pure_run[-1], len(pure_run)))
                pure_run = []
            if len(qt) >= 20 and not has_action(outside):
                issues.append(("NOACT", i, i, len(qt)))
            if TAG_END_RE.search(line):
                tag_lines.append(i)
        else:
            if len(pure_run) >= 3:
                issues.append(("PURE", pure_run[0], pure_run[-1], len(pure_run)))
            pure_run = []

    if len(pure_run) >= 3:
        issues.append(("PURE", pure_run[0], pure_run[-1], len(pure_run)))

    # 动作衔接词重复
    rep = []
    for w in LINK_WORDS:
        c = text.count(w)
        if c >= 3:
            rep.append((w, c))

    # 汇总统计
    d_total = len(dialog_lines)
    tag_total = len(tag_lines)
    out = []
    out.append("对话自检报告")
    out.append(f"文本行数：{len(lines)}　对话行：{d_total}　带动作/神态：{action_count}"
               + (f"（{round(action_count / d_total * 100)}%）" if d_total else "")
               + f"　句尾裸标签：{tag_total}")

    fmt_issues = check_format(text)
    n_issue_types = 0
    if fmt_issues:
        n_issue_types += 1
        out.append("")
        out.append(f"[FORMAT] 格式异常（交付前必须修，D-10）共 {len(fmt_issues)} 处：")
        for cat, ln, detail in fmt_issues[:12]:
            out.append(f"  第 {ln} 行：{detail}")
        if len(fmt_issues) > 12:
            out.append(f"  ……另有 {len(fmt_issues) - 12} 处")
        out.append("  修法：删多余逗号/分隔符，半角标点改全角，分割线删行；"
                   "`normalize-punctuation.js --check` 也能辅助查分割线。")

    if d_total == 0:
        out.append("")
        out.append("未检测到带引号的人物对话，对话项免检。")
        out.append("")
        if n_issue_types == 0:
            out.append("结论：未发现明显通病，可交付。")
        else:
            out.append(f"结论：发现 {n_issue_types} 类疑似问题（格式类），先修再交。")
        return "\n".join(out)

    pure_issues = [x for x in issues if x[0] == "PURE"]
    if pure_issues:
        n_issue_types += 1
        out.append("")
        out.append("[PURE] 连续纯台词（无动作/神态/环境细节）：")
        for _, a, b, n in pure_issues[:8]:
            out.append(f"  第 {a}–{b} 行：连续 {n} 行纯台词 -> 按万能公式补动作/神态/微心理")

    noact_issues = [x for x in issues if x[0] == "NOACT"]
    if noact_issues:
        n_issue_types += 1
        out.append("")
        out.append("[NOACT] 较长台词缺少动作/神态锚点：")
        for _, ln, _, ln_len in noact_issues[:10]:
            out.append(f"  第 {ln} 行：台词约 {ln_len} 字，该行无动作/神态词")

    if tag_total and (tag_total >= 3 or tag_total / d_total > 0.5):
        n_issue_types += 1
        out.append("")
        out.append(f"[TAG] 句尾裸「XX说/XX道」共 {tag_total} 处（占对话行 {round(tag_total / d_total * 100)}%）：")
        out.append("  行号：" + "、".join(str(x) for x in tag_lines[:15])
                   + (" ……" if tag_total > 15 else ""))
        out.append("  建议：改用动作衔接，或按语气替换为对白辅助动词")

    if rep:
        n_issue_types += 1
        out.append("")
        out.append("[REPEAT] 动作衔接词高频重复：")
        for w, c in rep:
            out.append(f"  「{w}」出现 {c} 次 -> 换用其他动作或减少停顿词")

    if d_total >= 5 and action_count / d_total < 0.4:
        n_issue_types += 1
        out.append("")
        out.append(f"[RATE] 带动作/神态的对话行仅占 {round(action_count / d_total * 100)}%"
                   f"（低于 40%） -> 对话画面感不足，检查是否在纯台词堆字")

    out.append("")
    if n_issue_types == 0:
        out.append("结论：未发现明显通病，可交付。")
    else:
        out.append(f"结论：发现 {n_issue_types} 类疑似问题。按 references/dialogue-craft.md 判断并修改；"
                   "有意保留的风格在交付说明里注明。")
    return "\n".join(out)


def main():
    if len(sys.argv) > 1:
        path = sys.argv[1]
        try:
            with open(path, encoding="utf-8") as f:
                text = f.read()
        except OSError as e:
            print(f"读取失败：{e}")
            return 0
    else:
        text = sys.stdin.read()
    print(check(text))
    return 0


if __name__ == "__main__":
    sys.exit(main())
