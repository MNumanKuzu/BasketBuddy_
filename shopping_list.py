import csv
from data import load_offers, DATA_FILE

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
    show_products(offers)

    product_id = input("\nEnter the product ID: ")

    selected_product = None

    for offer in offers:
        if offer["product_id"] == product_id:
            selected_product = offer
            break

    if selected_product is None:
        print("Product not found.")
        return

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

    for item in shopping_list:
        if item["product_id"] == product_id:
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

    for item in shopping_list:
        print(
            f'{item["name"]} - {item["quantity"]:g} {item["unit"]} '
            f'- {item["packages"]} package(s)'
        )


# Change the number of packages
def change_quantity(shopping_list):
    show_shopping_list(shopping_list)

    if len(shopping_list) == 0:
        return

    product_id = input("\nEnter the product ID to change: ")

    for item in shopping_list:
        if item["product_id"] == product_id:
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

    print("Product not found in shopping list.")


# Remove a product from the shopping list
def remove_product(shopping_list):
    show_shopping_list(shopping_list)

    if len(shopping_list) == 0:
        return

    product_id = input("\nEnter the product ID to remove: ")

    for item in shopping_list:
        if item["product_id"] == product_id:
            shopping_list.remove(item)
            print("Product removed.")
            return

    print("Product not found in shopping list.")


# Save the shopping list to a CSV file
def save_shopping_list(shopping_list):
    try:
        with open(SHOPPING_LIST_FILE, "w", newline="", encoding="utf-8") as file:
            fieldnames = ["product_id", "name", "quantity", "unit", "packages"]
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

            required_columns = ["product_id", "name", "quantity", "unit", "packages"]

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
                packages = int(row["packages"])

                if not product_id or not name or not unit:
                    raise ValueError("The file contains incomplete data.")

                if quantity <= 0 or packages <= 0:
                    raise ValueError("The file contains invalid quantities.")

                item = {
                    "product_id": product_id,
                    "name": name,
                    "quantity": quantity,
                    "unit": unit,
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
