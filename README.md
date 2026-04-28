# Zelda BOTW Recipe Planner

A Python command-line program for checking which *The Legend of Zelda: Breath of the Wild* recipes can be made from a CSV inventory.

The program reads:

- your current inventory
- the recipe template CSV
- the ingredient category map CSV

Then it can:

- look up recipes that use one inventory item
- analyze the whole inventory
- group makeable recipes by healing, weather resistance, useful effects, and cooking method
- optionally add or update inventory items if the inventory editor function is enabled in `main.py`

---

## Project status

This project is a learning project and a practical recipe helper.

It is designed to answer:

> “Based on the inventory I entered, which recipe templates can I make?”

It does **not** yet fully calculate the exact best ingredient combination or exact final cooked dish stats for every possible BOTW recipe outcome.

---

## Folder structure

Expected project layout:

```text
zelda-botw-recipe-planner/
├─ data/
│  ├─ inventory.csv
│  ├─ botw_ingredient_category_map.csv
│  └─ botw_recipe_templates.csv
├─ src/
│  └─ main.py
└─ README.md
```

The program expects the CSV files to be in the `data/` folder.

---

## Required files

### `data/inventory.csv`

This file contains your current inventory.

Expected columns:

```csv
ingredient_name,quantity
Apple,5
Spicy Pepper,13
Raw Prime Meat,9
Mighty Porgy,3
```

### `data/botw_ingredient_category_map.csv`

This file maps ingredients to recipe categories.

Example concept:

```csv
category_key,ingredient_name
any_fish,Mighty Porgy
any_fish,Armored Porgy
any_mushroom,Hylian Shroom
any_fruit,Apple
```

The actual CSV may contain more columns, but the program depends on at least:

- `category_key`
- `ingredient_name`

### `data/botw_recipe_templates.csv`

This file contains recipe templates.

Expected columns used by the program:

- `category`
- `recipe_name`
- `requirement_expression`
- `effect_or_bonus`
- `min_hearts_restored`
- `max_hearts_restored`

---

## Requirements

This project currently uses only Python standard library modules:

- `csv`
- `pathlib`

No third-party Python packages are required.

Tested conceptually with Python 3.13, but it should work on modern Python 3 versions.

---

## How to run

From the project root folder:

```powershell
python src/main.py
```

Example:

```powershell
cd C:\Users\YourName\Documents\GitHub\zelda-botw-recipe-planner
python src/main.py
```

---

## Menu options

When the program runs, it displays a command-line menu.

Depending on the version of `main.py`, the menu may include:

```text
1. Look up recipes using one inventory item
2. Analyze my whole inventory
3. Add or update an inventory item
4. Quit
```

### Option 1: Look up recipes using one inventory item

This asks for an item name, such as:

```text
Apple
Mighty Porgy
Spicy Pepper
Raw Prime Meat
```

It prints makeable recipes that use that item either:

- directly, such as `Apple + Goat Butter`
- indirectly through a category, such as `Any fruit`

Example:

```text
Apple
```

can match both:

```text
Apple Pie
```

and:

```text
Simmered Fruit
```

because Apple belongs to the `any_fruit` category.

### Option 2: Analyze the whole inventory

This reads the full inventory and prints grouped output.

Current output sections include:

- total number of makeable recipes
- summary by cooking method
- recipes with possible full recovery / hearty outcomes
- best numeric healing recipes
- weather resistance recipes
- other useful effects

The numeric healing section is intentionally capped to the top recipes so the output is easier to read.

### Option 3: Add or update an inventory item

If enabled, this asks for:

```text
Item name:
Quantity:
```

Then it updates `data/inventory.csv`.

If the item already exists, the quantity is updated.

If the item does not exist, it is added.

Important: adding a new item to `inventory.csv` only helps category recipes if that item is also present in `botw_ingredient_category_map.csv`.

For example:

- Adding `Goron Spice` works for exact requirements that say `Goron Spice`.
- Adding a new fish only counts as `Any fish` if the category map includes it under `any_fish`.

---

## What “possible range” means

Some recipes print heart values like:

```text
Hearts: 3 - Full Recovery +20 possible range
```

This means the recipe template can produce results somewhere in that range depending on the exact ingredients used.

It does **not** mean the program has calculated that your current specific ingredient combination will produce that exact result.

Example:

```text
Fish Skewer
Requirement: Any fish
Hearts: 2 - Full Recovery +20 possible range
```

This means some fish-skewer variants can produce full recovery, but only with the right ingredients. The current program matches recipe templates; it does not yet choose the exact optimal ingredient combination.

---

## Cooking method labels

The program derives a user-friendly cooking method from the recipe CSV `category` field.

Examples:

| Recipe CSV category | Displayed method |
|---|---|
| `Open-flame Food` | `Open flame / roast` |
| `Open-flame Protein` | `Open flame / roast` |
| `Frozen Protein` | `Freeze / ice source` |
| `Elixir` | `Cooking pot / elixir` |
| Other categories | `Cooking pot` |

The CSV does not need a separate `method` column. The method is inferred by Python.

---

## Current matching logic

The matcher currently handles simple recipe requirements such as:

```text
Any fish
Any mushroom
Any fruit
Any raw meat
Any fish + any mushroom
Any four different mushrooms
Specific item + specific item
```

It works by:

1. normalizing text to lowercase
2. converting recipe text like `Any fish` into category keys like `any_fish`
3. checking whether the inventory contains required exact items or at least one item from a required category

---

## Known limitations

### 1. This is a recipe-template matcher

The program identifies makeable recipe templates, not exact final BOTW cooking outcomes.

For example:

```text
Any fish + any mushroom
```

is treated as makeable if the inventory contains at least one fish and at least one mushroom.

The program does not yet choose the best exact fish and mushroom combination.

### 2. Exact heart values may not be calculated

Some heart outputs are template ranges.

Examples:

```text
1 - 28 possible range
Full Recovery +20 possible range
Unknown / not listed
```

These values come from the recipe template data and are displayed conservatively.

### 3. Some recipe expressions are not fully parsed yet

The matcher does not fully understand every possible Boolean expression.

For example, expressions like:

```text
Raw Gourmet Meat or Raw Whole Bird + Goron Spice
```

may require more advanced parsing to handle perfectly.

### 4. Category matching depends on the category map

If an ingredient is missing from `botw_ingredient_category_map.csv`, the program will not know that it belongs to a category.

Example:

```text
New Fish
```

will not count as `Any fish` unless it is added to the category map.

### 5. Inventory names are normalized internally

The program normalizes item names by:

- trimming spaces
- converting to lowercase
- collapsing repeated spaces

This makes matching more reliable, but it may affect how inventory items are saved if the inventory editor writes back to CSV.

---

## Development notes

Useful Git commands:

```powershell
git status
git add .
git commit -m "Describe your change"
git push
```

Run the program:

```powershell
python src/main.py
```

---

## Suggested future improvements

Potential next features:

1. Add a looped menu so the program keeps running until the user quits.
2. Export recipe results to a CSV file.
3. Improve parsing for `or` recipe expressions.
4. Calculate exact ingredient combinations instead of template-level matches.
5. Preserve display capitalization when editing inventory.
6. Add a delete-item option to the inventory editor.
7. Add tests for recipe matching functions.

---

## Disclaimer

This is an unofficial fan-made learning project. It is not affiliated with Nintendo.

Recipe data is template-based and may not perfectly represent every possible in-game cooking outcome.
