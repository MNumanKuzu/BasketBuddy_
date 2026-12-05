# Swiss Supermarket Price Comparison

## Project overview

A Python command-line application that helps shoppers compare recorded prices from Coop, Migros, and Denner.

The application will support:

- User interaction through the console.
- Input validation.
- Reading and writing files..
- Product searches, price comparisons, and shopping lists.

Package quantity refers to the amount inside a package, such as 380g, 1L, or 6 pieces.

## Work distribution

Each team member is responsible for implementing three user stories.

| Member   | Responsibility                                    |
| -------- | ------------------------------------------------- |
| Kris     | Data collection, standardisation, and integration |
| Can      | Price comparisons and savings                     |
| Muhammed | Shopping list and budget                          |
| Mischa   | Product search and browsing                       |

Kris takes the most technically demanding role because he has the most programming experience.

## Kris: Data collection and integration

### 1. Collect supermarket product data

**User story:**  
As a shopper, I want product information and prices from different supermarkets, so that I can compare their offers.

**Acceptance criteria**

- The user can add an offer manually by entering product name, brand, category, supermarket, price in CHF, package quantity, unit, source URL, and date checked.
- The user can import offers from a CSV file.
- The supermarket must be Coop, Migros, or Denner.
- Required fields must not be empty.
- The price and the package quantity must be positive numbers.
- The date checked must be a valid date in the format DD-MM-YYYY and must not be in the future.
- Given the user enters an invalid value, when the entry is validated, then the application displays an error message naming the invalid field and requests the value again.
- Given the CSV file does not exist or contains invalid rows, when the user imports it, then the application displays an error message, reports the invalid rows, imports the valid rows, and does not crash.
- Automated collection is an optional extension and is not required for this user story to be accepted.

### 2. Standardise and match products

**User story:**  
As a shopper, I want equivalent products to be recognised across supermarkets, so that comparisons are meaningful.

**Acceptance criteria**

-- The package quantity is separated into a numeric value and a unit, such as `380` and `g`.

- Unit spellings are converted to a fixed set of units (g, kg, ml, l, piece).
- Product names and brands are standardised, so that differences in capitalisation and surrounding spaces do not create different products.
- Offers for the same brand and variant from different supermarkets receive the same product identifier.
- Offers of the same product with different package quantities remain identifiable as separate offers.
- Given two offers have the same product, supermarket, and package quantity, when the second offer is added, then the application detects the duplicate and informs the user.
- Given the application cannot determine with certainty whether two offers are the same product, when they are matched, then the match is flagged as uncertain and the user is asked to confirm or reject it.

### 3. Save, load, and integrate the dataset

**User story:**  
As a shopper, I want the app to remember collected prices, so that I can compare offers whenever I use it.

**Acceptance criteria**

- The user can save all offers to a CSV file and the application loads them again when it is started.
- The CSV file uses the structure agreed by the team, including a header row with all fields.
- Given an offer for the same product, supermarket, and package quantity already exists, when the user enters a new price or date checked, then the existing offer is updated and no duplicate is created.
- Given the data file does not exist, when the application starts or the user loads the data, then the application displays a clear message and continues with an empty dataset without crashing.
- Given the data file contains invalid records, when it is loaded, then the invalid records are skipped, the affected lines are reported, and the valid records are loaded.
- The main console menu gives access to all features implemented by the team and accepts only valid options.
- Given the user selects a feature in the main menu, when the feature is finished, then the user returns to the main menu and can exit the application from it.

## Can: Price comparisons and savings

### 4. Compare package prices

**User story:**  
As a shopper, I want to compare the same product and package quantity across supermarkets, so that I can find the cheapest offer.

**Acceptance criteria**

- The user can select a product and a package quantity.
- The application displays all matching offers with supermarket, package quantity, price, and date checked.
- The offers are sorted from cheapest to most expensive.
- All prices are displayed in CHF with exactly two decimal places.
- The cheapest offer is highlighted; given several offers have the same lowest price, then all of them are highlighted.
- Given there is no equivalent offer from another supermarket, when the comparison is requested, then the application explains that no comparison is possible.
- Given the user enters an invalid selection, when the selection is validated, then the application displays an error message and requests a valid selection.

### 5. Compare prices per unit

**User story:**  
As a shopper, I want to compare prices per kilogram, litre, or piece, so that I can compare different package quantities fairly.

**Acceptance criteria**

- The application calculates the price per kilogram for weight products, per litre for volume products, and per piece for piece products.
- Grams are converted to kilograms and millilitres to litres before the price per unit is calculated.
- The package price and the price per unit are displayed together for each offer.
- The offers are sorted by price per unit from cheapest to most expensive, and the lowest price per unit is highlighted.
- All prices are displayed in CHF with exactly two decimal places.
- Given offers have incompatible units, such as kilogram and litre, when they are compared, then the application does not compare them and explains why.
- Only offers of equivalent products are compared.

### 6. Calculate potential savings

**User story:**  
As a shopper, I want to see how much I could save compared with my selected supermarket, so that I can decide where to buy a product.

**Acceptance criteria**

- The user can choose a product, a package quantity, and a reference supermarket.
- The application compares the price at the reference supermarket with the cheapest equivalent offer.
- The savings are displayed in CHF with exactly two decimal places and as a percentage.
- Given the reference supermarket already has the cheapest price, when the savings are calculated, then the application states that no savings are possible.
- Given the reference supermarket has no offer for the selected product and package quantity, when the savings are requested, then the application displays an explanatory message and does not calculate savings.
- Given no equivalent offer from another supermarket exists, when the savings are requested, then the application explains that no comparison is possible.
- Given the user enters an invalid selection, when the selection is validated, then the application displays an error message and requests a valid selection.

## Muhammed: Shopping list and budget

### 7. Manage and save a shopping list

**User story:**  
As a shopper, I want to create, modify, and save a shopping list, so that I can plan my purchases and reuse the list later.

**Acceptance criteria**

- The user can add products to the shopping list by selecting a product and entering the number of packages.
- Each entry displays the product name, package quantity, and number of packages.
- The user can change the quantity or remove a product from the shopping list.
- The number of packages must be a positive whole number.
- The user can save the shopping list to a file and load it again later.
- Given the shopping-list file does not exist or contains invalid data, when the user attempts to load it, then the application displays an error message without crashing.

### 8. Compare shopping-list totals

**User story:**  
As a shopper, I want to compare the total cost of my shopping list across Coop, Migros, and Denner, so that I can choose where to shop.

**Acceptance criteria**

- The application calculates the total cost of the shopping list separately for Coop, Migros, and Denner.
- The calculation considers product prices, package quantities, and the number of packages.
- All prices and totals are displayed in CHF with exactly two decimal places.
- The application identifies the cheapest supermarket that has every requested product available.
- Given a supermarket is missing one or more requested products, when the comparison is displayed, then the missing products are listed and the total is labelled as incomplete.

### 9. Check a shopping budget

**User story:**
As a shopper, I want to compare my shopping-list totals with a budget, so that I can control my spending.

**Acceptance criteria**

- The user can enter a budget in CHF, which must be a positive numerical value.
- Given the user enters an invalid budget, when the budget is validated, then the application displays an error message and requests a valid amount.
- The application compares the budget with each supermarket's complete shopping-list total.
- The application displays the remaining budget or the amount exceeded.
- Given a supermarket's total is incomplete because products are missing, when the budget is checked, then the application explains that the final cost cannot be confirmed.

## Mischa: Product search and browsing

### 10. Search for products

**User story:**  
As a shopper, I want to search by product name, so that I can quickly find what I need.

**Acceptance criteria**

- The user can enter a search term to search by product name.
- The search accepts partial names and ignores capitalisation.
- The application displays all matching products with product name and brand; a product that is offered by several supermarkets is listed only once.
- The user can select a result to view its recorded offers with supermarket, package quantity, price, and date checked.
- Given the user enters an empty search term, when the search is validated, then the application displays an error message and requests a search term.

### 11. Browse products by category

**User story:**  
As a shopper, I want to browse product categories, so that I can discover products without knowing their exact names.

**Acceptance criteria**

- The application displays each category available in the dataset once.
- The user can select a category and view its products.
- The application displays the name and brand of each product in the selected category.
- Given the user enters an invalid menu selection, when the selection is validated, then the application displays an error message and requests a valid selection.
- Given the dataset contains no categories, when the user wants to browse categories, then the application displays an explanatory message.
- The user can return to the previous menu from the category list and from the product list.

### 12. Filter offers by supermarket

**User story:**  
As a shopper, I want to view offers from a selected supermarket, so that I can check its recorded products and prices.

**Acceptance criteria**

- The application displays the available supermarkets and the user can select one.
- The application displays the product name, package quantity, price, and date checked of each offer of the selected supermarket.
- All prices are displayed in CHF with exactly two decimal places.
- Given the selected supermarket has no recorded offers, when the offers are displayed, then the application informs the user that no offers are available.
- Given the user enters an invalid selection, when the selection is validated, then the application displays an error message and requests a valid selection.
- The user can return to the previous menu.

## Initial scope

- Three supermarkets: Coop, Migros, and Denner.
- Approximately 20 to 30 products.
- Recorded prices with a source and date checked.
- Manual entry or CSV import as the initial collection method.
- Automated collection as an optional extension.

## Shared working rules

- Agree on the CSV structure and product identifiers before implementing features.
- Kris provides a small sample dataset so everyone can start independently.
- Each member implements their own console prompts, input validation, and feature checks.
- Each member commits their own work using their own GitHub account.
- Each member prepares to explain their code and demonstrate their three user stories.
- Review the workload regularly and adjust task scope to keep contributions balanced.
