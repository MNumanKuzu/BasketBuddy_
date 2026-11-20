# Muhammed does the shopping

#checking budget
def ask_budget():
    is_running = True
    
    while is_running:
       
        text = input("Enter Budget:")
        try:
            budget = float(text)
        except ValueError:
            print(f"Budget out of range: {text}")
            continue
        if budget <= 0:
            print("Enter a number higher than zero")
        else:
            is_running = False
            return budget # stores the number (budget)


#check the cart

def check_cart(totals, missing):
    budget = ask_budget()

    for market in totals:
        total = totals[market]
        missing_products = missing[market] 

        if len(missing_products) > 0:
            print("Cost cant be confirmed")
        elif total <= budget:
            money_left = budget - total
            print(f"Total: {total:.2f} -- Budget: {budget:.2f} -- Money Left: {money_left:.2f}")
            print("Within the Budget")
        else:
            money_over = total - budget
            print(f"Total: {total:.2f} -- Budget: {budget:.2f} -- Over Budget By: {money_over:.2f}")
            print("Over the Budget")

totals = {"Coop": 23.90, "Migros": 19.95, "Denner": 18.10}
missing = {"Coop": [], "Migros": [], "Denner": []}

check_cart(totals, missing)

#Story 9 DONE

#Story 7

import csv
from data import load_offers, DATA_FILE

