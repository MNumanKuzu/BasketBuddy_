# Can: Price comparisons and savings (User Stories 4, 5, 6)

from data import load_offers, DATA_FILE


SUPERMARKET_NAMES = ["Coop", "Migros", "Denner"]

# Each unit is converted to a base unit before the price per unit
# is calculated (story 5): grams -> kilograms, millilitres -> litres.
UNIT_CONVERSION = {
    "g": ("kg", 0.001),
    "kg": ("kg", 1),
    "ml": ("l", 0.001),
    "l": ("l", 1),
    "piece": ("piece", 1),
}


# Section 1: Helper functions used by all three user stories

# Shows an amount in CHF with exactly two decimal places
def format_chf(amount):
    return f"CHF {amount:.2f}"


# Shows the package quantity of an offer, e.g. "500 g"
def format_quantity(offer):
    return f"{offer['quantity']:g} {offer['unit']}"


# Returns the package quantity of an offer as (number, unit)
def get_package_quantity(offer):
    return (offer["quantity"], offer["unit"].strip().lower())


# Used to sort offers by package price
def get_price(offer):
    return offer["price"]


# Asks until the user enters a whole number from 1 to maximum
def ask_number(prompt, maximum):
    while True:
        answer = input(prompt).strip()
        if answer.isdigit() and 1 <= int(answer) <= maximum:
            return int(answer)
        print(f"Error: Please enter a number from 1 to {maximum}.")


# Shows each product once and lets the user choose one.
# Returns the product_id, or None if there are no products.
def choose_product(offers):
    product_ids = []
    for offer in offers:
        if offer["product_id"] not in product_ids:
            product_ids.append(offer["product_id"])

    if len(product_ids) == 0:
        print("There are no products in the dataset.")
        return None

    print("\nProducts:")
    number = 0
    for product_id in product_ids:
        number = number + 1
        for offer in offers:
            if offer["product_id"] == product_id:
                print(f"{number} - {offer['name']} - {offer['brand']}")
                break

    choice = ask_number("Choose a product: ", len(product_ids))
    return product_ids[choice - 1]


# Shows the package quantities of a product and lets the user choose one.
# Returns the package quantity as (number, unit).
def choose_quantity(offers, product_id):
    quantities = []
    for offer in offers:
        if offer["product_id"] == product_id:
            quantity = get_package_quantity(offer)
            if quantity not in quantities:
                quantities.append(quantity)

    # Only one package quantity: no need to ask
    if len(quantities) == 1:
        print(f"Package quantity: {quantities[0][0]:g} {quantities[0][1]}")
        return quantities[0]

    print("\nPackage quantities:")
    number = 0
    for quantity in quantities:
        number = number + 1
        print(f"{number} - {quantity[0]:g} {quantity[1]}")

    choice = ask_number("Choose a package quantity: ", len(quantities))
    return quantities[choice - 1]


# Lets the user choose one of the three supermarkets
def choose_supermarket():
    print("\nSupermarkets:")
    number = 0
    for market in SUPERMARKET_NAMES:
        number = number + 1
        print(f"{number} - {market}")

    choice = ask_number("Choose a reference supermarket: ",
                        len(SUPERMARKET_NAMES))
    return SUPERMARKET_NAMES[choice - 1]


# Returns all offers of a product with the given package quantity
def find_offers(offers, product_id, quantity):
    matching = []
    for offer in offers:
        if (offer["product_id"] == product_id
                and get_package_quantity(offer) == quantity):
            matching.append(offer)
    return matching


# Counts how many different supermarkets appear in a list of offers
def count_supermarkets(offer_list):
    markets = []
    for offer in offer_list:
        if offer["supermarket"] not in markets:
            markets.append(offer["supermarket"])
    return len(markets)



# Section 2 - Story 4: Compare package prices
def compare_package_prices(offers):
    product_id = choose_product(offers)
    if product_id is None:
        return

    quantity = choose_quantity(offers, product_id)
    matching = find_offers(offers, product_id, quantity)

    # A comparison needs offers from at least two supermarkets
    if count_supermarkets(matching) < 2:
        print("Only one supermarket has an offer for this product and "
              "package quantity. No comparison is possible.")
        return

    # Sort from cheapest to most expensive
    matching.sort(key=get_price)
    lowest_price = round(matching[0]["price"], 2)

    print(f"\n{'Supermarket':<12}{'Quantity':<10}{'Price':<12}Date checked")
    for offer in matching:
        line = (f"{offer['supermarket']:<12}"
                f"{format_quantity(offer):<10}"
                f"{format_chf(offer['price']):<12}"
                f"{offer['date_checked']}")
        # Highlight every offer that has the lowest price
        if round(offer["price"], 2) == lowest_price:
            line = line + "  <-- cheapest"
        print(line)



# Section 3 - Story 5: Compare prices per unit

# Returns the price per kilogram, litre or piece of an offer
def get_unit_price(offer):
    unit = offer["unit"].strip().lower()
    factor = UNIT_CONVERSION[unit][1]
    return offer["price"] / (offer["quantity"] * factor)


def compare_unit_prices(offers):
    product_id = choose_product(offers)
    if product_id is None:
        return

    # Only offers of the same (equivalent) product are compared
    matching = []
    base_units = []
    for offer in offers:
        if offer["product_id"] != product_id:
            continue
        unit = offer["unit"].strip().lower()
        if unit not in UNIT_CONVERSION:
            print(f"Offer from {offer['supermarket']} skipped: "
                  f"unknown unit '{offer['unit']}'.")
            continue
        matching.append(offer)
        if UNIT_CONVERSION[unit][0] not in base_units:
            base_units.append(UNIT_CONVERSION[unit][0])

    if len(matching) < 2:
        print("There is only one offer for this product. "
              "No comparison is possible.")
        return

    # Weight, volume and pieces cannot be compared with each other
    if len(base_units) > 1:
        print("These offers use incompatible units "
              f"({', '.join(base_units)}). A price per kilogram, "
              "litre or piece cannot be compared across these units.")
        return

    base_unit = base_units[0]

    # Sort by price per unit, from cheapest to most expensive
    matching.sort(key=get_unit_price)
    lowest_unit_price = round(get_unit_price(matching[0]), 2)

    print(f"\n{'Supermarket':<12}{'Quantity':<10}{'Price':<12}"
          f"Price per {base_unit}")
    for offer in matching:
        unit_price = get_unit_price(offer)
        line = (f"{offer['supermarket']:<12}"
                f"{format_quantity(offer):<10}"
                f"{format_chf(offer['price']):<12}"
                f"{format_chf(unit_price)} / {base_unit}")
        # Highlight every offer that has the lowest price per unit
        if round(unit_price, 2) == lowest_unit_price:
            line = line + "  <-- cheapest per unit"
        print(line)



# Section 4 - Story 6: Calculate potential savings
def calculate_savings(offers):
    product_id = choose_product(offers)
    if product_id is None:
        return

    quantity = choose_quantity(offers, product_id)
    reference_market = choose_supermarket()
    matching = find_offers(offers, product_id, quantity)

    # Split the offers into the reference supermarket and the others
    reference_offers = []
    other_offers = []
    for offer in matching:
        if offer["supermarket"] == reference_market:
            reference_offers.append(offer)
        else:
            other_offers.append(offer)

    if len(reference_offers) == 0:
        print(f"{reference_market} has no offer for this product and "
              "package quantity. Savings cannot be calculated.")
        return

    if len(other_offers) == 0:
        print("No other supermarket has an offer for this product and "
              "package quantity. No comparison is possible.")
        return

    # Cheapest price at the reference supermarket and at the others
    reference_offers.sort(key=get_price)
    other_offers.sort(key=get_price)
    reference_price = reference_offers[0]["price"]
    cheapest_offer = other_offers[0]

    print(f"\n{reference_market}: {format_chf(reference_price)}")
    print(f"Cheapest other offer: {cheapest_offer['supermarket']} "
          f"{format_chf(cheapest_offer['price'])}")

    if round(cheapest_offer["price"], 2) >= round(reference_price, 2):
        print(f"{reference_market} already has the cheapest price. "
              "No savings are possible.")
        return

    savings = reference_price - cheapest_offer["price"]
    percentage = savings / reference_price * 100
    print(f"You could save {format_chf(savings)} ({percentage:.1f} %) "
          f"by buying at {cheapest_offer['supermarket']}.")



# Section 5: Menu for Can's part
def compare_menu(offers):
    running = True
    while running:
        print("\n--- Compare Prices and Savings ---")
        print("1 - Compare package prices")
        print("2 - Compare prices per unit")
        print("3 - Calculate potential savings")
        print("0 - Back")
        choice = input("Choose an option: ")

        if choice == "1":
            compare_package_prices(offers)
        elif choice == "2":
            compare_unit_prices(offers)
        elif choice == "3":
            calculate_savings(offers)
        elif choice == "0":
            running = False
        else:
            print("Error: Invalid option.")


# Start this file alone for testing
if __name__ == "__main__":
    offers = load_offers(DATA_FILE)
    compare_menu(offers)
