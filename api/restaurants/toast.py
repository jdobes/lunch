# -*- coding: utf-8 -*-
import logging

from .utils import current_week_days, fetch_html

NAME = "Toast"
URL = "https://toast-brno.cz/menu"
GPS = (49.1893893, 16.6164665)

STATIC_MENU_NOTE = "Stálá nabídka (restaurace nemá denní menu)"

# Section ids on the page that are not lunch food.
SKIPPED_SECTIONS = {"Matcha", "Breakfast", "Brunch", "Hot-drinks", "Cold-drinks", "Wines"}

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def parse_menu():
    html = fetch_html(URL)
    if not html:
        return {}

    lines = [STATIC_MENU_NOTE]
    for section in html.select("section.menufood_list_wrap"):
        if section.get("id") in SKIPPED_SECTIONS:
            continue
        title = section.select_one(".u-content-wrapper > .u-text")
        section_lines = []
        for item in section.select("div.menufood_col_item"):
            name = item.select_one(".menufood_item_text .u-text")
            if not name:
                continue
            line = name.get_text(" ", strip=True)
            description = item.select_one("p.menufood_item_para")
            if description and description.get_text(strip=True):
                line += " - " + description.get_text(" ", strip=True)
            price = item.select_one(".menufood_item_price h1")
            if price:
                line += " %s Kč" % price.get_text(strip=True)
            section_lines.append(line)
        if section_lines:
            lines.append("")
            lines.append(title.get_text(" ", strip=True) if title else section.get("id", ""))
            lines.extend(section_lines)

    if len(lines) == 1:
        logger.warning("No menu items found on %s", URL)
        return {}
    return {day: list(lines) for day in current_week_days()}


if __name__ == "__main__":
    logging.basicConfig(format="%(asctime)s:%(levelname)s:%(name)s:%(message)s")
    print(parse_menu())
