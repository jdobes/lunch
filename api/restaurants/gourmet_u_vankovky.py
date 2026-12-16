# -*- coding: utf-8 -*-
from .utils import fetch_menicka, parse_menicka

NAME = "Gourmet u Vaňkovky"
URL = "https://www.menicka.cz/7220-gourmet-u-vankovky.html"
RESTAURANT_ID = "7220"
GPS = (49.1878214, 16.6137902)


def parse_menu():
    menicka_html = fetch_menicka(RESTAURANT_ID)
    return parse_menicka(menicka_html)
