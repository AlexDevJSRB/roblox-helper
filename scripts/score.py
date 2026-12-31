"""Считает взвешенную оценку идеи из JSON, сохраняя баллы и применённые потолки."""
import argparse
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

WEIGHTS = dict(demand=20, gap=15, retention=15, roblox_fit=10, virality=10,
               speed=10, monetization=10, updates=5, timing=5)
TIERS = ("S", "A", "B", "C", "D")


def calculate(data):
    gate = data.get("stop_rule")
    if gate:
        return {"total": None, "tier": "D", "stop_rule": gate}
    rows = data["criteria"]
    if set(rows) != set(WEIGHTS):
        raise ValueError("Заполни девять критериев")
    points, downgrades = {}, []
    for key, weight in WEIGHTS.items():
        row = rows[key]
        try:
            value = Decimal(str(row["score"]))
        except InvalidOperation as error:
            raise ValueError(f"{key}: балл должен быть числом") from error
        if not value.is_finite() or not 0 <= value <= 10:
            raise ValueError(f"{key}: оценка должна быть от 0 до 10")
        if not str(row.get("evidence", "")).strip():
            raise ValueError(f"{key}: требуется объяснение оценки")
        if value > 4 and not row.get("anchored"):
            value = Decimal(4)
            downgrades.append(key)
        points[key] = Decimal(weight) * value / Decimal(10)
    if data.get("demand_outside_only") and points["demand"] > 14:
        points["demand"] = Decimal(14)
        downgrades.append("demand_outside_only")
    total = sum(points.values())
    raw = next(t for t, minimum in zip(TIERS, (85, 70, 55, 40, 0)) if total >= minimum)
    tier = raw
    for flag, limit in (("saturated_without_twist", "C"), ("demand_unverified", "B")):
        if data.get(flag) and TIERS.index(tier) < TIERS.index(limit):
            tier = limit
            downgrades.append(flag)
    support = sum(bool(rows[k].get("market_fact")) for k in ("demand", "gap", "timing"))
    confidence = "высокая" if support == 3 else "средняя" if support == 2 else "низкая"
    return dict(points={k: str(v) for k, v in points.items()}, total=str(total),
                raw_tier=raw, tier=tier, confidence=confidence, applied=downgrades)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("card", type=Path)
    args = parser.parse_args()
    data = json.loads(args.card.read_text())
    print(json.dumps(calculate(data), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
