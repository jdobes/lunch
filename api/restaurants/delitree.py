# -*- coding: utf-8 -*-
from .utils import fetch_menicka, parse_menicka

NAME = "Delitree Bistro"
URL = "https://www.menicka.cz/8722-delitree-bistro.html"
RESTAURANT_ID = "8722"
GPS = (49.1904754, 16.6217356)


def parse_menu():
    menicka_html = fetch_menicka(RESTAURANT_ID)
    return parse_menicka(menicka_html)
