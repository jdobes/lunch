# -*- coding: utf-8 -*-
import logging

from .utils import current_week_days, fetch

NAME = "Los Capolitos"
URL = "https://www.capolitos.cz/menu"
GPS = (49.1896288, 16.6166833)

# Undocumented ordering API of the Vlněná branch, the only machine-readable source of the offer.
API_URL = "https://wapi.restia.cz/restaurants/brno/full.json"

STATIC_MENU_NOTE = "Stálá nabídka (restaurace nemá denní menu)"

# Drinks, sauces and other non-lunch categories, matched case-insensitively in the category title.
SKIPPED_CATEGORIES = ("limonád", "nealko", "pivo", "birell", "omáčk")

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def parse_menu():
    response = fetch(API_URL)
    if not response:
        return {}
    try:
        offer = response.json()["currentOffer"]
    except (ValueError, KeyError, TypeError):
        logger.warning("Unexpected response from %s", API_URL)
        return {}

    lines = [STATIC_MENU_NOTE]
    for category in offer:
        title = category.get("title", "").strip()
        if any(skipped in title.lower() for skipped in SKIPPED_CATEGORIES):
            continue
        dishes = [_dish_line(dish) for dish in category.get("dishes", []) if dish.get("isActive")]
        if dishes:
            lines.append("")
            lines.append(title)
            lines.extend(dishes)

    if len(lines) == 1:
        logger.warning("No dishes found in the Los Capolitos offer")
        return {}
    return {day: list(lines) for day in current_week_days()}


def _dish_line(dish):
    line = dish.get("title", "").strip()
    size = dish["sizes"][0] if dish.get("sizes") else {}
    if size.get("title"):
        line += " (%s)" % size["title"]
    if size.get("price"):
        # Prices are in hundredths of a crown.
        line += " %g Kč" % (size["price"] / 100)
    return line


if __name__ == "__main__":
    # Debugging
    logging.basicConfig(format="%(asctime)s:%(levelname)s:%(name)s:%(message)s")
    print(parse_menu())
