from selectolax.lexbor import LexborHTMLParser
from urllib.parse import urljoin
import re
import csv
from dataclasses import dataclass, asdict, fields
from datetime import date
from pathlib import Path
import unicodedata


@dataclass
class Items:
    product_id: str | None
    name: str | None
    brand: str | None
    category: str | None
    price: float | None
    promotion: str | None
    supermarket: str | None
    quantity: float | None
    unit: str | None
    date_checked: str | None
    lactose_free: bool | None
    vegan: bool | None
    vegetarian: bool | None
    source_url: str | None


items = []
date_checked = date.today().strftime("%Y-%m-%d")  # story 1: DD-MM-YYYY


# for card in html.css("a.productTile"):
#     name_element = card.css_first(".productTile-details__name-value").text()
#     # print(repr(name_element.text())) #• repr(...) prints the string with its quotes and shows hidden characters. \n is a line break. Use repr whenever text looks strange: it shows you exactly what is there.
#     words = name_element.split()
#     # print(words)
#     name = " ".join(words)
#     items.append(Items(name=name))
#     print(name)


def get_attribute(card, selector, attribute_name):
    element = card.css_first(selector)
    if element is None:
        return None
    return element.attributes.get(attribute_name)


# same as the attribute fetcher but this one fetches the name | .text() instead
def get_text(card, selector):
    element = card.css_first(selector)
    if element is None:
        return None
    text = element.text()
    # remove invisible "format" characters (zero-width spaces, U+FEFF, ...)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Cf")
    return " ".join(text.split())


def parse_quantity(quantity):
    # Turns size text like "2x 6l" into a number and a unit: (12.0, "l").
    # Always returns TWO values, so the caller can write: amount, unit = parse_quantity(...)

    # Some cards have no quantity at all. Stop early instead of crashing.
    if quantity is None:
        return None, None

    # I DIDNT WRITE THIS COMMENT, I ASKED AI TO EXPLAIN IT SO MY TEAM UNDERSTANDS REGEX.
    # The pattern, piece by piece:
    #   (?:(\d+)\s*x\s*)?   optional multipack part, e.g. "2x "
    #       (\d+)           group 1: the number of packs ("2")
    #       \s*x\s*         an "x", with or without spaces around it
    #       (?: ... )?      the whole part is optional and has no group number of its own
    #   (\d+(?:\.\d+)?)     group 2: the amount, whole or decimal ("6", "1.75")
    #       \.              a real dot (a plain . would mean "any character")
    #   \s*                 any number of spaces between amount and unit ("500 ml")
    #   (ml|cl|kg|g|l)      group 3: the unit; longer ones first, so "ml" is not read as "m" + "l"
    #   \b                  word boundary: the unit must end here
    # re.search looks for the pattern anywhere in the text.
    # It returns a match object, or None if nothing fits.
    # re.IGNORECASE: also match capital units like "6x1.5L" or "4 x 200G" (Migros).
    match = re.search(
        r"(?:(\d+)\s*x\s*)?(\d+(?:\.\d+)?)\s*(ml|cl|kg|g|l)\b", quantity, re.IGNORECASE
    )

    if match is not None:
        # Group 1 is None when there is no "2x" part, so it is a single pack.
        packs = int(match.group(1)) if match.group(1) else 1

        # Group 2 is text like "6" or "1.75"; float() turns it into a number.
        amount = float(match.group(2))

        # Group 3 is the unit as text: "l", "ml", "g", ... .lower() turns "L" into "l".
        unit = match.group(3).lower()

        # Total amount = packs x amount per pack: "2x 6l" -> 2 * 6.0 = 12.0
        return packs * amount, unit

    # No weight or volume: maybe it is sold in pieces (eggs, bread rolls, ...).
    # The shops write pieces in many ways: "10PCE", "6 Stück", "1 Stk.", "12 Pcs.", "1 pc.", "1 pair".
    match = re.search(
        r"(\d+)\s*(pieces|piece|pcs|pce|pc|stück|stk|pairs|pair)\b", quantity, re.IGNORECASE
    )
    if match is not None:
        count = int(match.group(1))
        if match.group(2).lower().startswith("pair"):
            count = count * 2  # a pair is 2 pieces
        return float(count), "pcs"

    # Sold by weight, e.g. meat at Migros: the price is per kilo.
    if "per kg" in quantity.lower():
        return 1.0, "kg"

    # Nothing found (e.g. "big"): nothing to parse.
    return None, None


def parse_price(price_text):
    # Turns price text into a number: "2.45 " -> 2.45, "4.90*" -> 4.9.
    # Swiss shops write whole francs and zero francs with a dash: "2.–" = 2.00, "–.95" = 0.95,
    # so the dash becomes a 0 first.
    if price_text is None:
        return None
    match = re.search(r"\d+(\.\d+)?", price_text.replace("–", "0"))
    return float(match.group()) if match else None


def coop_parser(html, category):
    for card in html.css("a.productTile"):

        name = get_text(card, ".productTile-details__name-value")
        quantity = get_text(card, ".productTile__quantity-text")
        amount, unit = parse_quantity(quantity)

        if quantity and name.endswith(quantity):
            name = name[: -len(quantity)].strip()

        item_id = card.attributes.get(
            "id"
        )  # reads the attributes of the card itself. No css_first is needed, because the ID sits on the div
        # the card is itself the <a> link; its href is relative, so add the shop's address
        link = urljoin("https://www.coop.ch", card.attributes.get("href"))
        # print(item_id, link)

        # get_text gives "" for an empty brand; "or None" turns that into None like the others
        brand = get_text(card, "span.productTile__productMeta-value-item") or None
        promotion = get_attribute(
            card, "span.productTile__price-text-saving-inner", "data-udo-coupon"
        )
        # category1 = card.attributes.get("data-udo-cat1")
        # category3 = card.attributes.get("data-udo-cat3")
        # category0 = card.attributes.get("data-udo-cat0")
        # print("0: ", category0)
        # print("1: ", category1)
        # print("3: ", category3)
        # print(brand)

        price = float(
            get_attribute(
                card,
                "dd.productTile__price-value",
                "data-udo-price",
            )
        )
        # print(price)
        # print(link)

        # True when the card has the label icon, False when it doesn't
        lactose_free = card.css_first(".icon-declaration_lactose_free") is not None
        vegan = card.css_first(".icon-declaration_vegan") is not None
        vegetarian = card.css_first(".icon-declaration_vegetarian") is not None

        items.append(
            Items(
                product_id=item_id,
                name=name,
                brand=brand,
                category=category,
                price=price,
                quantity=amount,
                unit=unit,
                promotion=promotion,
                supermarket="Coop",
                date_checked=date_checked,
                lactose_free=lactose_free,
                vegan=vegan,
                vegetarian=vegetarian,
                source_url=link,
            )
        )


def migros_parser(html, category):
    for card in html.css("article.product-card"):

        # only the product name ("Oat Drink"), not brand + description.
        # ^= means "starts with", because the number after "product-name-" changes on every card
        name = get_text(card, '[data-testid^="product-name-"]')

        quantity = get_text(card, ".weight-price-unit")
        amount, unit = parse_quantity(quantity)

        if quantity and name.endswith(quantity):
            name = name[: -len(quantity)].strip()

        item_id = card.attributes.get(
            "id"
        )  # reads the attributes of the card itself. No css_first is needed, because the ID sits on the div
        link = card.css_first("a.show-product-image").attributes.get("href")
        # first finds the link inside the card, then reads its href.
        # print(item_id, link)

        # Migros only shows a brand for other companies' products (Alpro, Oatly, ...).
        # A card without one is Migros's own product.
        brand = get_text(card, "span.name") or "Migros"
        promotion = get_text(card, 'span.badge-promo span[data-testid="description"]')
        # category1 = card.attributes.get("data-udo-cat1")
        # category3 = card.attributes.get("data-udo-cat3")
        # category0 = card.attributes.get("data-udo-cat0")
        # print("0: ", category0)
        # print("1: ", category1)
        # print("3: ", category3)
        # print(brand)

        price = parse_price(get_text(card, "span.actual"))

        # "or ''": a card without a description gives an empty text instead of None
        description = (get_text(card, "span.desc") or "").lower()

        lactose_free = "lactose" in description
        vegan = "vegan" in description
        vegetarian = "vegetarian" in description or vegan

        items.append(
            Items(
                product_id=item_id,
                name=name,
                brand=brand,
                category=category,
                price=price,
                quantity=amount,
                unit=unit,
                promotion=promotion,
                supermarket="Migros",
                date_checked=date_checked,
                lactose_free=lactose_free,
                vegan=vegan,
                vegetarian=vegetarian,
                source_url=link,
            )
        )


# Denner's search mixes in other products (searching "milch" also returns milk
# chocolate and salads), so the file name is often the wrong category.
# Denner also has no brand field. So category and brand are set by hand in
# pages/denner/products.csv: one row per product id (the number after "~p" in the link).
# Products missing there keep the category of their file name and get no brand.
# Products in a category Coop and Migros don't have (salad, potatoes, ...)
# stay in the file, otherwise they would fall back to their file name.
DENNER_PRODUCTS = {}
with open("pages/denner/products.csv", encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        DENNER_PRODUCTS[row["product_id"]] = row


def denner_parser(html, category):
    # The categories Coop and Migros have. Denner products in any other
    # category (salad, potatoes, ...) are skipped, because there is nothing to compare them with.
    # Works because the Coop and Migros loops run before the Denner loop.
    our_categories = {
        item.category for item in items if item.supermarket in ("Coop", "Migros")
    }

    for card in html.css("div.product-item"):

        name = get_text(card, "h3.product-item__title")

        # the link is absolute already, e.g.
        # https://www.denner.ch/de/aktionen/denner-mineralwasser~p1028633?variant=...
        link = get_attribute(card, "a.product-item__title-link", "href")

        # Denner cards have no id attribute: the id is the number after "~p" in the link
        id_match = re.search(r"~p(\d+)", link) if link else None
        item_id = id_match.group(1) if id_match else None

        # the hand-made category wins; otherwise keep the one from the file name
        by_hand = DENNER_PRODUCTS.get(item_id, {})
        product_category = by_hand.get("category") or category
        brand = by_hand.get("brand") or None  # an empty cell becomes None
        if product_category not in our_categories:
            continue  # e.g. salad or potatoes: Coop and Migros have no such category

        # Prices look like "5.95", "4.90*", "–.95" (= 0.95) or "2.–" (= 2.00)
        price = parse_price(get_text(card, ".price-tag__final-price"))

        # The subline is German and holds a description plus the size,
        # e.g. "ohne Kohlensäure, 1,5 Liter" or "frischback, 6 Stück, 240 g".
        # parse_quantity needs "1.5 l", so: decimal comma -> dot, "Liter" -> "l".
        subline = get_text(card, ".product-item__subline")
        quantity = subline
        if quantity is not None:
            quantity = re.sub(r"(\d),(\d)", r"\1.\2", quantity)
            quantity = quantity.replace("Liter", "l")
        amount, unit = parse_quantity(quantity)

        # Denner writes eggs as "10 x 53 g+" (10 eggs of at least 53 g).
        # Eggs are compared per piece, so count the eggs instead of adding up grams.
        if product_category == "eggs" and quantity is not None:
            eggs_match = re.search(r"(\d+)\s*x", quantity)
            if eggs_match:
                amount, unit = float(eggs_match.group(1)), "pcs"

        # Discount badge: "40%", "30% ab 3 Stück", "½ PREIS". Translated to English.
        promotion = get_text(card, ".price-tag__discount")
        if promotion is not None:
            promotion = promotion.replace("½ PREIS", "50%")
            promotion = promotion.replace(" ab ", " from ").replace("Stück", "pieces")

        # Label pictures (vegan, vegetarian, bio, ...) are <img> tags.
        # The label is the start of the picture's file name: "vegan_ubOC.avif" -> "vegan"
        labels = [
            Path(img.attributes.get("src") or "").name.split("_")[0]
            for img in card.css(".product-item__badges img")
        ]

        # German words to look for in the name and subline
        text = f"{name} {subline}".lower()
        lactose_free = "laktosefrei" in text
        vegan = "vegan" in labels or "vegan" in text
        vegetarian = "vegetarian-de" in labels or "vegetari" in text or vegan

        items.append(
            Items(
                product_id=item_id,
                name=name,
                brand=brand,  # from pages/denner/products.csv
                category=product_category,
                price=price,
                quantity=amount,
                unit=unit,
                promotion=promotion,
                supermarket="Denner",
                date_checked=date_checked,
                lactose_free=lactose_free,
                vegan=vegan,
                vegetarian=vegetarian,
                source_url=link,
            )
        )


# for card in html.css("a.productTile"):
#     price = float(
#         get_attribute(
#             card,
#             "dd.productTile__price-value",
#             "data-udo-price",
#         )
#     )
#     items.append(Items(price_chf=price))
#     print(price)


# Each supermarket: the folder with its saved pages, how its product cards are
# marked in the HTML, and the function that reads them.
# Denner must come last: it uses the categories Coop and Migros have.
SUPERMARKETS = [
    ("pages/coop", "a.productTile", coop_parser),
    ("pages/migros", "article.product-card", migros_parser),
    ("pages/denner", "div.product-item", denner_parser),
]

for folder, card_selector, parser in SUPERMARKETS:
    # every saved page in the folder (milk_1.htm, bread.html, ...): matches .html and .htm
    for path in sorted(Path(folder).glob("*.htm*")):
        text = path.read_text(encoding="utf-8")  # reads the text into one long string
        html = LexborHTMLParser(text)  # turns the string into a tree we can search
        print(path, "->", len(html.css(card_selector)), "cards")
        parser(html, path.stem.split("_")[0])  # "milk_2" -> "milk"


# Fixes made by hand, in manual_fixes.csv. One row per product; supermarket + product_id find it.
# test.csv is rewritten on every run, so hand fixes must live in their own file.
# An empty cell changes nothing, so only fill in what you know.
#   category: "remove" drops the product (the shop's search returned things like
#             "Bread Knife" or cat food); another category moves it there.
#   brand, price, quantity, unit: values the page doesn't show.
#   new_name: renames the product, so the same product has the same name in every
#             supermarket (Migros only says "Mineral water", Coop says "Vittel ...").
#             The name column is only there to make the file readable.
with open("manual_fixes.csv", encoding="utf-8-sig") as f:
    manual_fixes = {(row["supermarket"], row["product_id"]): row for row in csv.DictReader(f)}

for item in items:
    fix = manual_fixes.get((item.supermarket, item.product_id))
    if fix is None:
        continue
    if fix["category"]:
        item.category = fix["category"]
    if fix["brand"]:
        item.brand = fix["brand"]
    if fix["price"]:
        item.price = float(fix["price"])
    if fix["quantity"]:
        item.quantity = float(fix["quantity"])
    if fix["unit"]:
        item.unit = fix["unit"]
    if fix.get("new_name"):  # .get: older rows have no new_name cell
        item.name = fix["new_name"]

# Drop the removed products, and products listed twice:
# the same product can be in two files (a loaf of bread in bread.htm and flour.htm).
# Also drop products without a price, size or brand (mostly Migros "Regional price" cards):
# story 1 says required fields must not be empty.
# A value filled in manual_fixes.csv keeps the product.
seen = set()
kept = []
for item in items:
    key = (item.supermarket, item.product_id)
    if item.category == "remove" or key in seen:
        continue
    if item.price is None or item.quantity is None or item.brand is None:
        continue
    seen.add(key)
    kept.append(item)
items = kept


# this has to be at the end so it write to the file
with open("offers.csv", "w", newline="", encoding="utf-8") as k:
    writer = csv.DictWriter(k, fieldnames=[field.name for field in fields(Items)])
    writer.writeheader()
    for item in items:
        writer.writerow(asdict(item))
