from data import load_offers, DATA_FILE
from shopping_list import load_shopping_list
from shopping import check_cart


# Find the offer the user originally added to the shopping list
# (same product, supermarket and package size, because one product_id
# can be sold in several supermarkets and sizes)
def find_offer(offers, item):
    for offer in offers:
        if (offer["product_id"] == item["product_id"]
                and offer["supermarket"] == item["supermarket"]
                and offer["quantity"] == item["quantity"]):
            return offer
    return None


# Check whether an offer is similar to the chosen product:
# same category and same package size (e.g. any 500 ml ketchup, not a 220 ml one)
def is_similar(offer, original):
    return (
        offer["category"] == original["category"]
        and offer["quantity"] == original["quantity"]
        and offer["unit"].lower() == original["unit"].lower()
    )


# Calculate the shopping-list total for each supermarket
def compare_totals(shopping_list, offers):
    supermarkets = ["Coop", "Migros", "Denner"]

    totals = {}
    missing = {}
    chosen = {}

    for market in supermarkets:
        total = 0
        missing_products = []
        chosen_products = []

        # Check every product in the shopping list
        for item in shopping_list:
            original = find_offer(offers, item)
            best_offer = None

            if original is not None:
                # In its own supermarket, use exactly the product the user picked
                if original["supermarket"] == market:
                    best_offer = original

                # In other supermarkets, use the cheapest similar product
                else:
                    for offer in offers:
                        if offer["supermarket"] == market and is_similar(offer, original):
                            if best_offer is None or offer["price"] < best_offer["price"]:
                                best_offer = offer

            if best_offer is None:
                missing_products.append(item["name"])
            else:
                # Add the cost of all requested packages
                total += best_offer["price"] * item["packages"]
                chosen_products.append((best_offer, item["packages"]))

        totals[market] = total
        missing[market] = missing_products
        chosen[market] = chosen_products

    return totals, missing, chosen


# Display the comparison
def show_comparison(totals, missing, chosen):
    print("\n--- Shopping List Comparison ---")

    for market in totals:
        if len(missing[market]) > 0:
            print(f"\n{market}: CHF {totals[market]:.2f} (INCOMPLETE)")
        else:
            print(f"\n{market}: CHF {totals[market]:.2f}")

        # Show which product was used in this supermarket
        for offer, packages in chosen[market]:
            print(
                f'  {packages} x {offer["name"]} ({offer["brand"]}, '
                f'{offer["quantity"]:g} {offer["unit"]}) - CHF {offer["price"]:.2f}'
            )

        if len(missing[market]) > 0:
            print("Missing products:")

            for product in missing[market]:
                print(f"- {product}")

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
        totals, missing, chosen = compare_totals(shopping_list, offers)
        show_comparison(totals, missing, chosen)

        # Story 9: check the same totals against a budget
        check_cart(totals, missing)
    elif shopping_list is not None:
        print("Your shopping list is empty.")
