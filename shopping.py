# Checking the shopping budget

def ask_budget():
    is_running = True

    while is_running:
        text = input("Enter budget in CHF: ")

        try:
            budget = float(text)

            if 0 < budget < float("inf"):
                is_running = False
                return budget
            else:
                print("Enter a number higher than zero.")

        except ValueError:
            print(f"Invalid budget: {text}")
            print("Please enter a valid numerical amount.")


# Check the shopping-list totals against the budget
def check_cart(totals, missing):
    budget = ask_budget()

    for market in totals:
        total = totals[market]
        missing_products = missing[market]

        print(f"\n--- {market} ---")

        # A complete final cost cannot be confirmed if products are missing
        if len(missing_products) > 0:
            print("The final cost cannot be confirmed.")
            print("Some products are missing.")
        elif total <= budget:
            money_left = budget - total

            print(f"Total: CHF {total:.2f}")
            print(f"Budget: CHF {budget:.2f}")
            print(f"Money left: CHF {money_left:.2f}")
            print("Within the budget.")
        else:
            money_over = total - budget

            print(f"Total: CHF {total:.2f}")
            print(f"Budget: CHF {budget:.2f}")
            print(f"Over budget by: CHF {money_over:.2f}")
            print("Over the budget.")


# Example data for testing this file separately
if __name__ == "__main__":
    totals = {
        "Coop": 23.90,
        "Migros": 19.95,
        "Denner": 18.10
    }

    missing = {
        "Coop": [],
        "Migros": [],
        "Denner": []
    }

    check_cart(totals, missing)
