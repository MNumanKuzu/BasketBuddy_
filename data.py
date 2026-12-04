# Kris does this file

import csv
from datetime import datetime, date


DATA_FILE = "offers.csv"

SUPERMARKETS = [
    "coop",
    "migros",
    "denner"
]

# the fields every offer must have (story 1)
FIELDS = [
    "name",
    "brand",
    "category",
    "supermarket",
    "price",
    "quantity",
    "unit",
    "source_url",
    "date_checked",
]

# the columns of the saved CSV file, in the order the team agreed on (same as offers.csv)
CSV_COLUMNS = [
    "product_id",
    "name",
    "brand",
    "category",
    "supermarket",
    "price",
    "quantity",
    "unit",
    "source_url",
    "date_checked",
    "promotion",
    "origin",
    "vegetarian",
    "lactose_free",
]


def is_not_empty(text):
    return text.strip() != ""


def is_valid_supermarket(text):
    for market in SUPERMARKETS:
        if text.strip().lower() == market:
            return True
    return False

def is_positive_number(text):
    try:
        text = float(text)
        if text <= 0:
            return False
        else:
            return True

    except ValueError:
        return False

# the user types DD-MM-YYYY, but offers.csv (from the scraper) uses YYYY-MM-DD, so both are accepted
def is_valid_date(text):
    for date_format in ("%d-%m-%Y", "%Y-%m-%d"):
        try:
            checked = datetime.strptime(text.strip(), date_format).date()
        except ValueError:
            continue
        return checked <= date.today()
    return False

def ask_until_valid(prompt, field_name, check_function):
    while True:
        answer = input(prompt)
        if check_function(answer):
            return answer.strip()
        print(f"Invalid {field_name}")


# for the optional columns: pressing Enter leaves the value empty
def ask_optional(prompt, field_name, check_function):
    while True:
        answer = input(prompt)
        if not is_not_empty(answer) or check_function(answer):
            return answer.strip()
        print(f"Invalid {field_name}")


def is_yes_no(text):
    return text.strip().lower() in ("yes", "no")


# Checks one offer (a dictionary). Returns a list of problems, empty if the offer is fine.
def validate_row(row):
    errors = []
    for field in FIELDS:
        value = row.get(field) or ""  # a missing column counts as empty instead of crashing
        if not is_not_empty(value):
            errors.append(f"missing {field}")
        elif field == "supermarket" and not is_valid_supermarket(value):
            errors.append("invalid supermarket")
        elif field in ("price", "quantity") and not is_positive_number(value):
            errors.append(f"invalid {field}")
        elif field == "date_checked" and not is_valid_date(value):
            errors.append("invalid date_checked")
    return errors


def load_offers(filename):
    offers = []  # empty list used to store and update
    try:
        with open(filename, encoding="utf-8") as file:
            # the encoding here is important because it will only use english letters
            reader = csv.DictReader(file)
            print(f"{filename} found")
            for line, row in enumerate(reader, start=2):  # line 1 is the header
                errors = validate_row(row)
                if errors:  # broken row: skip it and report the line
                    print(f"Line {line} skipped: {', '.join(errors)}")
                    continue
                row["price"] = float(row["price"])  # text -> number
                row["quantity"] = float(row["quantity"])
                row["supermarket"] = row["supermarket"].strip().capitalize()  # "coop" -> "Coop"
                offers.append(
                    row
                )  # add this row (one offer as a dictionary) to the list
    except FileNotFoundError:  # file missing: show a message instead of crashing
        print(f"{filename} not found")
    return offers


# Story 3: writes all offers to a CSV file, with a header row, so they are there next time.
def save_offers(offers, filename):
    try:
        # newline="" stops us from adding an empty line between the rows
        with open(filename, "w", encoding="utf-8", newline="") as file:
            # restval="": a column the offer doesn't have is written empty
            # extrasaction="ignore": a key that isn't a column is left out instead of crashing
            writer = csv.DictWriter(
                file, fieldnames=CSV_COLUMNS, restval="", extrasaction="ignore"
            )
            writer.writeheader()
            writer.writerows(offers)
        print(f"{len(offers)} offers saved to {filename}")
    except OSError:  # e.g. no permission or the folder doesn't exist
        print(f"Could not save to {filename}")


# Story 1: the user types in an offer. A wrong value is explained and asked again.
def add_offer(offers):
    offer = {}
    offer["name"] = ask_until_valid("Product name: ", "name", is_not_empty)
    offer["brand"] = ask_until_valid("Brand: ", "brand", is_not_empty)
    offer["category"] = ask_until_valid("Category: ", "category", is_not_empty)
    offer["supermarket"] = ask_until_valid(
        "Supermarket (Coop, Migros, Denner): ", "supermarket", is_valid_supermarket
    ).capitalize()  # "coop" -> "Coop"
    offer["price"] = float(ask_until_valid("Price in CHF: ", "price", is_positive_number))
    offer["quantity"] = float(
        ask_until_valid("Package quantity: ", "quantity", is_positive_number)
    )
    offer["unit"] = ask_until_valid("Unit (g, kg, ml, l, piece): ", "unit", is_not_empty)
    offer["source_url"] = ask_until_valid("Source URL: ", "source_url", is_not_empty)
    offer["date_checked"] = ask_until_valid(
        "Date checked (DD-MM-YYYY): ", "date_checked", is_valid_date
    )
    # optional fields, Enter to skip
    offer["promotion"] = ask_optional(
        "Promotion (optional): ", "promotion", is_not_empty
    )
    offer["origin"] = ask_optional("Origin (optional): ", "origin", is_not_empty)
    offer["vegetarian"] = ask_optional(
        "Vegetarian? yes/no (optional): ", "vegetarian", is_yes_no
    ).lower()
    offer["lactose_free"] = ask_optional(
        "Lactose free? yes/no (optional): ", "lactose_free", is_yes_no
    ).lower()
    offer["product_id"] = (
        f"{offer['brand']}|{offer['name']}".lower()
    )  # same style as offers.csv
    offers.append(offer)
    print("Offer added.")
    save_offers(offers, DATA_FILE)


# Story 1: the user imports offers from a CSV file of their choice.
def import_offers(offers):
    filename = input("CSV file to import: ").strip()
    new_offers = load_offers(filename)
    offers.extend(new_offers)
    print(f"{len(new_offers)} offers imported.")
    save_offers(offers, DATA_FILE)


if __name__ == "__main__":
    offers = load_offers(
        DATA_FILE
    )  # call the function and store the returned list of offers
    for offer in offers:
        print(offer["product_id"], end=" - ")
        print(offer["name"], end=" - ")
        print(offer["source_url"])


# bread, eggs, milk, pasta, flour, meat, water, fish, sauces, sweets.
