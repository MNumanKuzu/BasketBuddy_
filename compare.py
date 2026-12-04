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
