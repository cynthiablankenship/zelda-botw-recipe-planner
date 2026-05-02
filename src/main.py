import csv
from pathlib import Path

#Define variables for the inventory path, recipe rules, and recipe csv files
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

inventory_path = DATA_DIR / "inventory.csv"
recipe_rules_path = DATA_DIR / "botw_ingredient_category_map.csv"
recipes_path = DATA_DIR / "botw_recipe_templates.csv"

#Normalize text
def normalize_text(text):
    return " ".join(text.strip().lower().split())

#Dictionary translation from the recipe csv listings to the rules csv categories
requirement_to_category = {
    "any fish": "any_fish",
    "any mushroom": "any_mushroom",
    "any mushrooms": "any_mushroom",
    "any fruit": "any_fruit",
    "any fruits": "any_fruit",
    "any meat": "any_meat",
    "any raw meat": "any_meat",
    "any raw meats": "any_meat",
    "any vegetable": "any_vegetable",
    "any vegetables": "any_vegetable",
    "any herb": "any_herb",
    "any herbs": "any_herb",
}

# Define a function, create a dictionary for inventory items, then save these instructions for later
def load_inventory(inventory_path):
    inventory = {}

    with open(inventory_path, newline="", encoding="utf-8") as inventory_file:
        reader = csv.DictReader(inventory_file)

        for row in reader:
            item_name = normalize_text(row["ingredient_name"])
            quantity = int(row["quantity"])
            inventory[item_name] = quantity

    return inventory

# Define a function, create a dictionary for recipe rules, then save these instructions for later
def load_recipe_rules(recipe_rules_path):
    recipe_rules = {}

    with open(recipe_rules_path, newline="", encoding="utf-8") as recipe_rules_file:
        reader = csv.DictReader(recipe_rules_file)

        for row in reader:
            category_key = normalize_text(row["category_key"])
            ingredient_name = normalize_text(row["ingredient_name"])

            if category_key not in recipe_rules:
                recipe_rules[category_key] = []

            recipe_rules[category_key].append(ingredient_name)

    return recipe_rules

# Define a function, create a dictionary for recipes, then save these instructions for later
def load_recipes(recipes_path):
    recipes = {}

    with open(recipes_path, newline="", encoding="utf-8") as recipes_file:
        reader = csv.DictReader(recipes_file)

        for row in reader:
            recipe_name = row["recipe_name"]

            recipe = {
            "category": row["category"],
            "recipe_name": row["recipe_name"],
            "requirement_expression": row["requirement_expression"],
            "effect_or_bonus": row["effect_or_bonus"],
            "min_hearts_restored": row["min_hearts_restored"],
            "max_hearts_restored": row["max_hearts_restored"]
            }

            recipes[recipe_name] = recipe

    return recipes

#Helper to count different items in a category
def count_available_from_category(category_key, recipe_rules, inventory):
    count = 0

    for ingredient_name in recipe_rules[category_key]:
        if inventory.get(ingredient_name, 0) > 0:
            count += 1

    return count

# Define a function for items I have and compare them with recipe rules and recipes to return what I can make
def what_i_have(category_key, recipe_rules, inventory):
    possible_ingredients = recipe_rules[category_key]

    for ingredient_name in possible_ingredients:
        if inventory.get(ingredient_name, 0) > 0:
            return True

    return False

def can_make_simple_requirement(requirement_expression, recipe_rules, inventory):
    requirement_expression = normalize_text(requirement_expression)

    # Handle "Any four different mushrooms"
    if requirement_expression.startswith("any four different "):
        category_phrase = requirement_expression.replace("any four different ", "any ")

        if category_phrase in requirement_to_category:
            category_key = requirement_to_category[category_phrase]
            return count_available_from_category(category_key, recipe_rules, inventory) >= 4

        return False

    # Handle "Any fish + any mushroom"
    if " + " in requirement_expression:
        parts = requirement_expression.split(" + ")

        for part in parts:
            if not can_make_simple_requirement(part, recipe_rules, inventory):
                return False

        return True

    # Handle "Any fish", "Any mushroom", "Any raw meat", etc.
    if requirement_expression in requirement_to_category:
        category_key = requirement_to_category[requirement_expression]
        return what_i_have(category_key, recipe_rules, inventory)

    # Fallback: exact item name
    return inventory.get(requirement_expression, 0) > 0

#How to cook the recipe
def get_cooking_method(recipe_info):
    category = normalize_text(recipe_info["category"])

    if category == "open-flame food":
        return "Open flame / roast"
    
    if category == "open-flame protein":
        return "Open flame / roast"
    
    if category == "frozen protein":
        return "Freeze / ice source"
    
    if category == "elixir":
        return "Cooking pot / elixir"
    
    return "Cooking pot"

def format_hearts(recipe_info):
    min_hearts = recipe_info["min_hearts_restored"].strip()
    max_hearts = recipe_info["max_hearts_restored"].strip()

    missing_values = {"", "-", "n/a", "N/A"}

    min_missing = min_hearts in missing_values
    max_missing = max_hearts in missing_values

    if min_missing and max_missing:
        return "Unknown / not listed"

    if min_missing:
        return max_hearts

    if max_missing:
        return min_hearts

    if min_hearts == max_hearts:
        return min_hearts

    return f"{min_hearts} - {max_hearts}"

#Match recipes sorted from max hearts to min hearts restored
def get_heart_sort_value(recipe_info):
    min_hearts = recipe_info["min_hearts_restored"].strip()
    max_hearts = recipe_info["max_hearts_restored"].strip()

    combined = normalize_text(f"{min_hearts} {max_hearts}")

    # Put full recovery recipes at the top.
    if "full recovery" in combined:
        return 10000

    # Prefer max hearts if it is a number.
    try:
        return float(max_hearts)
    except ValueError:
        pass

    # Fall back to min hearts if it is a number.
    try:
        return float(min_hearts)
    except ValueError:
        pass

    # Unknown / blank / N/A values sort last.
    return -1

#Separate full recovery reccipes from numeric healing recipes
def is_full_recovery_recipe(recipe_info):
    min_hearts = recipe_info["min_hearts_restored"].strip()
    max_hearts = recipe_info["max_hearts_restored"].strip()

    combined = normalize_text(f"{min_hearts} {max_hearts}")

    return "full recovery" in combined

#Match recipes to their effects
def get_effect_group(recipe_info):
    effect = normalize_text(recipe_info["effect_or_bonus"])

    if "cold resistance" in effect:
        return "Cold Resistance"

    if "heat resistance" in effect:
        return "Heat Resistance"

    if "electric" in effect or "shock" in effect:
        return "Electricity Resistance"

    if "attack" in effect or "attack up" in effect:
        return "Attack Up"

    if "defense" in effect or "defense up" in effect:
        return "Defense Up"

    if "stamina" in effect:
        return "Stamina"

    if "stealth" in effect:
        return "Stealth"

    if "speed" in effect:
        return "Speed"

    if "extra hearts" in effect or "full recovery" in effect:
        return "Healing / Extra Hearts"

    if "depends" in effect:
        return "Depends on Ingredients"

    if "no default bonus" in effect or "no cooked buff" in effect:
        return "No Bonus"

    return "Other"

#Format recipes
def print_recipe(recipe_name, recipe_info):
    effect = recipe_info["effect_or_bonus"]
    hearts = format_hearts(recipe_info)
    hearts_text = normalize_text(hearts)
    effect_text = normalize_text(effect)

    if "depends" in effect_text or "full recovery" in hearts_text:
        hearts = f"{hearts} possible range"

    print(f"- {recipe_name}")
    print(f"  Method: {get_cooking_method(recipe_info)}")
    print(f"  Requirement: {recipe_info['requirement_expression']}")
    print(f"  Effect: {effect}")
    print(f"  Hearts: {hearts}")


#Check a certain item
def recipe_uses_inventory_item(recipe_info, item_name, recipe_rules):
    requirement = normalize_text(recipe_info["requirement_expression"])
    item_name = normalize_text(item_name)

    # Direct exact-item match.
    # Example: "Apple + Goat Butter" contains "apple"
    if item_name in requirement:
        return True

    # Category match.
    # Example: user searches "Mighty Porgy"
    # Recipe says "Any fish"
    for requirement_text, category_key in requirement_to_category.items():
        if requirement_text in requirement:
            possible_ingredients = recipe_rules.get(category_key, [])

            if item_name in possible_ingredients:
                return True

    return False

#Group recipes
def print_grouped_recipe_output(makeable_recipes):
    print(f"\nTotal recipes you can make: {len(makeable_recipes)}")

    method_counts = {}

    for recipe_name, recipe_info in makeable_recipes:
        cooking_method = get_cooking_method(recipe_info)

        if cooking_method not in method_counts:
            method_counts[cooking_method] = 0

        method_counts[cooking_method] += 1

    print("\nSummary by cooking method:")
    for cooking_method, count in method_counts.items():
        print(f"- {cooking_method}: {count}")

    print("\n=== Recipes With Possible Full Recovery / Hearty Outcomes ===")

    full_recovery_recipes = []

    for recipe_name, recipe_info in makeable_recipes:
        if is_full_recovery_recipe(recipe_info):
            full_recovery_recipes.append((recipe_name, recipe_info))

    if not full_recovery_recipes:
        print("- None")
    else:
        for recipe_name, recipe_info in full_recovery_recipes:
            print_recipe(recipe_name, recipe_info)

    print("\n=== Best Numeric Healing Recipes ===")

    numeric_healing_recipes = []

    for recipe_name, recipe_info in makeable_recipes:
        if not is_full_recovery_recipe(recipe_info):
            numeric_healing_recipes.append((recipe_name, recipe_info))

    numeric_healing_recipes = sorted(
        numeric_healing_recipes,
        key=lambda recipe_pair: get_heart_sort_value(recipe_pair[1]),
        reverse=True
    )

    for recipe_name, recipe_info in numeric_healing_recipes[:15]:
        print_recipe(recipe_name, recipe_info)

    print("\n=== Weather Resistance Recipes ===")

    weather_order = [
        "Cold Resistance",
        "Heat Resistance",
        "Electricity Resistance",
    ]

    for weather_type in weather_order:
        matching_recipes = []

        for recipe_name, recipe_info in makeable_recipes:
            if get_effect_group(recipe_info) == weather_type:
                matching_recipes.append((recipe_name, recipe_info))

        matching_recipes = sorted(
            matching_recipes,
            key=lambda recipe_pair: get_heart_sort_value(recipe_pair[1]),
            reverse=True
        )

        if matching_recipes:
            print(f"\n{weather_type}:")
            for recipe_name, recipe_info in matching_recipes:
                print_recipe(recipe_name, recipe_info)

    print("\n=== Other Useful Effects ===")

    useful_effect_order = [
        "Attack Up",
        "Defense Up",
        "Stamina",
        "Stealth",
        "Speed",
        "Healing / Extra Hearts",
    ]

    for effect_group in useful_effect_order:
        matching_recipes = []

        for recipe_name, recipe_info in makeable_recipes:
            if get_effect_group(recipe_info) == effect_group:
                matching_recipes.append((recipe_name, recipe_info))

        matching_recipes = sorted(
            matching_recipes,
            key=lambda recipe_pair: get_heart_sort_value(recipe_pair[1]),
            reverse=True
        )

        if matching_recipes:
            print(f"\n{effect_group}:")
            for recipe_name, recipe_info in matching_recipes:
                print_recipe(recipe_name, recipe_info)

#Writes my inventory disctionary back to inventory.csv
def save_inventory(inventory_path, inventory):
    with open(inventory_path, "w", newline="", encoding="utf-8") as inventory_file:
        fieldnames = ["ingredient_name", "quantity"]
        writer = csv.DictWriter(inventory_file, fieldnames=fieldnames)

        writer.writeheader()

        for item_name, quantity in sorted(inventory.items()):
            writer.writerow({
                "ingredient_name": item_name,
                "quantity": quantity,
            })

#Update inventory
def add_or_update_inventory_item(inventory_path, inventory):
    item_name = input("Enter item name: ").strip()

    if not item_name:
        print("Item name cannot be blank.")
        return

    normalized_item_name = normalize_text(item_name)

    quantity_text = input("Enter quantity: ").strip()

    try:
        quantity = int(quantity_text)
    except ValueError:
        print("Quantity must be a whole number.")
        return

    if quantity < 0:
        print("Quantity cannot be negative.")
        return

    inventory[normalized_item_name] = quantity
    save_inventory(inventory_path, inventory)

    print(f"Saved {item_name} with quantity {quantity}.")

def update_inventory_until_done(inventory_path, inventory):
    while True:
        add_or_update_inventory_item(inventory_path, inventory)

        keep_going = input("\nUpdate another inventory item? (y/n): ").strip().lower()

        if keep_going != "y":
            print("Finished updating inventory.")
            break

# Run the recipe planner. For option 2, print the top 15 numeric healing recipes, plus all matching weather/useful-effect recipes
def main():
    inventory = load_inventory(inventory_path)
    recipe_rules = load_recipe_rules(recipe_rules_path)
    recipes = load_recipes(recipes_path)

    makeable_recipes = []

    for recipe_name, recipe_info in recipes.items():
        requirement = recipe_info["requirement_expression"]

        if can_make_simple_requirement(requirement, recipe_rules, inventory):
            makeable_recipes.append((recipe_name, recipe_info))

    print("\nBOTW Recipe Planner")
    print("===================")
    print("1. Look up recipes using one inventory item")
    print("2. Analyze my whole inventory")
    print("3. Add or update an inventory item")
    print("4. Quit")
    
    choice = input("\nChoose 1, 2, 3, or 4: ").strip()

    if choice == "1":
        item_name = input("Enter an inventory item name: ").strip()
        normalized_item_name = normalize_text(item_name)

        if normalized_item_name not in inventory:
            print(f"\nYou do not have '{item_name}' in your inventory.")
            return

        matching_recipes = []

        for recipe_name, recipe_info in makeable_recipes:
            if recipe_uses_inventory_item(recipe_info, normalized_item_name, recipe_rules):
                matching_recipes.append((recipe_name, recipe_info))

        print(f"\nRecipes you can make using {item_name}: {len(matching_recipes)}")

        if not matching_recipes:
            print("- None")
        else:
            matching_recipes = sorted(
                matching_recipes,
                key=lambda recipe_pair: get_heart_sort_value(recipe_pair[1]),
                reverse=True
            )

            for recipe_name, recipe_info in matching_recipes:
                print_recipe(recipe_name, recipe_info)

    elif choice == "2":
        print_grouped_recipe_output(makeable_recipes)

    elif choice == "3":
        update_inventory_until_done(inventory_path, inventory)

    elif choice == "4":
        print("Goodbye.")

    else:
        print("\nInvalid choice. Please run the program again and choose 1, 2, 3, or 4.")

if __name__ == "__main__":
    main()