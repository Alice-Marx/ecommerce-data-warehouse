#!/usr/bin/env python3
"""Aggregate small e-commerce mock data into a static dashboard JSON file."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from local_dq import validate_data  # noqa: E402


VALID_STATUSES = {"COMPLETED", "SHIPPED", "PAID"}
SEGMENTS = ["重要价值用户", "重要发展用户", "重要保持用户", "重要挽留用户", "一般用户"]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def decimal(value: str) -> Decimal:
    return Decimal(value or "0")


def ratio(numerator: Decimal | int, denominator: Decimal | int) -> float:
    return float(Decimal(numerator) / Decimal(denominator)) if denominator else 0.0


def date_range(start: date, end: date) -> list[str]:
    return [(start + timedelta(days=offset)).isoformat() for offset in range((end - start).days + 1)]


def score_users(users: list[dict[str, Any]], field: str, higher_is_better: bool) -> None:
    ordered = sorted(users, key=lambda item: item[field], reverse=higher_is_better)
    total = len(ordered)
    for index, user in enumerate(ordered):
        user[field + "_score"] = max(1, 5 - int(index * 5 / total)) if total else 1


def build_payload(input_dir: Path) -> dict[str, Any]:
    users = read_csv(input_dir / "users.csv")
    products = read_csv(input_dir / "products.csv")
    orders = read_csv(input_dir / "orders.csv")
    items = read_csv(input_dir / "order_items.csv")
    payments = read_csv(input_dir / "payments.csv")
    refunds = read_csv(input_dir / "refunds.csv")
    events = read_csv(input_dir / "behavior_events.csv")

    product_map = {row["product_id"]: row for row in products}
    valid_orders = {row["order_id"]: row for row in orders if row["order_status"] in VALID_STATUSES}
    order_dates = [date.fromisoformat(row["dt"]) for row in valid_orders.values()]
    start_date = min(order_dates)
    end_date = max(order_dates)
    all_dates = date_range(start_date, end_date)

    daily_orders: dict[str, dict[str, Any]] = {
        day: {"gmv": Decimal(0), "pay_amount": Decimal(0), "orders": set(), "buyers": set(), "paid_orders": set(), "item_count": 0}
        for day in all_dates
    }
    category_stats: dict[str, dict[str, Any]] = {}
    product_stats: dict[str, dict[str, Any]] = {}

    for item in items:
        order = valid_orders.get(item["order_id"])
        if not order:
            continue
        day = order["dt"]
        quantity = int(item["quantity"])
        gmv = decimal(item["unit_price"]) * quantity
        pay_amount = decimal(item["item_pay_amount"])
        stats = daily_orders[day]
        stats["gmv"] += gmv
        stats["pay_amount"] += pay_amount
        stats["orders"].add(order["order_id"])
        stats["buyers"].add(order["user_id"])
        if pay_amount > 0:
            stats["paid_orders"].add(order["order_id"])
        stats["item_count"] += quantity

        product = product_map[item["product_id"]]
        category_id = product["category_id"]
        category = category_stats.setdefault(category_id, {
            "category_id": category_id,
            "category_name": product["category_name"],
            "gmv": Decimal(0),
            "pay_amount": Decimal(0),
            "sale_quantity": 0,
        })
        category["gmv"] += gmv
        category["pay_amount"] += pay_amount
        category["sale_quantity"] += quantity

        product_stat = product_stats.setdefault(item["product_id"], {
            "product_id": item["product_id"],
            "product_name": product["product_name"],
            "category_name": product["category_name"],
            "sale_quantity": 0,
            "pay_amount": Decimal(0),
        })
        product_stat["sale_quantity"] += quantity
        product_stat["pay_amount"] += pay_amount

    refund_by_day: dict[str, Decimal] = defaultdict(Decimal)
    for refund in refunds:
        if refund["refund_status"] == "SUCCESS":
            refund_by_day[refund["dt"]] += decimal(refund["refund_amount"])

    daily = []
    for day in all_dates:
        stats = daily_orders[day]
        daily.append({
            "date": day,
            "gmv": float(stats["gmv"]),
            "pay_amount": float(stats["pay_amount"]),
            "refund_amount": float(refund_by_day[day]),
            "order_count": len(stats["orders"]),
            "paid_order_count": len(stats["paid_orders"]),
            "buyer_count": len(stats["buyers"]),
            "item_count": stats["item_count"],
        })

    total_gmv = sum((decimal(str(row["gmv"])) for row in daily), Decimal(0))
    total_pay = sum((decimal(str(row["pay_amount"])) for row in daily), Decimal(0))
    total_refund = sum((decimal(str(row["refund_amount"])) for row in daily), Decimal(0))
    total_orders = sum(row["order_count"] for row in daily)
    total_paid_orders = sum(row["paid_order_count"] for row in daily)
    total_buyers = len({row["user_id"] for row in valid_orders.values()})
    total_items = sum(row["item_count"] for row in daily)

    categories = sorted(category_stats.values(), key=lambda row: row["pay_amount"], reverse=True)
    category_total = sum((row["pay_amount"] for row in categories), Decimal(0))
    category_payload = [{
        "category_id": row["category_id"],
        "category_name": row["category_name"],
        "gmv": float(row["gmv"]),
        "pay_amount": float(row["pay_amount"]),
        "sale_quantity": row["sale_quantity"],
        "ratio": ratio(row["pay_amount"], category_total),
    } for row in categories]

    top_products = sorted(product_stats.values(), key=lambda row: row["pay_amount"], reverse=True)[:5]
    top_product_payload = [{
        "product_id": row["product_id"],
        "product_name": row["product_name"],
        "category_name": row["category_name"],
        "sale_quantity": row["sale_quantity"],
        "pay_amount": float(row["pay_amount"]),
    } for row in top_products]

    user_stats: dict[str, dict[str, Any]] = {}
    for order in valid_orders.values():
        user = user_stats.setdefault(order["user_id"], {
            "user_id": order["user_id"],
            "last_order_time": order["order_time"],
            "order_ids": set(),
            "pay_amount": Decimal(0),
        })
        user["last_order_time"] = max(user["last_order_time"], order["order_time"])
        user["order_ids"].add(order["order_id"])
        user["pay_amount"] += decimal(order["pay_amount"])

    user_payload = []
    for user in user_stats.values():
        last_date = date.fromisoformat(user["last_order_time"][:10])
        user_payload.append({
            "user_id": user["user_id"],
            "recency_days": (end_date - last_date).days,
            "frequency": len(user["order_ids"]),
            "monetary": float(user["pay_amount"]),
        })
    score_users(user_payload, "recency_days", higher_is_better=False)
    score_users(user_payload, "frequency", higher_is_better=True)
    score_users(user_payload, "monetary", higher_is_better=True)

    segment_counts = {segment: 0 for segment in SEGMENTS}
    for user in user_payload:
        r_score = user["recency_days_score"]
        f_score = user["frequency_score"]
        m_score = user["monetary_score"]
        if r_score >= 4 and f_score >= 4 and m_score >= 4:
            segment = "重要价值用户"
        elif r_score >= 4 and f_score <= 2:
            segment = "重要发展用户"
        elif r_score <= 2 and f_score >= 4:
            segment = "重要保持用户"
        elif r_score <= 2 and f_score <= 2:
            segment = "重要挽留用户"
        else:
            segment = "一般用户"
        segment_counts[segment] += 1

    event_counts = defaultdict(int)
    event_daily: dict[str, dict[str, int]] = {day: defaultdict(int) for day in all_dates}
    for event in events:
        event_counts[event["event_type"]] += 1
        event_daily[event["dt"]][event["event_type"]] += 1

    quality = validate_data(input_dir)
    manifest_path = input_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}

    return {
        "meta": {
            "title": "电商零售数仓演示",
            "date_range": [start_date.isoformat(), end_date.isoformat()],
            "seed": manifest.get("seed"),
            "row_counts": {
                "users": len(users),
                "products": len(products),
                "orders": len(orders),
                "order_items": len(items),
                "payments": len(payments),
                "refunds": len(refunds),
                "events": len(events),
            },
            "quality": {"status": quality["status"], "error_count": quality["error_count"]},
        },
        "kpis": {
            "gmv": float(total_gmv),
            "pay_amount": float(total_pay),
            "refund_amount": float(total_refund),
            "order_count": total_orders,
            "paid_order_count": total_paid_orders,
            "buyer_count": total_buyers,
            "item_count": total_items,
            "aov": ratio(total_pay, total_paid_orders),
            "refund_rate": ratio(total_refund, total_pay),
            "pay_conversion_rate": ratio(total_paid_orders, total_orders),
        },
        "daily": daily,
        "categories": category_payload,
        "top_products": top_product_payload,
        "user_segments": [{"segment": segment, "count": count, "ratio": ratio(count, len(user_payload))} for segment, count in segment_counts.items()],
        "events": {
            "summary": {event_type: event_counts[event_type] for event_type in ["view", "cart", "order", "pay"]},
            "daily": [{"date": day, **{event_type: event_daily[day][event_type] for event_type in ["view", "cart", "order", "pay"]}} for day in all_dates],
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", default="data/demo")
    parser.add_argument("--output", default="dashboard/data.json")
    args = parser.parse_args()

    payload = build_payload(Path(args.input_dir))
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "output": str(output_path),
        "quality": payload["meta"]["quality"],
        "orders": payload["kpis"]["order_count"],
        "events": payload["meta"]["row_counts"]["events"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
