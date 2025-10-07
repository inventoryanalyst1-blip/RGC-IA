"""Command line interface for the inventory system."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

from inventory_system import Inventory, Item


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Simple inventory manager")
    parser.add_argument(
        "--storage",
        type=Path,
        default=Path("data/inventory.json"),
        help="Path to the JSON file used for storage (default: data/inventory.json)",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List all inventory items")

    add_parser = subparsers.add_parser("add", help="Add a new item")
    add_parser.add_argument("sku", help="Unique SKU identifier")
    add_parser.add_argument("name", help="Display name of the item")
    add_parser.add_argument("quantity", type=int, help="Initial stock quantity")
    add_parser.add_argument("price", type=float, help="Unit price")
    add_parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace the item if the SKU already exists",
    )

    remove_parser = subparsers.add_parser("remove", help="Remove an item by SKU")
    remove_parser.add_argument("sku")

    update_parser = subparsers.add_parser("update", help="Adjust an item's quantity")
    update_parser.add_argument("sku")
    update_parser.add_argument("delta", type=int, help="Quantity change (positive or negative)")

    subparsers.add_parser("value", help="Calculate the total value of the inventory")

    return parser


def format_items(items: Iterable[Item]) -> str:
    """Format a collection of items as a table string."""

    header = f"{'SKU':<15} {'Name':<20} {'Qty':>5} {'Price':>10} {'Value':>12}"
    lines = [header, "-" * len(header)]
    for item in items:
        value = item.quantity * item.price
        lines.append(
            f"{item.sku:<15} {item.name:<20} {item.quantity:>5} {item.price:>10.2f} {value:>12.2f}"
        )
    if len(lines) == 2:
        lines.append("(empty)")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    inventory = Inventory(args.storage)

    if args.command == "list":
        print(format_items(inventory.list_items()))
        return 0

    if args.command == "add":
        item = Item(args.sku, args.name, args.quantity, args.price)
        inventory.add_item(item, overwrite=args.overwrite)
        print(f"Added {args.sku} ({args.name})")
        return 0

    if args.command == "remove":
        inventory.remove_item(args.sku)
        print(f"Removed {args.sku}")
        return 0

    if args.command == "update":
        item = inventory.update_quantity(args.sku, delta=args.delta)
        print(f"{item.sku} quantity is now {item.quantity}")
        return 0

    if args.command == "value":
        print(f"Total inventory value: {inventory.total_value():.2f}")
        return 0

    parser.error(f"Unknown command {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
