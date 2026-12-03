from selectolax.lexbor import LexborHTMLParser

with open("pages/migros/milk.htm", encoding="utf-8") as f:
    html = LexborHTMLParser(f.read())

cards = html.css("article.product-card")
print(len(cards), "cards found")


def get_attribute(card, selector, attribute_name):
    element = card.css_first(selector)
    if element is None:
        return None
    return element.attributes.get(attribute_name)


for card in cards[:5]:  # just the first 5
    name_element = card.css_first(".namedesc")
    if name_element is None:
        print("no .namedesc in this card")
        continue
    print(repr(" ".join(name_element.text().split())))

    quantity_element = card.css_first(".weight-price-unit")
    quantity = " ".join(quantity_element.text().split()) if quantity_element else None

    # print(quantity)

    item_id = card.attributes.get(
        "id"
    )  # reads the attributes of the card itself. No css_first is needed, because the ID sits on the div
    link = card.css_first("a.show-product-image").attributes.get("href")
    # first finds the link inside the card, then reads its href.
    # print(item_id, link)
    # print(item_id + link)

    brand = card.css_first("span.name").text()
    # print(brand)
    promotion = get_attribute(card, "span.badge-promo", "data-testid=description")
    promotion_checker = card.css_first(
        'span.badge-promo span[data-testid="description"]'
    ).text()

    price = float(card.css_first("span.actual").text())
    price += 2
    # print(price)

    description_element = card.css_first("span.desc")
    description = description_element.text().lower() if description_element else ""
    print(description)

    lactose_free = "lactose" in description
    vegan = "vegan" in description
    vegetarian = "vegetarian" in description or vegan
    print(vegetarian)
