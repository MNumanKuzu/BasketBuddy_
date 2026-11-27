# Kris does this file

import csv

DATA_FILE = "offers.csv"

def load_offers(filename):
    offers = [] # empty list used to store and update
    try:
        with open(filename, encoding='utf-8') as file:
            # the encoding here is important because it will only use english letters
            reader = csv.DictReader(file)
            print(f"{filename} found")
            for row in reader:
                row["price"] = float(row["price"]) # im only converting the price to float value instea od text here
                row["quantity"] = float(row["quantity"])
                offers.append(row) # add this row (one offer as a dictionary) to the list
    except FileNotFoundError: # file missing: show a message instead of crashing
        print(f"{filename} not found")
    return offers


if __name__ == "__main__":
    offers = load_offers(DATA_FILE) # call the function and store the returned list of offers
    for offer in offers:
        print(offer["product_id"], end=" - ")
        print(offer["name"], end=" - ")
        print(offer["source_url"])


#bread, eggs, milk, pasta, flour, meat, water, fish, sauces, sweets.