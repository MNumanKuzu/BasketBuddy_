# Kris does this file

import csv
from datetime import datetime, date


DATA_FILE = "offers.csv"

SUPERMARKETS = [
    "coop",
    "migros",
    "denner"
]


def load_offers(filename):
    offers = []  # empty list used to store and update
    try:
        with open(filename, encoding="utf-8") as file:
            # the encoding here is important because it will only use english letters
            reader = csv.DictReader(file)
            print(f"{filename} found")
            for line, row in enumerate(reader, start=2):  # line 1 is the header
                try:
                    row["price"] = float(
                        row["price"]
                    )  # im only converting the price to float value instea od text here
                    row["quantity"] = float(row["quantity"])
                except ValueError:  # empty or broken number: skip the row, report the line
                    print(f"Line {line} skipped: invalid price or quantity")
                    continue
                offers.append(
                    row
                )  # add this row (one offer as a dictionary) to the list
    except FileNotFoundError:  # file missing: show a message instead of crashing
        print(f"{filename} not found")
    return offers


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

def is_valid_date(text):
    try:
        text= datetime.strptime(text.strip(), "%Y-%m-%d").date()
        if text > date.today():
            return False
        else:
            return True
    except ValueError:
        return False

def ask_until_valid(prompt, field_name, check_function):
    while True:
        answer = input(prompt)
        if check_function(answer):
            return answer
        print(f"Invalid {field_name}")
    


if __name__ == "__main__":
    offers = load_offers(
        DATA_FILE
    )  # call the function and store the returned list of offers
    for offer in offers:
        print(offer["product_id"], end=" - ")
        print(offer["name"], end=" - ")
        print(offer["source_url"])


# bread, eggs, milk, pasta, flour, meat, water, fish, sauces, sweets.
