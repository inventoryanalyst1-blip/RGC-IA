from pathlib import Path

import pytest

from inventory_system import Inventory, Item


def test_add_and_list_items(tmp_path: Path) -> None:
    inventory = Inventory(tmp_path / "inventory.json")

    inventory.add_item(Item("SKU001", "Widget", 5, 2.5))
    inventory.add_item(Item("SKU002", "Gadget", 2, 10.0))

    items = inventory.list_items()
    assert [item.sku for item in items] == ["SKU001", "SKU002"]
    assert items[0].name == "Widget"
    assert items[1].price == 10.0


def test_update_quantity(tmp_path: Path) -> None:
    inventory = Inventory(tmp_path / "inventory.json")
    inventory.add_item(Item("SKU001", "Widget", 5, 2.5))

    updated = inventory.update_quantity("SKU001", delta=3)
    assert updated.quantity == 8

    updated = inventory.update_quantity("SKU001", delta=-5)
    assert updated.quantity == 3

    with pytest.raises(ValueError):
        inventory.update_quantity("SKU001", delta=-10)


def test_remove_item(tmp_path: Path) -> None:
    inventory = Inventory(tmp_path / "inventory.json")
    inventory.add_item(Item("SKU001", "Widget", 5, 2.5))

    removed = inventory.remove_item("SKU001")
    assert removed.sku == "SKU001"
    assert inventory.list_items() == []

    with pytest.raises(KeyError):
        inventory.remove_item("SKU001")


def test_total_value(tmp_path: Path) -> None:
    inventory = Inventory(tmp_path / "inventory.json")
    inventory.add_item(Item("SKU001", "Widget", 5, 2.5))
    inventory.add_item(Item("SKU002", "Gadget", 2, 10.0))

    assert inventory.total_value() == pytest.approx(5 * 2.5 + 2 * 10.0)


def test_add_duplicate(tmp_path: Path) -> None:
    inventory = Inventory(tmp_path / "inventory.json")
    inventory.add_item(Item("SKU001", "Widget", 5, 2.5))

    with pytest.raises(ValueError):
        inventory.add_item(Item("SKU001", "Widget", 5, 2.5))

    inventory.add_item(Item("SKU001", "Widget", 7, 3.0), overwrite=True)
    assert inventory.get_item("SKU001").quantity == 7
