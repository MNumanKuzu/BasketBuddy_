import math
from data import load_offers, DATA_FILE
from shopping_list import load_shopping_list
from shopping import check_cart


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

            # Find the matching offer for this supermarket
            for offer in offers:
                if (offer["product_id"] == item["product_id"]
                        and offer["supermarket"] == market):

                    # Compare package units before calculating the required packages
                    if offer["unit"].lower() != item["unit"].lower():
                        continue

                    # Calculate how much of the product the user requested
                    requested_quantity = item["quantity"] * item["packages"]

                    # Calculate how many supermarket packages are needed
                    packages_needed = math.ceil(
                        requested_quantity / offer["quantity"]
                    )

                    # Add the cost of all required packages
                    total += offer["price"] * packages_needed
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
