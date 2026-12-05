# Kris does this file (stories 1, 2 and 3)

import csv
from datetime import datetime, date

DATA_FILE = "offers.csv"
SUPERMARKETS = ["coop", "migros", "denner"]
# the fields every offer must have
FIELDS = ["name", "brand", "category", "supermarket", "price", "quantity", "unit",
          "source_url", "date_checked"]
# the columns of the saved CSV file, in the order the team agreed on (same as offers.csv)
CSV_COLUMNS = ["product_id"] + FIELDS + ["promotion", "origin", "vegetarian", "lactose_free"]
# every unit spelling we accept -> the fixed unit (cl is changed to ml in clean_offer)
UNITS = {"g": "g", "gr": "g", "gram": "g", "grams": "g", "kg": "kg", "kilo": "kg",
         "ml": "ml", "cl": "cl", "l": "l", "liter": "l", "litre": "l",
         "piece": "piece", "pieces": "piece", "pc": "piece", "pcs": "piece", "stk": "piece"}
# the app always uses DD-MM-YYYY; the scraper writes YYYY-MM-DD, which is only accepted in files
DATE_FORMAT = "%d-%m-%Y"
FILE_DATE_FORMATS = [DATE_FORMAT, "%Y-%m-%d"]


# ---------- checkers: each one answers True or False ----------

def is_not_empty(text):
    return text.strip() != ""

def is_valid_supermarket(text):
    return text.strip().lower() in SUPERMARKETS

def is_positive_number(text):
    try:
        return 0 < float(text) < float("inf")
    except ValueError:
        return False

# Turns a date text into a date, or None if it is not one of the formats or in the future
def parse_date(text, formats):
    for date_format in formats:
        try:
            checked = datetime.strptime(text.strip(), date_format).date()
        except ValueError:
            continue
        return checked if checked <= date.today() else None
    return None

# what the user types must be DD-MM-YYYY
def is_valid_date(text):
    return parse_date(text, [DATE_FORMAT]) is not None

# a CSV file may also use the scraper's YYYY-MM-DD
def is_valid_file_date(text):
    return parse_date(text, FILE_DATE_FORMATS) is not None

def is_valid_unit(text):
    return text.strip().lower() in UNITS

def is_yes_or_no(text):
    return text.strip().lower() in ("y", "n")

def is_yes_no(text):
    return text.strip().lower() in ("yes", "no")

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


# ---------- story 2: standardising ----------

# "  Crunchy   CREAM " -> "crunchy cream"
def normalize_text(text):
    return " ".join(text.split()).lower()

# Puts an offer into the standard form. Used for CSV rows and for typed-in offers.
def clean_offer(offer):
    for key in FIELDS:
        offer[key] = " ".join(str(offer[key]).split())  # remove extra spaces
    offer["supermarket"] = offer["supermarket"].capitalize()  # "coop" -> "Coop"
    offer["price"] = float(offer["price"])
    offer["quantity"] = float(offer["quantity"])
    offer["unit"] = UNITS[offer["unit"].lower()]
    if offer["unit"] == "cl":  # 1 cl = 10 ml
        offer["quantity"], offer["unit"] = offer["quantity"] * 10, "ml"
    # every date is stored as DD-MM-YYYY, also the ones from the scraper
    offer["date_checked"] = parse_date(offer["date_checked"], FILE_DATE_FORMATS).strftime(DATE_FORMAT)
    # Same brand and name -> same id at every supermarket, like "ovomaltine|crunchy cream".
    # An id that is already in this style is kept (it can come from a confirmed match).
    old_id = offer.get("product_id") or ""
    if "|" in old_id:
        offer["product_id"] = normalize_text(old_id)
    else:
        offer["product_id"] = f"{normalize_text(offer['brand'])}|{normalize_text(offer['name'])}"
    return offer


# Checks one offer. Returns a list of problems, empty if the offer is fine.
def validate_row(row):
    checks = {"supermarket": is_valid_supermarket, "price": is_positive_number,
              "quantity": is_positive_number, "unit": is_valid_unit,
              "date_checked": is_valid_file_date}
    errors = []
    for field in FIELDS:
        value = row.get(field) or ""  # a missing column counts as empty instead of crashing
        if not is_not_empty(value):
            errors.append(f"missing {field}")
        elif field in checks and not checks[field](value):
            errors.append(f"invalid {field}")
    return errors


# ---------- story 3: loading and saving ----------

def load_offers(filename):
    offers = []
    try:
        with open(filename, encoding="utf-8") as file:
            print(f"{filename} found")
            for line, row in enumerate(csv.DictReader(file), start=2):  # line 1 is the header
                errors = validate_row(row)
                if errors:  # broken row: skip it and report the line
                    print(f"Line {line} skipped: {', '.join(errors)}")
                else:
                    offers.append(clean_offer(row))
    except FileNotFoundError:  # file missing: show a message instead of crashing
        print(f"{filename} not found")
    return offers


def save_offers(offers, filename):
    try:
        # newline="" stops an empty line between rows; missing columns are written empty
        with open(filename, "w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, CSV_COLUMNS, restval="", extrasaction="ignore")
            writer.writeheader()
            writer.writerows(offers)
        print(f"{len(offers)} offers saved to {filename}")
    except OSError:  # e.g. no permission or the folder doesn't exist
        print(f"Could not save to {filename}")


# ---------- stories 2 and 3: duplicates and matching ----------

# If this supermarket already has the same brand and name, use that offer's id.
# This keeps a match the user confirmed earlier. Returns True when one was found.
def use_known_id(offers, new_offer):
    for offer in offers:
        if (offer["supermarket"] == new_offer["supermarket"]
                and normalize_text(offer["brand"]) == normalize_text(new_offer["brand"])
                and normalize_text(offer["name"]) == normalize_text(new_offer["name"])):
            new_offer["product_id"] = offer["product_id"]
            return True
    return False


# Adds the offer, or updates price and date when the same product, supermarket and
# package quantity already exists. Returns "added", "updated" or "duplicate".
def add_or_update_offer(offers, new_offer):
    use_known_id(offers, new_offer)
    for offer in offers:
        same_market = offer["supermarket"] == new_offer["supermarket"]
        if (same_market and offer["product_id"] == new_offer["product_id"]
                and offer["quantity"] == new_offer["quantity"]
                and offer["unit"] == new_offer["unit"]):
            if offer["price"] == new_offer["price"] and offer["date_checked"] == new_offer["date_checked"]:
                return "duplicate"
            offer["price"], offer["date_checked"] = new_offer["price"], new_offer["date_checked"]
            return "updated"
    offers.append(new_offer)
    return "added"


# Uncertain match: same brand at another supermarket, a new id, and at least half of the
# name words shared. The user decides; on "y" the new offer gets the existing id.
def confirm_match(offers, new_offer, rejected):
    if use_known_id(offers, new_offer):
        return  # matched before: don't ask again
    known_ids = {offer["product_id"] for offer in offers}
    new_words = set(normalize_text(new_offer["name"]).split())
    for offer in offers:
        words = set(normalize_text(offer["name"]).split())
        pair = (new_offer["product_id"], offer["product_id"])
        if (new_offer["product_id"] not in known_ids and pair not in rejected
                and offer["supermarket"] != new_offer["supermarket"]
                and normalize_text(offer["brand"]) == normalize_text(new_offer["brand"])
                and len(words & new_words) / len(words | new_words) >= 0.5):
            print(f"\nUncertain match: {new_offer['name']} ({new_offer['supermarket']})"
                  f" and {offer['name']} ({offer['supermarket']})")
            if ask_until_valid("Same product? (y/n): ", "answer", is_yes_or_no).lower() == "y":
                new_offer["product_id"] = offer["product_id"]
                return
            rejected.add(pair)  # don't ask the same question again


# ---------- menu options (main.py) ----------

# Story 1: the user types in an offer. A wrong value is explained and asked again.
def add_offer(offers):
    questions = [("name", "Product name: ", is_not_empty), ("brand", "Brand: ", is_not_empty),
                 ("category", "Category: ", is_not_empty),
                 ("supermarket", "Supermarket (Coop, Migros, Denner): ", is_valid_supermarket),
                 ("price", "Price in CHF: ", is_positive_number),
                 ("quantity", "Package quantity: ", is_positive_number),
                 ("unit", "Unit (g, kg, ml, l, piece): ", is_valid_unit),
                 ("source_url", "Source URL: ", is_not_empty),
                 ("date_checked", "Date checked (DD-MM-YYYY): ", is_valid_date)]
    offer = {field: ask_until_valid(prompt, field, check) for field, prompt, check in questions}
    # optional fields, Enter to skip
    offer["promotion"] = ask_optional("Promotion (optional): ", "promotion", is_not_empty)
    offer["origin"] = ask_optional("Origin (optional): ", "origin", is_not_empty)
    offer["vegetarian"] = ask_optional(
        "Vegetarian? yes/no (optional): ", "vegetarian", is_yes_no).lower()
    offer["lactose_free"] = ask_optional(
        "Lactose free? yes/no (optional): ", "lactose_free", is_yes_no).lower()
    clean_offer(offer)
    confirm_match(offers, offer, set())
    result = add_or_update_offer(offers, offer)
    if result == "added":
        print("Offer added.")
    elif result == "updated":
        print("This offer already exists: price and date updated.")
    else:
        print("This offer already exists: nothing changed.")
    save_offers(offers, DATA_FILE)


# Story 1: the user imports offers from a CSV file of their choice.
def import_offers(offers):
    new_offers = load_offers(input("CSV file to import: ").strip())
    if not new_offers:
        return  # nothing to import, load_offers already said why
    check = ask_until_valid("Check for uncertain matches? (y/n): ", "answer", is_yes_or_no)
    rejected = set()
    counts = {"added": 0, "updated": 0, "duplicate": 0}
    for offer in new_offers:
        if check.lower() == "y":
            confirm_match(offers, offer, rejected)
        counts[add_or_update_offer(offers, offer)] += 1
    print(f"{counts['added']} added, {counts['updated']} updated, "
          f"{counts['duplicate']} duplicates skipped.")
    save_offers(offers, DATA_FILE)


if __name__ == "__main__":
    for offer in load_offers(DATA_FILE):
        print(offer["product_id"], "-", offer["name"], "-", offer["source_url"])
