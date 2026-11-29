#!/usr/bin/env python3
"""Validate a persona runtime-state JSON file without third-party packages."""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

STATE_KEYS = {
    "threat_cues",
    "social_evaluation",
    "attachment_cues",
    "cognitive_load",
    "energy_constraint",
    "reward_cues",
}
CONFIDENCE = {"unknown", "low", "medium", "high"}
OUTCOMES = {"pending", "hit", "partial", "miss"}
EID = re.compile(r"^(?:E\d+|external:.+|session:.+)$")


def parse_time(value):
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None


def valid_eids(value):
    return isinstance(value, list) and all(isinstance(x, str) and EID.match(x) for x in value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("state_file", type=Path)
    args = parser.parse_args()
    errors, warnings = [], []
    try:
        data = json.loads(args.state_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"✗ 无法读取 JSON：{exc}")
        return 2

    for key in ("schema_version", "persona_id", "scene_id", "as_of", "state", "prediction_log"):
        if key not in data:
            errors.append(f"缺字段 {key}")
    if parse_time(data.get("as_of")) is None:
        errors.append("as_of 必须是 ISO 8601 日期时间")

    state = data.get("state", {})
    if not isinstance(state, dict):
        errors.append("state 必须是对象")
        state = {}
    missing = STATE_KEYS - set(state)
    extra = set(state) - STATE_KEYS
    if missing:
        errors.append("state 缺项：" + ", ".join(sorted(missing)))
    if extra:
        warnings.append("未识别的状态项：" + ", ".join(sorted(extra)))

    for key in sorted(STATE_KEYS & set(state)):
        item = state[key]
        if not isinstance(item, dict):
            errors.append(f"{key} 必须是对象")
            continue
        level = item.get("level", "missing")
        confidence = item.get("confidence", "missing")
        eids = item.get("evidence_ids")
        if level is not None and (isinstance(level, bool) or not isinstance(level, int) or not 0 <= level <= 3):
            errors.append(f"{key}.level 只能是 null 或 0–3 整数")
        if confidence not in CONFIDENCE:
            errors.append(f"{key}.confidence 必须是 unknown/low/medium/high")
        if not valid_eids(eids):
            errors.append(f"{key}.evidence_ids 必须是 E001、external:… 或 session:… 列表")
        elif level is not None and not eids:
            errors.append(f"{key} 已赋值但没有证据 ID")
        if level is None and confidence != "unknown":
            warnings.append(f"{key} 为未知，confidence 通常也应为 unknown")
        if level == 3 and confidence in {"unknown", "low"}:
            warnings.append(f"{key}=3 但证据置信度低，请复核强事件锚点")

    logs = data.get("prediction_log", [])
    if not isinstance(logs, list):
        errors.append("prediction_log 必须是数组")
        logs = []
    seen = set()
    for i, item in enumerate(logs):
        label = f"prediction_log[{i}]"
        if not isinstance(item, dict):
            errors.append(f"{label} 必须是对象")
            continue
        pid = item.get("prediction_id")
        if not isinstance(pid, str) or not pid:
            errors.append(f"{label} 缺 prediction_id")
        elif pid in seen:
            errors.append(f"{label} prediction_id 重复：{pid}")
        else:
            seen.add(pid)
        created = parse_time(item.get("created_at"))
        observed = parse_time(item.get("observed_at"))
        if created is None:
            errors.append(f"{label}.created_at 无效")
        outcome = item.get("outcome")
        if outcome not in OUTCOMES:
            errors.append(f"{label}.outcome 必须是 pending/hit/partial/miss")
        if not item.get("prediction"):
            errors.append(f"{label} 缺事前预测文本")
        if outcome != "pending":
            if observed is None:
                errors.append(f"{label} 已有结果但 observed_at 无效")
            if not item.get("observation"):
                errors.append(f"{label} 已有结果但缺 observation")
            if not valid_eids(item.get("observation_evidence_ids")) or not item.get("observation_evidence_ids"):
                errors.append(f"{label} 已有结果但缺外部观察证据")
        if created and observed and observed < created:
            errors.append(f"{label} 的结果时间早于预测时间")

    queue = data.get("revision_queue", [])
    if not isinstance(queue, list):
        errors.append("revision_queue 必须是数组")
    else:
        for i, item in enumerate(queue):
            if not isinstance(item, dict) or not item.get("claim") or not valid_eids(item.get("evidence_ids")):
                errors.append(f"revision_queue[{i}] 需要 claim 和有效 evidence_ids")

    for msg in errors:
        print(f"✗ {msg}")
    for msg in warnings:
        print(f"! {msg}")
    if errors:
        print(f"状态校验失败：{len(errors)} 个错误，{len(warnings)} 个提醒。")
        return 1
    print(f"✓ 状态结构合法；{len(logs)} 条预测，{len(warnings)} 个提醒。")
    print("  说明：这里只校验结构和时间顺序，不验证人物判断是否准确。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
