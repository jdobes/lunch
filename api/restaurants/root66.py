# -*- coding: utf-8 -*-
import logging

from .utils import current_week_days, fetch

NAME = "Root66"
URL = "https://root66.cz"
GPS = (49.1896288, 16.6166833)

CATEGORY_URL = "https://root66.cz/kliknuta-kategorie/%s"

STATIC_MENU_NOTE = "Stálá nabídka (restaurace nemá denní menu)"

# Root66 has no daily menu at all, so we show a lunch-relevant slice of the
# permanent a-la-carte offer (the full card is ~158 items).
# shortcut: category ids are hardcoded because this endpoint returns products
# only, never the category name; revisit if Root66 renumbers its categories.
CATEGORIES = (
    (21, "Buffet"),
    (1, "Polévky"),
    (3, "Vietnamské speciality"),
    (15, "Pad Thai"),
)

# "KRABICE" - boxes and cutlery, listed as a product inside every category.
PACKAGING_CATEGORY = 23

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def _category_lines(category_id, seen):
    response = fetch(CATEGORY_URL % category_id)
    if not response:
        return []
    try:
        products = response.json()["products"]
    except (ValueError, KeyError):
        logger.warning("Unexpected response for Root66 category %s", category_id)
        return []

    lines = []
    for product in products:
        if product.get("skryte") or PACKAGING_CATEGORY in product.get("kategorie", []):
            continue
        if product["id"] in seen:
            continue
        seen.add(product["id"])
        name = " ".join(product["nazev"].split())
        price = product.get("cena")
        lines.append("%s %d Kč" % (name, price) if price else name)
    return lines


def parse_menu():
    lines = []
    seen = set()
    for category_id, heading in CATEGORIES:
        category_lines = _category_lines(category_id, seen)
        if category_lines:
            lines.append("%s:" % heading)
            lines.extend(category_lines)

    if not lines:
        logger.warning("Root66 returned no products")
        return {}

    lines.insert(0, STATIC_MENU_NOTE)
    return {day: list(lines) for day in current_week_days()}


if __name__ == "__main__":
    # Debugging
    logging.basicConfig(format="%(asctime)s:%(levelname)s:%(name)s:%(message)s")
    menu = parse_menu()
    assert len(menu) == 5, menu.keys()
    for menu_day, menu_lines in menu.items():
        assert menu_lines[0] == STATIC_MENU_NOTE
        assert len(menu_lines) > 10
        print(menu_day, len(menu_lines))
    # every day must own its list, the app may edit them per day
    assert len(set(id(v) for v in menu.values())) == 5
