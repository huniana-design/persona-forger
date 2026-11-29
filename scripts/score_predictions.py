#!/usr/bin/env python3
"""Score preregistered prediction JSONL and compute a Wilson interval for full hits."""

import argparse
import json
import math
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def parse_time(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def wilson(hits, n, z=1.959963984540054):
    if n == 0:
        return None
    p = hits / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return {"low": round(max(0.0, center - half), 6), "high": round(min(1.0, center + half), 6)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    counts = Counter()
    errors = []
    seen = set()
    weighted_total = 0.0
    lines = args.predictions.read_text(encoding="utf-8-sig").splitlines()
    for lineno, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"第{lineno}行 JSON 无效：{exc.msg}")
            continue
        pid = item.get("prediction_id")
        if not pid:
            errors.append(f"第{lineno}行缺 prediction_id")
        elif pid in seen:
            errors.append(f"第{lineno}行 prediction_id 重复：{pid}")
        else:
            seen.add(pid)
        outcome = item.get("outcome", "pending")
        if outcome not in {"pending", "hit", "partial", "miss"}:
            errors.append(f"第{lineno}行 outcome 无效：{outcome}")
            continue
        counts[outcome] += 1
        created, observed = parse_time(item.get("created_at")), parse_time(item.get("observed_at"))
        if created is None:
            errors.append(f"第{lineno}行 created_at 无效")
        if outcome != "pending":
            if observed is None:
                errors.append(f"第{lineno}行已有结果但 observed_at 无效")
            if not item.get("observation"):
                errors.append(f"第{lineno}行已有结果但缺 observation")
            if created and observed and observed < created:
                errors.append(f"第{lineno}行结果早于预测")
            weighted_total += {"hit": 1.0, "partial": 0.5, "miss": 0.0}[outcome]

    resolved = counts["hit"] + counts["partial"] + counts["miss"]
    result = {
        "total_records": sum(counts.values()),
        "resolved": resolved,
        "pending": counts["pending"],
        "hit": counts["hit"],
        "partial": counts["partial"],
        "miss": counts["miss"],
        "full_hit_rate": round(counts["hit"] / resolved, 6) if resolved else None,
        "full_hit_wilson_95": wilson(counts["hit"], resolved),
        "weighted_score_hit1_partial05_miss0": round(weighted_total / resolved, 6) if resolved else None,
        "validation_errors": errors,
        "interpretation": "Wilson区间只描述这批已解决预测的二项命中比例；不校正题目难度、依赖关系或选择偏差。",
    }
    if resolved < 20:
        result["small_sample_warning"] = "已解决预测少于20条；优先报告原始计数，不作稳定准确率结论。"
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    print(rendered)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered + "\n", encoding="utf-8")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
