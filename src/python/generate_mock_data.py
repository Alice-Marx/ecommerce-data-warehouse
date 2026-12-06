#!/usr/bin/env python3
"""Generate deterministic e-commerce mock data for the data warehouse project."""

from __future__ import annotations

import argparse
import csv
import json
import random
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable


CITIES = [
    ("上海", "上海"), ("北京", "北京"), ("深圳", "广东"), ("杭州", "浙江"),
    ("成都", "四川"), ("南京", "江苏"), ("武汉", "湖北"), ("广州", "广东"),
    ("苏州", "江苏"), ("西安", "陕西"), ("长沙", "湖南"), ("重庆", "重庆"),
]
CATEGORIES = [
    ("C001", "手机数码", "B001", "星河科技"),
    ("C002", "家用电器", "B002", "沐白电器"),
    ("C003", "服饰鞋包", "B003", "轻野生活"),
    ("C004", "食品饮料", "B004", "山谷农场"),
    ("C005", "家居日用", "B005", "木棉家居"),
]
CHANNELS = ["APP", "MINI_APP", "WEB", "OFFLINE"]
EVENT_TYPES = ["view", "cart", "order", "pay"]
REFUND_FIELDS = [
    "refund_id", "order_item_id", "order_id", "user_id", "refund_amount",
    "refund_time", "refund_status", "dt",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="data/mock")
    parser.add_argument("--start-date", default="2026-01-01")
    parser.add_argument("--days", type=int, default=31)
    parser.add_argument("--users", type=int, default=200)
    parser.add_argument("--products", type=int, default=100)
    parser.add_argument("--orders", type=int, default=2000)
    parser.add_argument("--events", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def write_csv(path: Path, fieldnames: list[str], rows: Iterable[dict[str, Any]]) -> int:
    count = 0
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
            count += 1
    return count


def money(cents: int) -> str:
    return f"{cents / 100:.2f}"


def random_datetime(rng: random.Random, day: date) -> datetime:
    return datetime.combine(day, time()) + timedelta(seconds=rng.randint(0, 86399))


def generate_users(rng: random.Random, count: int, days: list[date]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    states: dict[str, dict[str, Any]] = {}
    snapshots: list[dict[str, Any]] = []
    for index in range(1, count + 1):
        city, province = rng.choice(CITIES)
        states[f"U{index:05d}"] = {
            "user_id": f"U{index:05d}",
            "user_name": f"user_{index:05d}",
            "gender": rng.choice(["M", "F", "UNKNOWN"]),
            "birth_date": date(rng.randint(1980, 2008), rng.randint(1, 12), rng.randint(1, 28)).isoformat(),
            "province": province,
            "city": city,
            "member_level": rng.choice(["BRONZE", "SILVER", "GOLD", "PLATINUM"]),
            "register_channel": rng.choice(CHANNELS),
            "register_time": random_datetime(rng, days[0] - timedelta(days=rng.randint(30, 900))).strftime("%Y-%m-%d %H:%M:%S"),
        }

    for snapshot_date in days:
        for user_id, state in states.items():
            if rng.random() < 0.012:
                state["city"], state["province"] = rng.choice(CITIES)
            if rng.random() < 0.018:
                levels = ["BRONZE", "SILVER", "GOLD", "PLATINUM"]
                current = levels.index(state["member_level"])
                state["member_level"] = levels[min(len(levels) - 1, max(0, current + rng.choice([-1, 1])))]
            snapshots.append({"snapshot_date": snapshot_date.isoformat(), **state})
    return list(states.values()), snapshots


def generate_products(rng: random.Random, count: int, days: list[date]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    states: dict[str, dict[str, Any]] = {}
    snapshots: list[dict[str, Any]] = []
    for index in range(1, count + 1):
        category_id, category_name, brand_id, brand_name = rng.choice(CATEGORIES)
        price_cents = rng.randint(1990, 99900)
        states[f"P{index:05d}"] = {
            "product_id": f"P{index:05d}",
            "product_name": f"{category_name}_商品_{index:04d}",
            "category_id": category_id,
            "category_name": category_name,
            "brand_id": brand_id,
            "brand_name": brand_name,
            "price": money(price_cents),
            "cost": money(int(price_cents * rng.uniform(0.45, 0.8))),
        }

    for snapshot_date in days:
        for product_id, state in states.items():
            if rng.random() < 0.025:
                current = int(round(float(state["price"]) * 100))
                state["price"] = money(max(1990, int(current * rng.uniform(0.9, 1.12))))
            snapshots.append({"snapshot_date": snapshot_date.isoformat(), **state})
    return list(states.values()), snapshots


def generate_transactions(
    rng: random.Random,
    users: list[dict[str, Any]],
    products: list[dict[str, Any]],
    days: list[date],
    order_count: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    orders: list[dict[str, Any]] = []
    items: list[dict[str, Any]] = []
    payments: list[dict[str, Any]] = []
    refunds: list[dict[str, Any]] = []
    user_map = {user["user_id"]: user for user in users}
    period_end = datetime.combine(days[-1], time(23, 59, 59))

    for index in range(1, order_count + 1):
        order_id = f"O{index:08d}"
        order_time = random_datetime(rng, rng.choice(days))
        user_id = rng.choice(users)["user_id"]
        selected_products = rng.sample(products, rng.randint(1, min(3, len(products))))
        status = rng.choices(
            ["COMPLETED", "SHIPPED", "PAID", "CANCELLED", "CREATED"],
            weights=[62, 12, 12, 9, 5],
        )[0]
        total_cents = 0
        discount_cents = 0
        pay_cents = 0
        order_items: list[dict[str, Any]] = []

        for item_index, product in enumerate(selected_products, start=1):
            quantity = rng.randint(1, 3)
            unit_price_cents = int(round(float(product["price"]) * 100))
            gross_cents = unit_price_cents * quantity
            item_discount_cents = int(gross_cents * rng.uniform(0, 0.18))
            item_pay_cents = gross_cents - item_discount_cents
            total_cents += gross_cents
            discount_cents += item_discount_cents
            pay_cents += item_pay_cents
            order_items.append({
                "order_item_id": f"{order_id}-{item_index:02d}",
                "order_id": order_id,
                "user_id": user_id,
                "product_id": product["product_id"],
                "quantity": quantity,
                "unit_price": money(unit_price_cents),
                "discount_amount": money(item_discount_cents),
                "item_pay_amount": money(item_pay_cents),
                "created_at": order_time.strftime("%Y-%m-%d %H:%M:%S"),
                "dt": order_time.date().isoformat(),
            })

        is_paid = status in {"COMPLETED", "SHIPPED", "PAID"}
        pay_time = min(order_time + timedelta(minutes=rng.randint(1, 90)), period_end) if is_paid else None
        order_pay_cents = pay_cents if is_paid else 0
        user = user_map[user_id]
        orders.append({
            "order_id": order_id,
            "user_id": user_id,
            "order_status": status,
            "order_channel": rng.choice(CHANNELS),
            "order_time": order_time.strftime("%Y-%m-%d %H:%M:%S"),
            "pay_time": pay_time.strftime("%Y-%m-%d %H:%M:%S") if pay_time else "",
            "total_amount": money(total_cents),
            "discount_amount": money(discount_cents),
            "pay_amount": money(order_pay_cents),
            "province": user["province"],
            "city": user["city"],
            "dt": order_time.date().isoformat(),
        })
        items.extend(order_items)

        if is_paid:
            payments.append({
                "payment_id": f"PAY{index:08d}",
                "order_id": order_id,
                "user_id": user_id,
                "pay_amount": money(order_pay_cents),
                "pay_time": pay_time.strftime("%Y-%m-%d %H:%M:%S"),
                "pay_channel": rng.choice(["ALIPAY", "WECHAT", "CARD", "BALANCE"]),
                "pay_status": "SUCCESS",
                "dt": pay_time.date().isoformat(),
            })

        if status == "COMPLETED" and pay_time is not None:
            for item in order_items:
                if rng.random() < 0.08:
                    refundable_cents = int(round(float(item["item_pay_amount"]) * 100))
                    refund_cents = rng.randint(1, refundable_cents)
                    refund_time = min(pay_time + timedelta(days=rng.randint(1, 20)), period_end)
                    refunds.append({
                        "refund_id": f"R{len(refunds) + 1:08d}",
                        "order_item_id": item["order_item_id"],
                        "order_id": order_id,
                        "user_id": user_id,
                        "refund_amount": money(refund_cents),
                        "refund_time": refund_time.strftime("%Y-%m-%d %H:%M:%S"),
                        "refund_status": "SUCCESS",
                        "dt": refund_time.date().isoformat(),
                    })
    return orders, items, payments, refunds


def generate_events(
    rng: random.Random,
    users: list[dict[str, Any]],
    products: list[dict[str, Any]],
    days: list[date],
    event_count: int,
) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    start = datetime.combine(days[0], time())
    end = datetime.combine(days[-1] + timedelta(days=1), time())
    span_seconds = int((end - start).total_seconds())
    for index in range(1, event_count + 1):
        event_time = start + timedelta(seconds=rng.randint(0, span_seconds - 1))
        user = rng.choice(users)
        product = rng.choice(products)
        event_type = rng.choices(EVENT_TYPES, weights=[58, 22, 12, 8])[0]
        amount = product["price"] if event_type == "pay" else "0.00"
        events.append({
            "event_id": f"E{index:010d}",
            "event_time": event_time.strftime("%Y-%m-%d %H:%M:%S"),
            "user_id": user["user_id"],
            "product_id": product["product_id"],
            "event_type": event_type,
            "amount": amount,
            "session_id": f"S{user['user_id']}-{event_time.date().isoformat()}",
            "dt": event_time.date().isoformat(),
        })
    return events


def write_events_jsonl(path: Path, events: Iterable[dict[str, Any]]) -> int:
    count = 0
    with path.open("w", encoding="utf-8") as handle:
        for event in events:
            payload = {
                "eventId": event["event_id"],
                "eventTime": int(datetime.strptime(event["event_time"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).timestamp() * 1000),
                "userId": event["user_id"],
                "productId": event["product_id"],
                "eventType": event["event_type"],
                "amount": float(event["amount"]),
                "sessionId": event["session_id"],
            }
            handle.write(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n")
            count += 1
    return count


def main() -> None:
    args = parse_args()
    if min(args.days, args.users, args.products, args.orders, args.events) <= 0:
        raise SystemExit("days/users/products/orders/events must be positive")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    start_date = date.fromisoformat(args.start_date)
    days = [start_date + timedelta(days=offset) for offset in range(args.days)]
    rng = random.Random(args.seed)

    users, user_snapshots = generate_users(rng, args.users, days)
    products, product_snapshots = generate_products(rng, args.products, days)
    orders, order_items, payments, refunds = generate_transactions(
        rng, users, products, days, args.orders
    )
    events = generate_events(rng, users, products, days, args.events)

    counts = {
        "users.csv": write_csv(output_dir / "users.csv", list(users[0]), users),
        "user_snapshots.csv": write_csv(output_dir / "user_snapshots.csv", list(user_snapshots[0]), user_snapshots),
        "products.csv": write_csv(output_dir / "products.csv", list(products[0]), products),
        "product_snapshots.csv": write_csv(output_dir / "product_snapshots.csv", list(product_snapshots[0]), product_snapshots),
        "orders.csv": write_csv(output_dir / "orders.csv", list(orders[0]), orders),
        "order_items.csv": write_csv(output_dir / "order_items.csv", list(order_items[0]), order_items),
        "payments.csv": write_csv(output_dir / "payments.csv", list(payments[0]), payments),
        "refunds.csv": write_csv(output_dir / "refunds.csv", REFUND_FIELDS, refunds),
        "behavior_events.csv": write_csv(output_dir / "behavior_events.csv", list(events[0]), events),
        "behavior_events.jsonl": write_events_jsonl(output_dir / "behavior_events.jsonl", events),
    }

    manifest = {
        "seed": args.seed,
        "start_date": args.start_date,
        "end_date": days[-1].isoformat(),
        "days": args.days,
        "counts": counts,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
