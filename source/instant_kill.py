"""Build 168: the blue line of Pressure Pointer and Assassin's Stab also says how often they take an enemy down at once. It's the same
chance as Needle Shot's, 12.5% times the enemy's resistance to it, so it has the same words."""
import re

import descriptions

MOVES = 71, 78      # Pressure Pointer and Assassin's Stab
WORDS = {"en": "insta-kill", "fr": "mort instant.", "de": "Soforttod", "it": "morte", "es": "muerte"}
BLUE = re.compile(r"(?s)(.*\n) *(?:<PLTT=0>\.+)?<PLTT=7>(.+)<PLTT=15>")


def line(number, text, lang):
    """Centred like the others in descriptions.py. German, Italian and Spanish only have blue lines in their own games."""
    found = BLUE.fullmatch(text) if number in MOVES else None
    if not found:
        return text
    blue = f"<PLTT=7>{found[2]}<,> 13<%> {WORDS[lang]}<PLTT=15>"
    wide = descriptions.width(blue) - 1
    assert wide <= descriptions.WIDEST and "%" not in found[2], text
    room = descriptions.space(round(descriptions.MIDDLE - (wide - 1) / 2))
    return found[1] + descriptions.without_stops(number, room + blue)


def apply(source, mod):
    descriptions.write(source, mod, {lang: lambda number, text, lang=lang: line(number, text, lang) for lang in WORDS})
