# -*- coding: utf-8 -*-
from .utils import fetch_menicka, parse_menicka

NAME = "Potrefená husa Vaňkovka"
URL = "https://www.menicka.cz/2620-potrefena-husa-vankovka.html"
RESTAURANT_ID = "2620"
GPS = (49.1875258, 16.6154447)


def parse_menu():
    menicka_html = fetch_menicka(RESTAURANT_ID)
    return parse_menicka(menicka_html)
