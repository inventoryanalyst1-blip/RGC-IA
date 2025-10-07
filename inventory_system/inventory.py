"""Inventory management core module.

Provides classes to track inventory items and persist them to a JSON file.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional


@dataclass
class Item:
    """Represents an inventory item.

    Attributes:
        sku: A unique identifier for the item.
        name: Human friendly name for the item.
        quantity: Number of items currently in stock.
        price: Unit price expressed as a floating point value.
    """

    sku: str
    name: str
    quantity: int
    price: float

    def to_dict(self) -> Dict[str, object]:
        """Convert the dataclass to a JSON serialisable dictionary."""
        return asdict(self)


class Inventory:
    """Collection of :class:`Item` instances with persistence support."""

    def __init__(self, storage_path: Path):
        self._storage_path = Path(storage_path)
        self._items: Dict[str, Item] = {}
        self._load()

    @property
    def storage_path(self) -> Path:
        """Return the path where inventory data is persisted."""
        return self._storage_path

    def _load(self) -> None:
        if not self._storage_path.exists():
            self._storage_path.parent.mkdir(parents=True, exist_ok=True)
            self._storage_path.write_text("{}", encoding="utf-8")
        raw = self._storage_path.read_text(encoding="utf-8").strip()
        if not raw:
            data: Dict[str, Dict[str, object]] = {}
        else:
            data = json.loads(raw)
        self._items = {
            sku: Item(
                sku=item_data["sku"],
                name=item_data["name"],
                quantity=int(item_data["quantity"]),
                price=float(item_data["price"]),
            )
            for sku, item_data in data.items()
        }

    def _save(self) -> None:
        serialised = {sku: item.to_dict() for sku, item in self._items.items()}
        self._storage_path.write_text(
            json.dumps(serialised, indent=2, sort_keys=True), encoding="utf-8"
        )

    def list_items(self) -> List[Item]:
        """Return all items sorted by SKU."""
        return [self._items[sku] for sku in sorted(self._items.keys())]

    def get_item(self, sku: str) -> Optional[Item]:
        """Return an item by SKU if present."""
        return self._items.get(sku)

    def add_item(self, item: Item, *, overwrite: bool = False) -> None:
        """Add a new item to the inventory.

        Args:
            item: The :class:`Item` to add.
            overwrite: When ``True`` replace existing items, otherwise a
                :class:`ValueError` is raised if the SKU already exists.
        """

        if item.quantity < 0:
            raise ValueError("Quantity must be non-negative")
        if item.price < 0:
            raise ValueError("Price must be non-negative")
        if not overwrite and item.sku in self._items:
            raise ValueError(f"Item with SKU {item.sku!r} already exists")
        self._items[item.sku] = item
        self._save()

    def update_quantity(self, sku: str, *, delta: int) -> Item:
        """Adjust the quantity of an item.

        Args:
            sku: The SKU of the item to adjust.
            delta: Quantity change to apply (positive or negative).

        Returns:
            The updated :class:`Item` instance.
        """

        if sku not in self._items:
            raise KeyError(f"Unknown SKU {sku!r}")
        new_quantity = self._items[sku].quantity + delta
        if new_quantity < 0:
            raise ValueError("Resulting quantity cannot be negative")
        self._items[sku].quantity = new_quantity
        self._save()
        return self._items[sku]

    def remove_item(self, sku: str) -> Item:
        """Remove an item completely from the inventory."""

        if sku not in self._items:
            raise KeyError(f"Unknown SKU {sku!r}")
        item = self._items.pop(sku)
        self._save()
        return item

    def total_value(self) -> float:
        """Calculate the total value of all inventory."""

        return sum(item.quantity * item.price for item in self._items.values())

    def import_items(self, items: Iterable[Item], *, overwrite: bool = False) -> None:
        """Import multiple items into the inventory.

        Args:
            items: Iterable of items to add.
            overwrite: Controls behaviour when duplicate SKUs are encountered.
        """

        for item in items:
            self.add_item(item, overwrite=overwrite)
