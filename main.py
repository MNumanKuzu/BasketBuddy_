# This is where the program starts. It loads the data and shows the main menu (story 3).

from data import load_offers, save_offers, add_offer, import_offers, DATA_FILE
from browse import browse_menu
from shopping_list import (
    add_product,
    show_shopping_list,
    change_quantity,
    remove_product,
    save_shopping_list,
    load_shopping_list,
)
from compare_lists import compare_totals, show_comparison
from shopping import check_cart
from compare import compare_menu


def main():
    offers = load_offers(DATA_FILE)  # load the saved offers when the app starts
    if len(offers) == 0:
        print("No offers loaded. The app continues with an empty dataset.")

    shopping_list = []

    running = True
    while running:
        print("\n===== BasketBuddy =====")
        print("1 - Search and browse products")
        print("2 - Show shopping list")
        print("3 - Add product to shopping list")
        print("4 - Change quantity in shopping list")
        print("5 - Remove product from shopping list")
        print("6 - Save shopping list")
        print("7 - Load shopping list")
        print("8 - Compare shopping-list totals")
        print("9 - Check budget")
        print("10 - Add offer manually")
        print("11 - Import offers from CSV")
        print("12 - Compare prices and savings")
        print("13 - Save offers")
        print("0 - Exit")
        choice = input("Choose an option: ")

        # Mischa: stories 10, 11, 12
        if choice == "1":
            browse_menu(offers)

        # Muhammed: story 7
        elif choice == "2":
            show_shopping_list(shopping_list)
        elif choice == "3":
            add_product(shopping_list, offers)
        elif choice == "4":
            change_quantity(shopping_list)
        elif choice == "5":
            remove_product(shopping_list)
        elif choice == "6":
            save_shopping_list(shopping_list)
        elif choice == "7":
            loaded_list = load_shopping_list()
            if loaded_list is not None:  # keep the old list if loading failed
                shopping_list = loaded_list

        # Muhammed: stories 8 and 9
        elif choice == "8" or choice == "9":
            if len(shopping_list) == 0:
                print("Your shopping list is empty.")
            else:
                totals, missing, chosen = compare_totals(shopping_list, offers)
                if choice == "8":
                    show_comparison(totals, missing, chosen)
                else:
                    check_cart(totals, missing)

        # Kris: story 1
        elif choice == "10":
            add_offer(offers)
        elif choice == "11":
            import_offers(offers)

        # Kris: story 3
        elif choice == "13":
            save_offers(offers, DATA_FILE)

        # Can: stories 4, 5 and 6
        elif choice == "12":
            compare_menu(offers)
            
        elif choice == "0":
            running = False
            print("Goodbye!")
        else:
            print("Invalid option. Please choose a number from the menu.")


if __name__ == "__main__":
    main()
