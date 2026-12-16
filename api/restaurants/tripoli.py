# -*- coding: utf-8 -*-
from .utils import fetch_menicka, parse_menicka

NAME = "Tripoli restaurant"
URL = "https://www.menicka.cz/3206-tripoli-restaurant.html"
RESTAURANT_ID = "3206"
GPS = (49.186693, 16.6154423)


def parse_menu():
    menicka_html = fetch_menicka(RESTAURANT_ID)
    return parse_menicka(menicka_html)
