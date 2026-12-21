# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v81. Final selections from the user's two workshop tabs.
Job IDs follow the EU engine, including 11 Luminary and 12 Ranger."""
# Three skill trees, other natural permissions, damage specialization(s).
CHOICES={
    1:((1,2,9),(10,),(1,)),
    2:((2,4,10),(),(10,)),
    3:((3,4,6),(5,),(4,)),
    4:((6,7,8),(9,10),(6,7)),
    5:((3,11,12),(7,),(3,)),
    6:((1,5,8),(3,11,12),(8,)),
    7:((7,9,10),(6,8),(9,)),
    8:((1,5,12),(3,4),(1,5)),
    9:((2,9,10),(1,),(2,)),
    10:((3,4,6),(10,),(4,)),
    11:((5,8,11),(3,12),(11,)),
    12:((7,11,12),(3,),(12,)),
}
# The Abbey panel uses three separately positioned lines per vocation.
TEXT={
'fr':{
 1:("Arbres<:> épée, lance, hache.","Peut aussi équiper une masse.","+5<%> de dégâts à l'épée."),
 2:("Arbres<:> lance, baguette, masse.","Soigne ses alliés en combat.","+5<%> de dégâts à la masse."),
 3:("Arbres<:> poignard, baguette, bâton.","Peut aussi équiper un fouet.","Baguette<:> +5<%> aux coups et sorts."),
 4:("Arbres<:> bâton, griffes, éventail.","Peut aussi équiper hache et masse.","+5<%> de dégâts au bâton et aux griffes."),
 5:("Arbres<:> poignard, boomerang, arc.","Peut aussi équiper des griffes.","+5<%> de dégâts au poignard."),
 6:("Arbres<:> épée, fouet, éventail.","En plus<:> poignard, boomerang, arc.","+5<%> de dégâts à l'éventail."),
 7:("Arbres<:> griffes, hache, masse.","En plus<:> bâton et éventail.","+5<%> de dégâts à la hache."),
 8:("Arbres<:> épée, fouet, arc.","En plus<:> poignard et baguette.","+5<%> de dégâts à l'épée et au fouet."),
 9:("Arbres<:> lance, hache, masse.","Peut aussi équiper une épée.","+5<%> de dégâts à la lance."),
 10:("Arbres<:> poignard, baguette, bâton.","Peut aussi équiper une masse.","Baguette<:> +5<%> aux coups et sorts."),
 11:("Arbres<:> fouet, éventail, boomerang.","En plus<:> poignard et arc.","+5<%> de dégâts au boomerang."),
 12:("Arbres<:> griffes, boomerang, arc.","Peut aussi équiper un poignard.","+5<%> de dégâts à l'arc.")},
'en':{
 1:("Trees<:> swords, spears, axes.","Can also equip hammers.","+5<%> sword damage."),
 2:("Trees<:> spears, wands, hammers.","Heals allies in battle.","+5<%> hammer damage."),
 3:("Trees<:> knives, wands, staves.","Can also equip whips.","Wand<:> +5<%> attack and spell damage."),
 4:("Trees<:> staves, claws, fans.","Can also equip axes and hammers.","+5<%> staff and claw damage."),
 5:("Trees<:> knives, boomerangs, bows.","Can also equip claws.","+5<%> knife damage."),
 6:("Trees<:> swords, whips, fans.","Also<:> knives, boomerangs, bows.","+5<%> fan damage."),
 7:("Trees<:> claws, axes, hammers.","Can also equip staves and fans.","+5<%> axe damage."),
 8:("Trees<:> swords, whips, bows.","Can also equip knives and wands.","+5<%> sword and whip damage."),
 9:("Trees<:> spears, axes, hammers.","Can also equip swords.","+5<%> spear damage."),
 10:("Trees<:> knives, wands, staves.","Can also equip hammers.","Wand<:> +5<%> attack and spell damage."),
 11:("Trees<:> whips, fans, boomerangs.","Can also equip knives and bows.","+5<%> boomerang damage."),
 12:("Trees<:> claws, boomerangs, bows.","Can also equip knives.","+5<%> bow damage.")}
}
