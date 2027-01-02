"""Build 162: a page for alchemy in the Modifiers menu. Ingredients sets how many items a twinkly spot gives, 1x to 8x,
and All Recipes lets the Krak Pot use every recipe, also those that nobody has found yet.

The code and the English and French text are in modifiers147.c, and modifiers.py connects them. This has the other
languages: the page's title, each row with its choices, then a description for every choice.

Build 165 has a third row, which turns off the markers at bookshelves with a new recipe, see quest_bubbles.py."""
from euro152 import col
import vocation_rules

TEXT = {
    "de": ("Alchemie|Zutaten|1x|2x|4x|8x|Alle Rezepte|Aus|An",
           "Funkelnde Stellen geben wie sonst einen Gegenstand.|Funkelnde Stellen geben zwei Gegenstände.|"
           "Funkelnde Stellen geben vier Gegenstände.|Funkelnde Stellen geben acht Gegenstände.|"
           "Du kannst nur Rezepte benutzen, die du kennst.|Du kannst alle Rezepte benutzen, auch unbekannte."),
    "it": ("Alchimia|Ingredienti|1x|2x|4x|8x|Ricette: tutte|No|Sì",
           "I punti brillanti danno un oggetto, come al solito.|I punti brillanti danno due oggetti.|"
           "I punti brillanti danno quattro oggetti.|I punti brillanti danno otto oggetti.|"
           "Puoi usare solo le ricette che conosci.|Puoi usare tutte le ricette, anche quelle che non conosci."),
    "es": ("Alquimia|Ingredientes|1x|2x|4x|8x|Recetas: todas|No|Sí",
           "Los puntos brillantes dan un objeto, como siempre.|Los puntos brillantes dan dos objetos.|"
           "Los puntos brillantes dan cuatro objetos.|Los puntos brillantes dan ocho objetos.|"
           "Solo puedes usar las recetas que conoces.|Puedes usar todas las recetas, aunque no las conozcas."),
}
BOOKSHELVES = {
    "de": ("Symbole|An|Aus", "Bücherregale mit einem neuen Rezept haben ein Symbol.|Bücherregale haben keine Symbole."),
    "it": ("Simboli|Sì|No", "Gli scaffali con una ricetta nuova hanno un simbolo.|Gli scaffali non hanno simboli."),
    "es": ("Símbolos|Sí|No", "Las estanterías con una receta nueva tienen un símbolo.|Las estanterías no tienen símbolos."),
}


def translator(others, language, number):
    """`others` does the rest of the menu. The English list is the last thing in its part, so there's room. It has the texts
    of the Carry Over page too, see vocation_rules.py."""
    def translate(part):
        part = others(part)
        at = part.find(b"Alchemy\0Ingredients\0")
        if at < 0 or language not in TEXT:
            return part
        rows, tips = TEXT[language]
        if number > 169:    # The menu of modifiers170.c
            rows, tips = ("|".join(both) for both in zip(TEXT[language], BOOKSHELVES[language]))
        old, new = part[at:].rstrip(b"\0") + b"\0", col("|".join((rows, tips, *vocation_rules.TEXT[language])).split("|"))
        assert old.count(b"\0") == new.count(b"\0")
        return part[:at] + new
    return translate
