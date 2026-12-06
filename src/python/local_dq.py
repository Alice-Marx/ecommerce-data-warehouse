#!/usr/bin/env python3
"""Local data-quality checks for generated e-commerce mock data."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any


REQUIRED_FILES = [
    "users.csv",
    "products.csv",
    "orders.csv",
    "order_items.csv",
    "payments.csv",
    "refunds.csv",
    "behavior_events.csv",
]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def as_decimal(value: str) -> Decimal:
    try:
        return Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"invalid decimal value: {value!r}") from exc


def unique_check(rows: list[dict[str, str]], key: str) -> list[str]:
    seen: set[str] = set()
    duplicates: list[str] = []
    for row in rows:
        value = row.get(key, "")
        if not value:
            continue
        if value in seen:
            duplicates.append(value)
        seen.add(value)
    return duplicates


def validate_data(data_dir: Path) -> dict[str, Any]:
    errors: list[dict[str, Any]] = []
    files = {name: read_csv(data_dir / name) for name in REQUIRED_FILES if (data_dir / name).exists()}
    missing = [name for name in REQUIRED_FILES if name not in files]
    for name in missing:
        errors.append({"rule": "required_file", "file": name, "message": "file is missing"})
    if missing:
        return {"status": "FAIL", "error_count": len(errors), "errors": errors, "row_counts": {name: len(rows) for name, rows in files.items()}}

    users = files["users.csv"]
    products = files["products.csv"]
    orders = files["orders.csv"]
    items = files["order_items.csv"]
    payments = files["payments.csv"]
    refunds = files["refunds.csv"]
    events = files["behavior_events.csv"]

    for filename, rows, key in [
        ("users.csv", users, "user_id"),
        ("products.csv", products, "product_id"),
        ("orders.csv", orders, "order_id"),
        ("order_items.csv", items, "order_item_id"),
        ("payments.csv", payments, "payment_id"),
        ("refunds.csv", refunds, "refund_id"),
        ("behavior_events.csv", events, "event_id"),
    ]:
        duplicates = unique_check(rows, key)
        if duplicates:
            errors.append({"rule": "unique_key", "file": filename, "key": key, "count": len(duplicates), "samples": duplicates[:5]})

    user_ids = {row["user_id"] for row in users}
    product_ids = {row["product_id"] for row in products}
    order_map = {row["order_id"]: row for row in orders}
    item_map = {row["order_item_id"]: row for row in items}

    def add_reference_errors(filename: str, rows: list[dict[str, str]], column: str, valid_ids: set[str]) -> None:
        invalid = [row[column] for row in rows if row.get(column) not in valid_ids]
        if invalid:
            errors.append({"rule": "referential_integrity", "file": filename, "column": column, "count": len(invalid), "samples": invalid[:5]})

    add_reference_errors("orders.csv", orders, "user_id", user_ids)
    add_reference_errors("order_items.csv", items, "user_id", user_ids)
    add_reference_errors("order_items.csv", items, "product_id", product_ids)
    add_reference_errors("order_items.csv", items, "order_id", set(order_map))
    add_reference_errors("payments.csv", payments, "order_id", set(order_map))
    add_reference_errors("refunds.csv", refunds, "order_item_id", set(item_map))
    add_reference_errors("behavior_events.csv", events, "user_id", user_ids)
    add_reference_errors("behavior_events.csv", events, "product_id", product_ids)

    item_pay_by_order: dict[str, Decimal] = defaultdict(Decimal)
    for row in items:
        if row.get("quantity") and int(row["quantity"]) <= 0:
            errors.append({"rule": "positive_quantity", "file": "order_items.csv", "key": row["order_item_id"]})
        item_pay_by_order[row["order_id"]] += as_decimal(row["item_pay_amount"])

    paid_statuses = {"COMPLETED", "SHIPPED", "PAID"}
    for order in orders:
        if order["order_status"] in paid_statuses:
            expected = as_decimal(order["pay_amount"])
            actual = item_pay_by_order[order["order_id"]]
            if expected != actual:
                errors.append({"rule": "order_amount_reconciliation", "file": "orders.csv", "key": order["order_id"], "expected": str(expected), "actual": str(actual)})
            if as_decimal(order["total_amount"]) != as_decimal(order["discount_amount"]) + expected:
                errors.append({"rule": "order_total_reconciliation", "file": "orders.csv", "key": order["order_id"]})

    payment_by_order = {row["order_id"]: row for row in payments if row["pay_status"] == "SUCCESS"}
    for order_id, payment in payment_by_order.items():
        order = order_map.get(order_id)
        if order and as_decimal(payment["pay_amount"]) != as_decimal(order["pay_amount"]):
            errors.append({"rule": "payment_amount_reconciliation", "file": "payments.csv", "key": payment["payment_id"]})

    refund_by_item: dict[str, Decimal] = defaultdict(Decimal)
    for refund in refunds:
        refund_by_item[refund["order_item_id"]] += as_decimal(refund["refund_amount"])
    for item_id, refund_amount in refund_by_item.items():
        item = item_map.get(item_id)
        if item and refund_amount > as_decimal(item["item_pay_amount"]):
            errors.append({"rule": "refund_amount_limit", "file": "refunds.csv", "key": item_id, "refund": str(refund_amount), "item_pay": item["item_pay_amount"]})

    valid_event_types = {"view", "cart", "order", "pay"}
    invalid_events = [row["event_id"] for row in events if row["event_type"] not in valid_event_types]
    if invalid_events:
        errors.append({"rule": "event_type_domain", "file": "behavior_events.csv", "count": len(invalid_events), "samples": invalid_events[:5]})

    return {
        "status": "PASS" if not errors else "FAIL",
        "error_count": len(errors),
        "errors": errors,
        "row_counts": {name: len(rows) for name, rows in files.items()},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default="data/mock")
    parser.add_argument("--output", default="outputs/data_quality_report.json")
    parser.add_argument("--fail-on-error", action="store_true")
    args = parser.parse_args()

    report = validate_data(Path(args.data_dir))
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.fail_on_error and report["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
