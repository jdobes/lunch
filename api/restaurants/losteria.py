# -*- coding: utf-8 -*-
import logging

from .utils import current_week_days, fetch_html

NAME = "L'Osteria"
URL = "https://losteria.net/cz/menu/"
GPS = (49.1900894, 16.6164823)

STATIC_NOTE = "Stálá nabídka (restaurace nemá denní menu)"
# Lunch-relevant part of the permanent card only; dolci/bambini/drinks are skipped.
CATEGORIES = (("Pasta", "pasta"), ("Pizza", "pizza"), ("Insalatone", "insalatone"))
# shortcut: full card is ~50 dishes, cut to keep a day readable; raise if users want everything
MAX_PER_CATEGORY = 12

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def parse_menu():
    lines = [STATIC_NOTE]
    for heading, slug in CATEGORIES:
        html = fetch_html("%s%s/" % (URL, slug))
        if not html:
            continue
        # The site shows no prices, so only dish names are available.
        names = (item.find("div", {"class": "name"})
                 for item in html.find_all("li", {"class": "restaurant-menu-item"}))
        dishes = [name.get_text(" ", strip=True) for name in names if name]
        if not dishes:
            logger.warning("No dishes found in L'Osteria category %s", slug)
            continue
        lines.append(heading)
        lines.extend(dishes[:MAX_PER_CATEGORY])

    if len(lines) == 1:
        return {}
    return {day: list(lines) for day in current_week_days()}


if __name__ == "__main__":
    # Debugging
    logging.basicConfig(format="%(asctime)s:%(levelname)s:%(name)s:%(message)s")
    print(parse_menu())
