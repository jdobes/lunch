# -*- coding: utf-8 -*-
from datetime import date
import logging
import re

from .utils import fetch_html

NAME = "Grand Kitchen Vlněná"
URL = "https://grandkitchenvlnena.cz/menu/"
GPS = (49.1891977, 16.6165579)

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def parse_menu():
    html = fetch_html(URL)
    result = {}
    if not html:
        return result
    lunch = html.find(id="poledni-menu")
    if not lunch:
        logger.warning("Could not find Grand Kitchen lunch menu section")
        return result

    today = date.today()
    for day_section in lunch.find_all("section", {"class": "menu-section"}):
        heading = day_section.find("h2")
        day_match = re.search(r"(\d{1,2})\.\s*(\d{1,2})\.", heading.text if heading else "")
        if not day_match:
            continue
        current_date = date(today.year, int(day_match.group(2)), int(day_match.group(1)))
        # Headings carry no year, so a far-past date is next year's (new year's eve rollover)
        if (current_date - today).days < -180:
            current_date = current_date.replace(year=today.year + 1)
        for menu_item in day_section.find_all("li", {"class": "menu-item"}):
            name = menu_item.find("h3")
            price = menu_item.find("span", {"class": "menu-price"})
            if name:
                line = name.text.strip()
                if price:
                    line += " %s" % price.text.strip()
                result.setdefault(current_date, []).append(line)

    return result


if __name__ == "__main__":
    # Debugging
    logging.basicConfig(format="%(asctime)s:%(levelname)s:%(name)s:%(message)s")
    print(parse_menu())
