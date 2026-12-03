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
date_checked = date.today().strftime("%d.%m.%Y")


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
    match = re.search(r"(?:(\d+)\s*x\s*)?(\d+(?:\.\d+)?)\s*(ml|cl|kg|g|l)\b", quantity)

    # No number + unit found (e.g. "big"): nothing to parse.
    if match is None:
        return None, None

    # Group 1 is None when there is no "2x" part, so it is a single pack.
    packs = int(match.group(1)) if match.group(1) else 1

    # Group 2 is text like "6" or "1.75"; float() turns it into a number.
    amount = float(match.group(2))

    # Group 3 is the unit as text: "l", "ml", "g", ...
    unit = match.group(3)

    # Total amount = packs x amount per pack: "2x 6l" -> 2 * 6.0 = 12.0
    return packs * amount, unit


def coop_parser(html, category):
    for card in html.css("a.productTile"):

        name_element = card.css_first(".productTile-details__name-value").text()
        # print(repr(name_element.text())) #• repr(...) prints the string with its quotes and shows hidden characters. \n is a line break. Use repr whenever text looks strange: it shows you exactly what is there.
        words = name_element.split()
        # print(words)
        name = " ".join(words)
        # print(name)

        quantity_element = card.css_first(".productTile__quantity-text")
        quantity = (
            " ".join(quantity_element.text().split()) if quantity_element else None
        )

        amount, unit = parse_quantity(quantity)

        if quantity and name.endswith(quantity):
            name = name[: -len(quantity)].strip()

        item_id = card.attributes.get(
            "id"
        )  # reads the attributes of the card itself. No css_first is needed, because the ID sits on the div
        link = urljoin(
            "https://www.coop.ch",
            card.css_first("a.productTile").attributes.get("href"),
        )  # first finds the link inside the card, then reads its href.
        # print(item_id, link)

        brand = card.css_first("span.productTile__productMeta-value-item").text()
        promotion = get_attribute(
            card, "span.productTile__price-text-saving-inner", "data-udo-coupon"
        )
        print(promotion)
        # category1 = card.attributes.get("data-udo-cat1")
        # category3 = card.attributes.get("data-udo-cat3")
        # category0 = card.attributes.get("data-udo-cat0")
        print(category)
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

        lactose_free = False
        lactose_check = card.css_first(".icon-declaration_lactose_free")
        if lactose_check is not None:
            lactose_free = True

        vegan = False
        vegan_check = card.css_first(".icon-declaration_vegan")
        if vegan_check is not None:
            vegan = True

        vegetarian = False
        vegetarian_check = card.css_first(".icon-declaration_vegetarian")
        if vegetarian_check is not None:
            vegetarian = True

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

        quantity_element = card.css_first(".weight-price-unit")
        quantity = (
            " ".join(quantity_element.text().split()) if quantity_element else None
        )

        amount, unit = parse_quantity(quantity)

        if quantity and name.endswith(quantity):
            name = name[: -len(quantity)].strip()

        item_id = card.attributes.get(
            "id"
        )  # reads the attributes of the card itself. No css_first is needed, because the ID sits on the div
        link = card.css_first("a.show-product-image").attributes.get("href")
        # first finds the link inside the card, then reads its href.
        # print(item_id, link)

        brand = get_text(card, "span.name")
        promotion = get_text(card, 'span.badge-promo span[data-testid="description"]')
        print(promotion)
        # category1 = card.attributes.get("data-udo-cat1")
        # category3 = card.attributes.get("data-udo-cat3")
        # category0 = card.attributes.get("data-udo-cat0")
        print(category)
        # print("0: ", category0)
        # print("1: ", category1)
        # print("3: ", category3)
        # print(brand)

        price_text = get_text(card, "span.actual")
        if price_text is not None:
            match = re.search(r"\d+(\.\d+)?", price_text)
            price = float(match.group()) if match else None
        else:
            price = None

        description_element = card.css_first("span.desc")
        description = description_element.text().lower() if description_element else ""
        print(description)

        lactose_free = "lactose" in description
        vegan = "vegan" in description
        vegetarian = "vegetarian" in description or vegan
        print(vegetarian)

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


for size in ["1kg", "500g", "2x 250g", "big", "1l", "500ml", "100cl"]:
    match = re.search(r"(\d+)\s*(kg|g|l|ml|cl)", size)

    if match is None:
        print(size, "-> no match")
    else:
        print(size, "->", match.group(1), match.group(2))

# Go through every saved Coop page (milk_1.html, bread_1.html, ...)
for path in sorted(Path("pages/coop").glob("*.htm*")):  # matches .html and .htm
    text = path.read_text(encoding="utf-8")  # reads the text into one long string
    html = LexborHTMLParser(text)  # turns the string into a tree we can search
    print(path.name, "->", len(html.css("a.productTile")), "cards")
    coop_parser(html, path.stem.split("_")[0])  # "milk_2" -> "milk"

for path in sorted(Path("pages/migros").glob("*.htm*")):  # matches .html and .htm
    text = path.read_text(encoding="utf-8")  # reads the text into one long string
    html = LexborHTMLParser(text)  # turns the string into a tree we can search
    print(path.name, "->", len(html.css("article.product-card")), "cards")
    migros_parser(html, path.stem.split("_")[0])  # "milk_2" -> "milk"


# this has to be at the end so it write to the file
with open("test.csv", "w", newline="", encoding="utf-8") as k:
    writer = csv.DictWriter(k, fieldnames=[field.name for field in fields(Items)])
    writer.writeheader()
    for item in items:
        writer.writerow(asdict(item))
