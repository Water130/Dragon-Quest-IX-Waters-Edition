# Historical Water’s Edition patch source. See README.md in this directory.
"""EU job order. Each panel keeps its vanilla name and two lines of flavour.
The final two lines name the +5% affinity, independently of equipment permission."""
import build_v80 as old

TEXT={
  "fr": [
    [
      "Ces vaillants protecteurs manient l'épée, la lance et la hache.",
      "Arme de prédilection<:> Épée",
      "(+5<%> de dégâts infligés)"
    ],
    [
      "Magiciens spécialisés en soins, ils manient lance, baguette et masse.",
      "Arme de prédilection<:> Masse",
      "(+5<%> de dégâts infligés)"
    ],
    [
      "Mages de combat redoutés, ils manient baguette, poignard et bâton.",
      "Arme de prédilection<:> Baguette",
      "(+5<%> dégâts des coups et sorts offensifs)"
    ],
    [
      "Maîtres de la tension, ils se battent au bâton, à la griffe et à l'éventail.",
      "Armes de prédilection<:> Bâton et griffes",
      "(+5<%> de dégâts infligés)"
    ],
    [
      "Habiles à flairer les trésors, ils manient poignard, boomerang et arc.",
      "Arme de prédilection<:> Poignard",
      "(+5<%> de dégâts infligés)"
    ],
    [
      "Ces amuseurs manient l'épée, le fouet et l'éventail pour aider leurs alliés.",
      "Arme de prédilection<:> Éventail",
      "(+5<%> de dégâts infligés)"
    ],
    [
      "Ils font pleuvoir les coups à l'aide de griffes, de haches et de masses.",
      "Arme de prédilection<:> Hache",
      "(+5<%> de dégâts infligés)"
    ],
    [
      "Adeptes de la Puissance, ils manient l'épée, le fouet et l'arc.",
      "Armes de prédilection<:> Épée et fouet",
      "(+5<%> de dégâts infligés)"
    ],
    [
      "Ces chevaliers défendent les faibles à la lance, à la hache et à la masse.",
      "Arme de prédilection<:> Lance",
      "(+5<%> de dégâts infligés)"
    ],
    [
      "Adeptes des arts sacrés, ils manient le poignard, la baguette et le bâton.",
      "Arme de prédilection<:> Baguette",
      "(+5<%> dégâts des coups et sorts offensifs)"
    ],
    [
      "Ces artistes manient avec grâce le fouet, l'éventail et le boomerang.",
      "Arme de prédilection<:> Boomerang",
      "(+5<%> de dégâts infligés)"
    ],
    [
      "En communion avec la nature, ils manient griffes, boomerang et arc.",
      "Arme de prédilection<:> Arc",
      "(+5<%> de dégâts infligés)"
    ]
  ],
  "en": [
    [
      "Courageous fighters who guard their allies with swords, spears and axes.",
      "Favoured weapon<:> Swords",
      "(+5<%> damage dealt)"
    ],
    [
      "Masters of healing magic who wield spears, wands and hammers.",
      "Favoured weapon<:> Hammers",
      "(+5<%> damage dealt)"
    ],
    [
      "Feared masters of offensive magic who wield wands, knives and staves.",
      "Favoured weapon<:> Wands",
      "(+5<%> attack and offensive spell damage)"
    ],
    [
      "Masters of tension who fight with staves, claws and fans.",
      "Favoured weapons<:> Staves and claws",
      "(+5<%> damage dealt)"
    ],
    [
      "Treasure hunters who fight with knives, boomerangs and bows.",
      "Favoured weapon<:> Knives",
      "(+5<%> damage dealt)"
    ],
    [
      "Entertainers who inspire allies and fight with swords, whips and fans.",
      "Favoured weapon<:> Fans",
      "(+5<%> damage dealt)"
    ],
    [
      "Fierce fighters who rain down blows with claws, axes and hammers.",
      "Favoured weapon<:> Axes",
      "(+5<%> damage dealt)"
    ],
    [
      "Masters of the Fource who wield swords, whips and bows.",
      "Favoured weapons<:> Swords and whips",
      "(+5<%> damage dealt)"
    ],
    [
      "Noble knights who defend the weak with spears, axes and hammers.",
      "Favoured weapon<:> Spears",
      "(+5<%> damage dealt)"
    ],
    [
      "Mystics who combine sacred skills with knives, wands and staves.",
      "Favoured weapon<:> Wands",
      "(+5<%> attack and offensive spell damage)"
    ],
    [
      "Singers and dancers who fight with whips, fans and boomerangs.",
      "Favoured weapon<:> Boomerangs",
      "(+5<%> damage dealt)"
    ],
    [
      "Wild warriors who draw on nature and wield claws, boomerangs and bows.",
      "Favoured weapon<:> Bows",
      "(+5<%> damage dealt)"
    ]
  ]
}

def panel(gp):
    table={}
    for lang,rows in TEXT.items():
        assert len(rows)==12
        table[lang]={}
        for v,(body,weapon,bonus) in enumerate(rows,1):
            # The game joins the records with a space then wraps at 220px.
            # Encode the initial É separately to avoid escaping the accent tag.
            i=body.index(' ',len(body)//3)
            table[lang][v]=(body[:i],body[i+1:],'\\n'+weapon+'\\n'+bonus)
    saved=old.TEXT
    encode=old.encode
    try:
        old.encode=lambda s:encode(s.replace("É","~")).replace(b"~",b"<'E>")
        old.TEXT=table
        return old.panel(gp)
    finally:
        old.TEXT=saved
        old.encode=encode
