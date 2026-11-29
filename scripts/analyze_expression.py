#!/usr/bin/env python3
"""Descriptive expression statistics for one speaker in a UTF-8 transcript."""

import argparse
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF]")
DATE_ONLY = re.compile(r"^\s*(?:\d{2,4}[-/.年]){1,3}\d{0,2}(?:日)?\s*$")


def percentile_nearest(values, p):
    if not values:
        return None
    ordered = sorted(values)
    rank = max(1, min(len(ordered), round(p * len(ordered) + 0.499999)))
    return ordered[rank - 1]


def visible_len(text):
    return len(re.sub(r"\s+", "", text))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transcript", type=Path)
    parser.add_argument("--speaker", help="Only parse lines beginning with '名字:' or '名字：'")
    parser.add_argument("--out", type=Path, help="Write JSON to this path as well as stdout")
    args = parser.parse_args()
    text = args.transcript.read_text(encoding="utf-8-sig")
    messages = []
    if args.speaker:
        prefix = re.compile(r"^\s*" + re.escape(args.speaker) + r"\s*[:：]\s*(.+?)\s*$")
        for line in text.splitlines():
            match = prefix.match(line)
            if match and match.group(1).strip():
                messages.append(match.group(1).strip())
    else:
        messages = [line.strip() for line in text.splitlines() if line.strip() and not DATE_ONLY.match(line)]

    if not messages:
        print("✗ 没有匹配到消息；检查说话人前缀或文本编码。", file=sys.stderr)
        return 2

    lengths = [visible_len(m) for m in messages]
    sentences = []
    for message in messages:
        parts = [p.strip() for p in re.split(r"[。！？!?]+|\.{3,}|…+", message) if p.strip()]
        if parts:
            sentences.extend(parts)
        else:
            sentences.append(message)
    sentence_lengths = [visible_len(s) for s in sentences if visible_len(s)]
    n = len(messages)
    result = {
        "method": "descriptive_text_statistics_v1",
        "speaker": args.speaker,
        "message_count": n,
        "message_length_chars": {
            "mean": round(statistics.fmean(lengths), 3),
            "median": statistics.median(lengths),
            "p90_nearest_rank": percentile_nearest(lengths, 0.9),
            "min": min(lengths),
            "max": max(lengths),
        },
        "sentence_count": len(sentence_lengths),
        "sentence_length_chars": {
            "mean": round(statistics.fmean(sentence_lengths), 3) if sentence_lengths else None,
            "median": statistics.median(sentence_lengths) if sentence_lengths else None,
        },
        "rates_per_message": {
            "short_reply_le_2_chars": round(sum(x <= 2 for x in lengths) / n, 6),
            "question": round(sum(bool(re.search(r"[？?]", m)) for m in messages) / n, 6),
            "ellipsis": round(sum(bool(re.search(r"…|\.{3,}", m)) for m in messages) / n, 6),
            "terminal_punctuation": round(sum(bool(re.search(r"[。！？!?…~～]$", m)) for m in messages) / n, 6),
            "emoji": round(sum(bool(EMOJI.search(m)) for m in messages) / n, 6),
        },
        "top_repeated_messages": [
            {"message": msg, "count": count}
            for msg, count in Counter(messages).most_common(10) if count > 1
        ],
        "caveats": [
            "每条匹配行视为一条消息；多行消息需在预处理时合并。",
            "句长按中英文终止标点与省略号切分，不等于语言学分句。",
            "这些统计只描述输入样本，不是稳定人格参数或神经心理测量。",
            "沉默和回复延迟必须另有完整时间戳与未回复记录，不能由本脚本推断。",
        ],
    }
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    print(rendered)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
