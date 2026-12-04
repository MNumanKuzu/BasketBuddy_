from data import load_offers, DATA_FILE
from shopping_list import load_shopping_list
from shopping import check_cart


# Compare product names, ignoring upper/lower case and extra spaces
def same_name(name1, name2):
    return name1.strip().lower() == name2.strip().lower()


# Find the offer the user originally added to the shopping list
def find_offer(offers, product_id):
    for offer in offers:
        if offer["product_id"] == product_id:
            return offer
    return None


# Calculate the shopping-list total for each supermarket
def compare_totals(shopping_list, offers):
    supermarkets = ["Coop", "Migros", "Denner"]

    totals = {}
    missing = {}

    for market in supermarkets:
        total = 0
        missing_products = []

        # Check every product in the shopping list
        for item in shopping_list:
            product_found = False
            original = find_offer(offers, item["product_id"])

            # Find the same product in this supermarket
            for offer in offers:
                if offer["supermarket"] != market:
                    continue

                # In its own supermarket, use exactly the product the user picked
                if original is not None and original["supermarket"] == market:
                    is_match = offer["product_id"] == original["product_id"]

                # In other supermarkets: same name, brand and package size
                # (e.g. Vittel 1 l, not Vittel 500 ml or Evian 1 l)
                else:
                    is_match = (
                        same_name(offer["name"], item["name"])
                        and offer["quantity"] == item["quantity"]
                        and offer["unit"].lower() == item["unit"].lower()
                    )
                    if original is not None:
                        is_match = is_match and same_name(offer["brand"], original["brand"])

                if is_match:

                    # Add the cost of all requested packages
                    total += offer["price"] * item["packages"]
                    product_found = True
                    break

            if not product_found:
                missing_products.append(item["name"])

        totals[market] = total
        missing[market] = missing_products

    return totals, missing


# Display the comparison
def show_comparison(totals, missing):
    print("\n--- Shopping List Comparison ---")

    for market in totals:
        if len(missing[market]) > 0:
            print(f"\n{market}: CHF {totals[market]:.2f} (INCOMPLETE)")
            print("Missing products:")

            for product in missing[market]:
                print(f"- {product}")
        else:
            print(f"\n{market}: CHF {totals[market]:.2f}")

    # Only supermarkets with all requested products can be compared
    cheapest_market = None
    cheapest_total = None

    for market in totals:
        if len(missing[market]) == 0:
            if cheapest_total is None or totals[market] < cheapest_total:
                cheapest_total = totals[market]
                cheapest_market = market

    if cheapest_market is not None:
        print(
            f"\nCheapest supermarket: {cheapest_market} "
            f"(CHF {cheapest_total:.2f})"
        )
    else:
        print("\nNo supermarket has all requested products available.")


if __name__ == "__main__":
    offers = load_offers(DATA_FILE)

    # Load the shopping list saved in story 7
    shopping_list = load_shopping_list()

    if shopping_list is not None and len(shopping_list) > 0:
        totals, missing = compare_totals(shopping_list, offers)
        show_comparison(totals, missing)

        # Story 9: check the same totals against a budget
        check_cart(totals, missing)
    elif shopping_list is not None:
        print("Your shopping list is empty.")
