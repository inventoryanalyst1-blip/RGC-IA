# RGC-IA

RGC - Inventory Analyst

## Overview

This repository contains a small, file-backed inventory system written in Python. It
includes a reusable library and a simple command line interface for managing items
along with automated tests.

## Requirements

- Python 3.10+
- [pipx](https://pypa.github.io/pipx/) or `pip` for installing dependencies (only
  required for running tests)

## Installation

Create and activate a virtual environment (optional but recommended) and install the
required testing dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

For a quick start, the CLI only depends on the Python standard library so it can be
run without installing additional packages.

## Usage

The CLI script `inventory_cli.py` provides commands for listing, adding, removing,
updating, and valuing inventory items. Inventory data is saved to
`data/inventory.json` by default.

### List items

```bash
python inventory_cli.py list
```

### Add an item

```bash
python inventory_cli.py add SKU001 "Widget" 10 2.50
```

### Update quantity

```bash
python inventory_cli.py update SKU001 5
```

### Remove an item

```bash
python inventory_cli.py remove SKU001
```

### Total value

```bash
python inventory_cli.py value
```

Use `--storage` to point to a custom JSON file:

```bash
python inventory_cli.py --storage /tmp/my_inventory.json list
```

## Development

Install development dependencies using the `requirements-dev.txt` file, then run the
test suite with `pytest`:

```bash
pip install -r requirements-dev.txt
pytest
```
