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

| Member | Responsibility |
|---|---|
| Kris | Data collection, standardisation, and integration |
| Can | Price comparisons and savings |
| Muhammed | Shopping list and budget |
| Mischa | Product search and browsing |

Kris takes the most technically demanding role because he has the most programming experience.

## Kris: Data collection and integration

### 1. Collect supermarket product data

**User story:**  
As a shopper, I want product information and prices from different supermarkets, so that I can compare their offers.

**Tasks:**

- Collect product name, brand, category, supermarket, price in CHF, package quantity, unit, source URL, and date checked.
- Support manual entry or CSV import.
- Add automated collection if feasible within the project scope.
- Validate required fields, positive prices and quantities, and valid dates.

### 2. Standardise and match products

**User story:**  
As a shopper, I want equivalent products to be recognised across supermarkets, so that comparisons are meaningful.

**Tasks:**

- Separate package quantities into numeric values and units, such as `380` and `g`.
- Standardise names and units.
- Assign the same product identifier to offers for the same brand and variant.
- Keep different package quantities identifiable.
- Detect duplicate offers.
- Flag uncertain product matches for review.

### 3. Save, load, and integrate the dataset

**User story:**  
As a shopper, I want the app to remember collected prices, so that I can compare offers whenever I use it.

**Tasks:**

- Save and load offers using a shared CSV format.
- Update existing offers without creating duplicates.
- Handle missing files and invalid records with clear messages.
- Build the main console menu.
- Connect the features implemented by the team.

## Can: Price comparisons and savings

### 4. Compare package prices

**User story:**  
As a shopper, I want to compare the same product and package quantity across supermarkets, so that I can find the cheapest offer.

**Tasks:**

- Display matching offers with supermarket, package quantity, price, and date checked.
- Sort offers from cheapest to most expensive.
- Highlight the cheapest offer, including ties.
- Explain when no equivalent offer is available.

### 5. Compare prices per unit

**User story:**  
As a shopper, I want to compare prices per kilogram, litre, or piece, so that I can compare different package quantities fairly.

**Tasks:**

- Calculate prices per kilogram, litre, or piece.
- Convert grams to kilograms and millilitres to litres.
- Display package prices alongside unit prices.
- Only compare compatible units and equivalent products.

### 6. Calculate potential savings

**User story:**  
As a shopper, I want to see how much I could save compared with my selected supermarket, so that I can decide where to buy a product.

**Tasks:**

- Let the user choose a product, package quantity, and reference supermarket.
- Compare its price with the cheapest equivalent offer.
- Display savings in CHF and as a percentage.
- Handle missing offers and cases with no savings.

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

**Tasks:**

- Accept partial names and ignore capitalisation.
- Display matching products.
- Let the user select a result to view its recorded offers.
- Handle empty searches and searches without matches.

### 11. Browse products by category

**User story:**  
As a shopper, I want to browse product categories, so that I can discover products without knowing their exact names.

**Tasks:**

- Display categories available in the dataset.
- Let the user select a category and view its products.
- Display product names and brands.
- Validate menu selections.
- Allow returning to the previous menu.

### 12. Filter offers by supermarket

**User story:**  
As a shopper, I want to view offers from a selected supermarket, so that I can check its recorded products and prices.

**Tasks:**

- Display available supermarkets and accept a selection.
- Show product names, package quantities, prices, and dates checked.
- Handle supermarkets without recorded offers.
- Validate selections.
- Allow returning to the previous menu.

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
