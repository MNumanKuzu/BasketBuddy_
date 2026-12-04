# Mischa: Product search and browsing (User Stories 10, 11, 12)

from data import load_offers, DATA_FILE


# Story 10: Search for products
def search_products(offers):

    # Ask for a search term until it is not empty
    search_term = input("Enter a product name: ").strip()
    while search_term == "":
        print("Error: The search term cannot be empty.")
        search_term = input("Enter a product name: ").strip()

    search_term = search_term.lower()

    # Find the matching products (each product only once)
    found = []
    for offer in offers:
        if search_term in offer["name"].lower():
            if offer["product_id"] not in found:
                found.append(offer["product_id"])

    if len(found) == 0:
        print("No products found.")
        return

    # Show the results with a number
    print("Results:")
    number = 0
    for product_id in found:
        number = number + 1
        for offer in offers:
            if offer["product_id"] == product_id:
                print(number, "-", offer["name"], "-", offer["brand"])
                break

    # Let the user choose a product
    selected = ""
    while selected == "":
        choice = input("Choose a number (or 0 to go back): ").strip()
        if choice == "0":
            return
        number = 0
        for product_id in found:
            number = number + 1
            if str(number) == choice:
                selected = product_id
        if selected == "":
            print("Error: Invalid selection.")

    # Show all offers of the chosen product
    print("Offers:")
    for offer in offers:
        if offer["product_id"] == selected:
            print(offer["supermarket"], "-", offer["quantity"], offer["unit"], "-",
                  "CHF", f"{offer['price']:.2f}", "-", offer["date_checked"], "-",
                  offer["source_url"])


# Story 11: Browse products by category
def browse_categories(offers):

    # Collect each category only once
    categories = []
    for offer in offers:
        if offer["category"] not in categories:
            categories.append(offer["category"])

    if len(categories) == 0:
        print("There are no categories.")
        return

    running = True
    while running:
        print("Categories:")
        for category in categories:
            print("-", category)

        choice = input("Enter a category (or 0 to go back): ").strip().lower()

        # find the category no matter how the user wrote it ("Bread" -> "bread")
        for category in categories:
            if category.lower() == choice:
                choice = category

        if choice == "0":
            running = False
        elif choice in categories:
            print("Products in", choice + ":")
            shown = []
            for offer in offers:
                if offer["category"] == choice:
                    if offer["product_id"] not in shown:
                        shown.append(offer["product_id"])
                        print("-", offer["name"], "-", offer["brand"], "-",
                              offer["supermarket"], "-", "CHF", f"{offer['price']:.2f}")
            input("Press Enter to go back.")
        else:
            print("Error: Invalid category.")


# Story 12: Filter offers by supermarket
def filter_by_supermarket(offers):

    running = True
    while running:
        print("1 - Coop")
        print("2 - Migros")
        print("3 - Denner")
        print("0 - Back")
        choice = input("Choose a supermarket: ")

        market = ""
        if choice == "1":
            market = "Coop"
        elif choice == "2":
            market = "Migros"
        elif choice == "3":
            market = "Denner"
        elif choice == "0":
            running = False
        else:
            print("Error: Invalid selection.")

        if market != "":
            count = 0
            print("Offers from", market + ":")
            for offer in offers:
                if offer["supermarket"] == market:
                    print(offer["name"], "-", offer["quantity"], offer["unit"], "-",
                          "CHF", f"{offer['price']:.2f}", "-", offer["date_checked"])
                    count = count + 1
            if count == 0:
                print("No offers available for", market)


# Menu for Mischa's part
def browse_menu(offers):

    running = True
    while running:
        print("--- Search and Browse ---")
        print("1 - Search for products")
        print("2 - Browse by category")
        print("3 - Offers of a supermarket")
        print("0 - Back")
        choice = input("Choose an option: ")

        if choice == "1":
            search_products(offers)
        elif choice == "2":
            browse_categories(offers)
        elif choice == "3":
            filter_by_supermarket(offers)
        elif choice == "0":
            running = False
        else:
            print("Error: Invalid option.")


# Start this file alone for testing
if __name__ == "__main__":
    offers = load_offers(DATA_FILE)
    browse_menu(offers)
