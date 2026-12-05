import csv
from data import load_offers, DATA_FILE
from compare import get_price, ask_number

SHOPPING_LIST_FILE = "shopping_list.csv"


# Show all available products
def show_products(offers):
    shown_products = []

    print("\nAvailable products:")

    for offer in offers:
        product_id = offer["product_id"]

        # Only show each product once
        if product_id not in shown_products:
            shown_products.append(product_id)
            print(f'{product_id} - {offer["name"]} ({offer["quantity"]:g} {offer["unit"]})')


# Add a product to the shopping list
def add_product(shopping_list, offers):
    # Step 1: search, e.g. "ketchup" finds every ketchup in all supermarkets
    search = input("\nSearch for a product (e.g. ketchup): ").strip().lower()

    products = []

    for offer in offers:
        if (search in offer["category"].lower()
                or search in offer["name"].lower()
                or search in offer["brand"].lower()):
            products.append(offer)

    if search == "" or len(products) == 0:
        print("No products found.")
        return

    # Step 2: show the results cheapest first, numbered 1 to x
    products.sort(key=get_price)

    print(f"\nResults for '{search}' (cheapest first):")
    for number, offer in enumerate(products, start=1):
        print(
            f'{number} - {offer["name"]} ({offer["brand"]}, '
            f'{offer["quantity"]:g} {offer["unit"]}) - CHF {offer["price"]:.2f} '
            f'at {offer["supermarket"]}'
        )

    selected_product = products[ask_number("\nChoose a product: ", len(products)) - 1]
    product_id = selected_product["product_id"]

    # Check that the number of packages is a positive whole number
    while True:
        try:
            packages = int(input("Enter number of packages: "))

            if packages > 0:
                break

            print("Please enter a number higher than zero.")

        except ValueError:
            print("Please enter a whole number.")

    # Check whether the product is already in the list
    product_found = False

    # (same product, supermarket and package size, because one product_id
    # can be sold in several supermarkets and sizes)
    for item in shopping_list:
        if (item["product_id"] == product_id
                and item["supermarket"] == selected_product["supermarket"]
                and item["quantity"] == selected_product["quantity"]):
            item["packages"] += packages
            product_found = True
            break

    # Add a new entry if the product is not already in the list
    if not product_found:
        item = {
            "product_id": selected_product["product_id"],
            "name": selected_product["name"],
            "quantity": selected_product["quantity"],
            "unit": selected_product["unit"],
            "price": selected_product["price"],
            "supermarket": selected_product["supermarket"],
            "packages": packages
        }

        shopping_list.append(item)

    print("Product added to shopping list.")


# Display all products in the shopping list
def show_shopping_list(shopping_list):
    if len(shopping_list) == 0:
        print("\nYour shopping list is empty.")
        return

    print("\nYour shopping list:")

    total = 0

    for number, item in enumerate(shopping_list, start=1):
        item_total = item["price"] * item["packages"]
        total += item_total

        print(
            f'{number} - {item["name"]} - {item["quantity"]:g} {item["unit"]} '
            f'- {item["packages"]} x CHF {item["price"]:.2f} = CHF {item_total:.2f} '
            f'({item["supermarket"]})'
        )

    print(f"\nTotal: CHF {total:.2f}")


# Change the number of packages
def change_quantity(shopping_list):
    show_shopping_list(shopping_list)

    if len(shopping_list) == 0:
        return

    item = shopping_list[ask_number("\nChoose the product to change: ", len(shopping_list)) - 1]

    while True:
        try:
            packages = int(input("Enter the new number of packages: "))

            if packages > 0:
                item["packages"] = packages
                print("Quantity updated.")
                return

            print("Please enter a number higher than zero.")

        except ValueError:
            print("Please enter a whole number.")


# Remove a product from the shopping list
def remove_product(shopping_list):
    show_shopping_list(shopping_list)

    if len(shopping_list) == 0:
        return

    item = shopping_list[ask_number("\nChoose the product to remove: ", len(shopping_list)) - 1]
    shopping_list.remove(item)
    print("Product removed.")


# Save the shopping list to a CSV file
def save_shopping_list(shopping_list):
    try:
        with open(SHOPPING_LIST_FILE, "w", newline="", encoding="utf-8") as file:
            fieldnames = ["product_id", "name", "quantity", "unit", "price", "supermarket", "packages"]
            writer = csv.DictWriter(file, fieldnames=fieldnames)

            writer.writeheader()
            writer.writerows(shopping_list)

        print("Shopping list saved.")

    except OSError:
        print("The shopping list could not be saved.")


# Load a shopping list from a CSV file
def load_shopping_list():
    shopping_list = []

    try:
        with open(SHOPPING_LIST_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            required_columns = ["product_id", "name", "quantity", "unit", "price", "supermarket", "packages"]

            if reader.fieldnames is None:
                raise ValueError("The file is empty.")

            for column in required_columns:
                if column not in reader.fieldnames:
                    raise ValueError("The file has an invalid format.")

            for row in reader:
                product_id = row["product_id"]
                name = row["name"]
                quantity = float(row["quantity"])
                unit = row["unit"]
                price = float(row["price"])
                supermarket = row["supermarket"]
                packages = int(row["packages"])

                if not product_id or not name or not unit or not supermarket:
                    raise ValueError("The file contains incomplete data.")

                if quantity <= 0 or price < 0 or packages <= 0:
                    raise ValueError("The file contains invalid quantities.")

                item = {
                    "product_id": product_id,
                    "name": name,
                    "quantity": quantity,
                    "unit": unit,
                    "price": price,
                    "supermarket": supermarket,
                    "packages": packages
                }

                shopping_list.append(item)

        print("Shopping list loaded.")
        return shopping_list

    except FileNotFoundError:
        print("Shopping-list file does not exist.")
    except (ValueError, KeyError, csv.Error):
        print("The shopping-list file contains invalid data.")
    except OSError:
        print("The shopping list could not be loaded.")

    return None


# Main menu
if __name__ == "__main__":
    offers = load_offers(DATA_FILE)
    shopping_list = []

    if len(offers) == 0:
        print("No offers are available.")
    else:
        running = True

        while running:
            print("\n--- Shopping List ---")
            print("1. Show available products")
            print("2. Add product")
            print("3. Show shopping list")
            print("4. Change quantity")
            print("5. Remove product")
            print("6. Save shopping list")
            print("7. Load shopping list")
            print("8. Exit")

            choice = input("Choose an option: ")

            if choice == "1":
                show_products(offers)
            elif choice == "2":
                add_product(shopping_list, offers)
            elif choice == "3":
                show_shopping_list(shopping_list)
            elif choice == "4":
                change_quantity(shopping_list)
            elif choice == "5":
                remove_product(shopping_list)
            elif choice == "6":
                save_shopping_list(shopping_list)
            elif choice == "7":
                loaded_list = load_shopping_list()

                # Replace the current list only if loading worked
                if loaded_list is not None:
                    shopping_list = loaded_list
            elif choice == "8":
                running = False
                print("Goodbye!")
            else:
                print("Invalid option. Please try again.")
