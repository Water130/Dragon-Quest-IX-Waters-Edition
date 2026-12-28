"""Build 152. German, Italian and Spanish text used by the language-specific profiles."""
LANG=['de','it','es']
WORDS=['Ang.|Mag.|Heil.|Str.|Ges.|Gesch.|Charme|St.|LP|MP|Sch.|Treffer|Chance',
       'Att.|Mag.|Cura|For.|Agil.|Dest.|Fasc.|Liv.|PV|PM|danni|colpi|prob.',
       'Atq.|Mag.|Cura|Fue.|Agi.|Hab.|Enc.|Nv.|PV|PM|daño|golpes|prob.']
LABEL={
27:'99<%> der übrigen LP|99<%> dei PV rimasti|99<%> de los PV actuales',
28:'1.5 Sch. je Rest-MP|1.5 danni per PM residuo|1.5 por PM restante',
63:'Ang. <x>1.5 gg. Drachen|Att. <x>1.5 sui draghi|Atq. <x>1.5 a dragones',
64:'Ang. <x>1<,> Metall 1-2|Att. <x>1<,> metalli 1-2|Atq. <x>1<,> metal 1-2',
70:'Ang. <x>1.5 gg. Tiere|Att. <x>1.5 su bestie|Atq. <x>1.5 a bestias',
72:'Kritisch oder vorbei|Critico o manca|Crítico o fallo',
76:'Ang. <x>1.5 gg. Insekten|Att. <x>1.5 su insetti|Atq. <x>1.5 a insectos',
77:'Ang. <x>1.5 Gift/Lähmung|Att. <x>1.5 veleno/paral.|Atq. <x>1.5 veneno/parál.',
80:'Ang. <x>2 Schlaf/Wirrnis|Att. <x>2 sonno/confus.|Atq. <x>2 sueño/confus.',
86:'Ang. <x>1.25 gg. Humanoide|Att. <x>1.25 su umanoidi|Atq. <x>1.25 a humanoides',
93:'Ang. <x>1.5 gg. Untote|Att. <x>1.5 su non morti|Atq. <x>1.5 a no muertos',
97:'Ang. + 5-100 Sch. (St.)|Att. + 5-100 danni (Liv.)|Atq. + 5-100 daño (Nv.)',
98:'Ang. <x>1.5 gg. Maschinen|Att. <x>1.5 su macchine|Atq. <x>1.5 a máquinas',
105:'Ang. <x>1.5 Wassertiere|Att. <x>1.5 su acquatici|Atq. <x>1.5 a acuáticos',
110:'Ang. <x>1.5 gg. Pflanzen|Att. <x>1.5 su piante|Atq. <x>1.5 a plantas',
118:'Ang. <x>1.5 gg. Stoffe|Att. <x>1.5 su materiali|Atq. <x>1.5 a materiales',
121:'Ang. <x>0.8 + <x>0.1 je Ziel|Att. <x>0.8 + <x>0.1 a nemico|Atq. <x>0.8 + <x>0.1 por rival',
123:'Ang. <x>1.5 gg. Schleime|Att. <x>1.5 su slime|Atq. <x>1.5 a limos',
129:'Ang. <x>1.5 gg. Vögel|Att. <x>1.5 su volatili|Atq. <x>1.5 a aves',
130:'1 Sch.<,> 13<%> Soforttod|1 danno<,> 13<%> morte|1 daño<,> 13<%> muerte',
141:'Ang. <x>1.5 Elementare|Att. <x>1.5 elementali|Atq. <x>1.5 a elementales',
145:'Ang. <x>2-0.5 (1-7 Ziele)|Att. <x>2-0.5 (1-7 nemici)|Atq. <x>2-0.5 (1-7 rivales)',
148:'80<%> der übrigen LP|80<%> dei PV rimasti|80<%> de los PV actuales',
201:'Ang. <x>0.5+Gesch. <x>0.34 <x>2|Att. <x>0.5+Dest. <x>0.34 <x>2|Atq. <x>0.5+Hab. <x>0.34 <x>2',
804:'Ang./Charme <x>0.38 <x>6-8|Att./Fasc. <x>0.38 <x>6-8|Atq./Enc. <x>0.38 <x>6-8'}
LABEL[112]=LABEL[72];LABEL[126]=LABEL[64]
THEFT=['Stiehlt bis zu 2 Dinge. Diebe haben die 1.25-fache Chance.','Ruba fino a 2 oggetti. Probabilità <x>1.25 per i ladri.','Roba hasta 2 objetos. Probabilidad <x>1.25 para ladrones.']
SPELL=['Blitz|Blitzsalve|Blitzsturm|Sternenregen|Orkan|Feuersturm|Meteor|Smaragdwind|Brand|Flammenwand'.split('|'),
'Folgore|Superfolgore|Megafolgore|Pioggia astrale|Uragano|Inferno|Meteora|Vento sacro|Vampa|Supervampa'.split('|'),
'Centella|Multicentella|Megacentella|Lluvia astral|Huracán|Infierno|Meteoro|Viento sagrado|Llama|Multillama'.split('|')]
EXTRA=[
'Ein heiliger Blitz trifft einen Gegner.|Goldene Blitze treffen eine Gegnergruppe.|Göttliche Blitze treffen alle Gegner.|Meteore regnen auf alle Gegner nieder.|Ein mächtiger Wirbelsturm trifft alle Gegner.|Ein Feuersturm erfasst alle Gegner.|Ein gewaltiger Meteor trifft alle Gegner.|Ein heiliger Sturm trifft alle Gegner.|Flammen erfassen eine Gegnergruppe.|Eine Feuerwand trifft eine Gegnergruppe.'.split('|'),
'Una folgore sacra colpisce un nemico.|Folgori dorate investono un gruppo di nemici.|Folgori divine colpiscono tutti i nemici.|Una pioggia di meteore colpisce tutti i nemici.|Un uragano travolge tutti i nemici.|Avvolge tutti i nemici in un mare di fuoco.|Una meteora enorme colpisce tutti i nemici.|Un vento sacro investe tutti i nemici.|Brucia un gruppo di nemici con lingue di fuoco.|Un muro di fiamme investe un gruppo di nemici.'.split('|'),
'Una centella sagrada golpea a un enemigo.|Centellas de oro golpean a un grupo de enemigos.|Rayos divinos caen sobre todos los enemigos.|Llueven meteoros sobre todos los enemigos.|Un huracán arrasa a todos los enemigos.|Envuelve a todos los enemigos en llamas.|Un enorme meteoro golpea a todos los enemigos.|Un viento sagrado azota a todos los enemigos.|Quema a un grupo de enemigos desde el suelo.|Un muro de fuego abrasa a un grupo de enemigos.'.split('|')]
OVERRIDE={}
COMMON=['Beute','bottino','botín']
COMBAT=['Doppeldiebstahl!|Kampfkünstler\n<Cap><DEF_ART_TARGET> weicht aus und kontert!|<Cap><DEF_ART_TARGET> wird ebenfalls geheilt.',
'Doppio furto!|Lottatore\n<Cap><DEF_ART_TARGET> schiva e contrattacca!|Anche le ferite di <DEF_ART_TARGET> guariscono.',
'¡Robo doble!|Artes marciales\n<Cap><DEF_ART_TARGET> esquiva y contraataca.|También se curan las heridas de <DEF_ART_TARGET>.']
FIELD=[
'Alchemie|Speichern|Stelle aus Zutaten neue Dinge her.|Speichere dein Abenteuer an diesem Ort.|Möchtest du hier speichern?|Dein Abenteuer wird gespeichert.\nBitte nicht ausschalten und\ndie DS-Karte nicht entfernen!|Dein Abenteuer wurde gespeichert.|Im Mehrspielermodus kannst du hier nicht speichern.',
'Alchimia|Salva|Combina ingredienti per creare oggetti.|Salva la tua avventura in questo punto.|Vuoi salvare qui la tua avventura?|Salvataggio in corso.\nNon spegnere la console e\nnon estrarre la scheda DS!|Avventura salvata.|Qui non puoi salvare in modalità multigiocatore.',
'Alquimia|Guardar|Crea objetos combinando ingredientes.|Guarda la aventura en este lugar.|¿Quieres guardar aquí la aventura?|Guardando la aventura.\nNo apagues la consola ni\nextraigas la tarjeta DS.|Se ha guardado la aventura.|Aquí no puedes guardar en modo multijugador.']
JOBS=[
'<Cap><TARGET> - Zweitberuf<:> <str_4>.\nA<:> Hauptberuf. R + A<:> Zweitberuf.\nErneut R + A zum Ablegen.<PAD_WAIT><ADD>|Zweitberuf<:> <str_4>.\nA<:> Hauptberuf. R + A<:> Zweitberuf.<PAD_WAIT><ADD>|Soll <TARGET> den Zweitberuf <str_2> ergreifen<?><ADD>|Soll <TARGET> den Zweitberuf ablegen<?><ADD>|<Cap><TARGET> - Zweitberuf<:> <str_4>.\nEr erhält die Hälfte der EP und eigene Talentpunkte.<PAD_WAIT><ADD>|Zweitberuf abgelegt. Alle Stufen bleiben erhalten.<PAD_WAIT><ADD>|keiner',
'<Cap><TARGET> - Secondaria<:> <str_4>.\nA<:> primaria. R + A<:> secondaria.\nRipeti R + A per toglierla.<PAD_WAIT><ADD>|Secondaria<:> <str_4>.\nA<:> primaria. R + A<:> secondaria.<PAD_WAIT><ADD>|Vuoi dare a <TARGET> la vocazione secondaria <str_2><?><ADD>|Vuoi rimuovere la vocazione secondaria di <TARGET><?><ADD>|<Cap><TARGET> - Secondaria<:> <str_4>.\nOttiene metà dei PE e punti abilità propri.<PAD_WAIT><ADD>|Vocazione secondaria rimossa. I livelli restano invariati.<PAD_WAIT><ADD>|nessuna',
'<Cap><TARGET> - Secundaria<:> <str_4>.\nA<:> principal. R + A<:> secundaria.\nRepite R + A para quitarla.<PAD_WAIT><ADD>|Secundaria<:> <str_4>.\nA<:> principal. R + A<:> secundaria.<PAD_WAIT><ADD>|¿Quieres que <TARGET> tenga <str_2> como vocación secundaria?<ADD>|¿Quitar la vocación secundaria de <TARGET>?<ADD>|<Cap><TARGET> - Secundaria<:> <str_4>.\nGana la mitad de la experiencia y sus propios puntos de destreza.<PAD_WAIT><ADD>|Vocación secundaria eliminada. Conservas los niveles.<PAD_WAIT><ADD>|ninguna']
FAV=['Lieblingswaffe<:> ','Specialità<:> ','Especialidad<:> ']
BONUS=[('(+5<%> Schaden)','(+5<%> Angriffs- und Zauberschaden)'),('(+5<%> danni)','(+5<%> danni fisici e magici)'),('(+5<%> de daño)','(+5<%> de daño físico y mágico)')]
VOC=[
['Mutige Beschützer im Kampf|mit Schwert<,> Speer und Axt.|Schwert','Heilen ihre Gruppe und kämpfen|mit Speer<,> Hammer und Zauberstab.|Hammer','Meister der Angriffsmagie mit|Messer<,> Zauberstab und Kampfstab.|Zauberstab','Flink und stark mit Kampfstab<,>|Klauen und Fächer.|Kampfstab und Klauen','Stehlen flink und nutzen Messer<,>|Bumerang und Bogen.|Messer','Vielseitige Künstler mit Schwert<,>|Peitsche und Fächer.|Fächer','Teilen mit Klauen<,> Axt und|Hammer kräftig aus.|Axt','Nutzen Elemente und kämpfen mit|Schwert<,> Peitsche und Bogen.|Schwert und Peitsche','Schützen ihre Freunde mit Speer<,>|Axt und Hammer.|Speer','Heilung und Angriff mit Messer<,>|Zauberstab und Kampfstab.|Zauberstab','Glänzen mit Charme<,> Peitsche<,>|Fächer und Bumerang.|Bumerang','Jagen mit Klauen<,> Bumerang und|Bogen auch aus der Ferne.|Bogen'],
['Protegge i compagni con coraggio.|Usa spada<,> lancia e ascia.|Spada','Cura gli alleati e usa lancia<,>|bacchetta e martello.|Martello','Domina la magia offensiva. Usa|coltello<,> bacchetta e bastone.|Bacchetta','Agile e forte con bastone<,>|artigli e ventaglio.|Bastone e artigli','Ruba con destrezza. Usa coltello<,>|boomerang e arco.|Coltello','Artista versatile con spada<,>|frusta e ventaglio.|Ventaglio','Infligge danni ingenti con|artigli<,> ascia e martello.|Ascia','Sfrutta gli elementi e usa spada<,>|frusta e arco.|Spada e frusta','Difende il gruppo con lancia<,>|ascia e martello.|Lancia','Cura e attacca con la magia. Usa|coltello<,> bacchetta e bastone.|Bacchetta','Incanta con il fascino. Usa frusta<,>|ventaglio e boomerang.|Boomerang','Abile nella caccia con artigli<,>|boomerang e arco.|Arco'],
['Protege a sus aliados con valor.|Usa espada<,> lanza y hacha.|Espada','Cura al grupo y usa lanza<,>|varita y martillo.|Martillo','Domina la magia ofensiva. Usa|cuchillo<,> varita y báculo.|Varita','Combate con rapidez con báculo<,>|garras y abanico.|Báculo y garras','Roba con destreza. Usa cuchillo<,>|bumerán y arco.|Cuchillo','Artista versátil con espada<,>|látigo y abanico.|Abanico','Asesta golpes devastadores con|garras<,> hacha y martillo.|Hacha','Domina los elementos. Usa espada<,>|látigo y arco.|Espada y látigo','Defiende al grupo con lanza<,>|hacha y martillo.|Lanza','Cura y ataca con magia. Usa|cuchillo<,> varita y báculo.|Varita','Cautiva con su encanto. Usa|látigo<,> abanico y bumerán.|Bumerán','Caza con garras<,> bumerán y arco.|Destaca en ataques a distancia.|Arco']]

# Only mod-specific text. Original names and item titles come from the user's cartridge.
TREES=[
"Schwert|Speer|Messer|Zauberstab|Peitsche|Kampfstab|Klauen|Fächer|Axt|Hammer|Bumerang|Bogen|Schild|Faustkampf|Mut|Glauben|Zauberkunst|Fokus|Geschäftssinn|Geschmeidigkeit|Mumm|Energie|Tugend|Weisheit|Ausstrahlung|Wildnis",
"Spada|Lancia|Coltello|Bacchetta|Frusta|Bastone|Artigli|Ventaglio|Ascia|Martello|Boomerang|Arco|Scudo|Mani nude|Coraggio|Fede|Incanto|Concentrazione|Cupidigia|Flessibilità|Audacia|Forza|Virtù|Sapienza|Fascino|Natura",
"Espada|Lanza|Cuchillo|Varita|Látigo|Báculo|Garras|Abanico|Hacha|Martillo|Bumerán|Arco|Escudo|Manos vacías|Arrojo|Fe|Conjuhabilidad|Concentración|Adquisividad|Ligereza|Agallas|Fuerza|Virtud|Sabiduría|Carisma|Naturaleza"]
SHORT=[
"Hüter|Krieger|Priester|Zauberer|Kampf.|Dieb|Barde|Gladiat.|Schwertm.|Paladin|Weiser|Koryph.|Waldl.",
"Guard.|Guerr.|Sacerd.|Mago|Lott.|Ladro|Clown|Glad.|M. armi|Palad.|Saggio|Artista|Esplor.",
"Guía|Guerr.|Sacerd.|Mago|A. marc.|Ladrón|Juglar|Glad.|Arma.|Palad.|Sabio|Estrella|Guardab."]
NATIVE={
53:"Limit von 2600 Punkten. Verteile erst Punkte.|Limite di 2600 punti. Usa prima qualche punto.|Límite de 2600 puntos. Reparte antes algunos puntos.",
54:"Lege erst die betroffene Waffe oder den Schild ab.|Togli prima l<1>arma o lo scudo legato al talento.|Quita antes el arma o el escudo correspondiente.",
57:"Keine Punkte vorhanden.|Nessun punto da rendere.|No hay puntos que devolver.",
59:"Unverändert. Erneut versuchen.|Riprova. Nessuna modifica.|Sin cambios. Repite.",
60:"Links/Rechts<:> Wahl. B<:> Zurück.|Destra/Sinistra. B<:> Annulla.|Izq./Der. B<:> Cancelar.",
64:"L + A<:> Talent weg.|L + A<:> Azzera ramo.|L + A<:> Borrar rama.",
66:"Erstattete Punkte<:> #.|Punti recuperati<:> #.|Puntos recuperados<:> #.",
67:"Hauptberuf|Primaria|Principal",
68:"Zweitberuf|Secondaria|Secundaria",
70:"Beruf wechseln|Cambia classe|Cambiar clase",
72:"Talent löschen|Azzera ramo|Reiniciar rama",
77:"Was möchtest du tun<?>|Che cosa vuoi fare<?>|¿Qué quieres hacer?",
79:"Welchen Beruf ändern<?>|Quale vocazione vuoi cambiare<?>|¿Qué vocación quieres cambiar?",
143:"Ohne|No|-",
154:"<Cap><TARGET> - Zweit<:> |<Cap><TARGET> - Sec.<:> |<Cap><TARGET> - Sec.<:> ",
157:"<Cap><TARGET> - Haupt<:> @  |<Cap><TARGET> - Prim.<:> @  |<Cap><TARGET> - Princ.<:> @ ",
196:"Wer soll einen neuen Look bekommen<?><ADD>|Chi vuole cambiare aspetto<?><ADD>|¿Quién quiere cambiar de aspecto?<ADD>",
200:"<PAGE>Unpassende Ausrüstung ist wieder im Beutel.|<PAGE>Ho riposto gli oggetti non adatti nella borsa.|<PAGE>El equipo incompatible ha vuelto a la bolsa.",
202:" ist neu gestylt!| ha un nuovo look!| ya tiene otro aspecto.",
204:"Fertig! |Ecco! |¡Listo! ",
228:"Kampf.|Lott.|A. mar.",
229:"Gladiat.|Glad.|Glad.",
230:"Barde|Clown|Juglar",
231:"Kory.|Art.|Estr.",
234:"Mag.|M. A.|Arma.",
238:"<Cap><TARGET> - |<Cap><TARGET> - |<Cap><TARGET> - ",
239:" auf | a | a ",
251:"Original|Originale|Original",
252:"Aussehen der Ausrüstung ändern.|Cambia aspetto al tuo equip.|Cambia el aspecto del equipo.",
253:"Abbr.|Esci|Salir",
254:"Nicht aktiv|Non ammesso|No disponible",
255:"Helm aus|Elmo nascosto|Casco oculto",
256:"Look entfernen|Togli aspetto|Quitar aspecto",
257:"Alle weg|Togli|Quitar",
259:"Ok|Usa|Usar",
263:"Helm aus|Cela elmo|Sin casco",
266:"Helm an|Vedi elmo|Ver casco",
}
CAP=["Deine Berufsstufe ist zu niedrig.\nKein weiterer Punkt möglich.","Livello di vocazione troppo basso.\nNon puoi assegnare altri punti.","El nivel de tu vocación es bajo.\nNo puedes asignar más puntos."]
LEVEL=["\nSteigt von Stufe ","\nSale dal livello ","\nSube del nivel "]
GUEST=[
"Von weit her!|Erst mal Pause!|Ich suche Karten!|Was für ein Weg!|Bald fliege ich!|Ich schlafe gut!|Bald gehts los|Hier gibt es Gold!|Mein Weg führt bergauf.|Drachen kennen mich!",
"Vengo da lontano!|Una pausa!|Cerco mappe!|Che viaggio!|Un giorno volerò!|Qui dormo bene!|Parto domani!|Tesori sotterranei!|Oltre le vette!|I draghi mi conoscono!",
"¡Vengo de lejos!|¡Una pausa!|Busco mapas.|Buen viaje!|Un día volaré!|Duermo bien.|Parto al alba.|Tesoros ocultos!|Cruzo las montañas.|Los dragones me conocen!"]
REPORT=["Ruf|Besuche|Gasthof","Fama|Visite|Locanda","Fama|Visitas|Posada"]
M_LABELS=[
"Optionen|OK|Beute|Tempo|Kampf|EP|Aus|Gold|Objekte (%)|Immer|Objekte (#)|Kampftempo|Lauftempo|Texttempo|Normal|Schnell|Sofort|Schwere|Auto|Original|Schwer|Gegner|Normal|Ruhig|Aus|Symbole|Fest|Wechsel|Je Held|Zusammen|Lauftext|Aus|Langsam|Normal|Schnell",
"Opzioni|Conferma|Premi|Velocità|Battaglia|PE|No|Oro|Oggetti (%)|Sempre|Oggetti (#)|Battaglia|Cammino|Testo|Normale|Veloce|Subito|Difficoltà|Auto|Base|Alta|Incontri|Normali|Calmi|No|Icone|Fisse|Alternanza|Per eroe|Insieme|Scorrimento|No|Lento|Normale|Veloce",
"Ajustes|Aceptar|Premios|Rapidez|Combate|EXP|No|Oro|Objetos (%)|Siempre|Objetos (#)|Combate|Caminar|Texto|Normal|Rápido|Ya|Dificultad|Auto|Original|Alta|Encuentros|Normal|Calma|No|Iconos|Fijos|Alternancia|Por héroe|Todos|Desplazar|No|Lento|Normal|Rápido"]
M_HELP=["EP<,> Tempo und Schwierigkeit einstellen.","Modifica PE<,> velocità e difficoltà.","Ajusta EXP<,> velocidad y dificultad."]
M_TIPS=[
"EP pro Kampf|Gold pro Kampf|Beutechance|Objekte je Fund|Kampftempo|Lauftempo|Normales Texttempo.|Text erscheint schneller.|Text erscheint sofort.|Gegner ab vier Helden stärker.|Originalwerte der Gegner.|Gegner wie bei sechs Helden.|Monster verfolgen dich.|Keine Verfolgung.|Keine Kämpfe auf der Karte.|Feste Symbole<,> + bei Platzmangel.|Symbolwechsel alle|Nur bei Platzmangel wechseln.|Alle Helden zeigen dieselbe Effektart.|Namen auf SELECT kürzen.|Langsamer Lauftext auf SELECT.|Normales Tempo auf SELECT.|Schneller Lauftext auf SELECT.",
"PE a battaglia|Oro a battaglia|Probabilità oggetti|Oggetti per premio|Velocità battaglia|Passo|Testo normale.|Testo più veloce.|Testo istantaneo.|Nemici più forti da 4 eroi.|Statistiche originali dei nemici.|Nemici come con 6 eroi.|I mostri ti inseguono.|I mostri non ti inseguono.|Nessuno scontro sulla mappa.|Icone fisse<,> + se sono troppe.|Le icone cambiano ogni|Alterna solo se manca spazio.|Mostra lo stesso tipo per tutti.|Abbrevia i nomi in SELECT.|Scorrimento lento in SELECT.|Scorrimento normale in SELECT.|Scorrimento rapido in SELECT.",
"EXP por combate|Oro por combate|Probabilidad de botín|Objetos por premio|Ritmo de combate|Paso|Texto normal.|Texto rápido.|Texto instantáneo.|Rivales más fuertes desde 4 héroes.|Atributos originales de los rivales.|Rivales como para 6 héroes.|Los monstruos te persiguen.|Los monstruos no te persiguen.|Sin combates en el mapa.|Iconos fijos<,> + si no caben.|Los iconos cambian cada|Alterna si no caben los iconos.|El mismo tipo de efecto para todos.|Abrevia los nombres en SELECT.|Desplazamiento lento en SELECT.|Ritmo normal en SELECT.|Ritmo rápido en SELECT."]

FX_KEYS="Party|Enemies|Enemies 2|Atk|Def|Agi|Mgt|Mnd|Ten|Whipping Boy|Knight|Eerie Light|Twocus|Twocus Pocus|Paralysis|Alma Mater|Rotstopper|Fire Barrier|Ice Barrier|Sleep|Stun|Feel the Burn|Poison|Confusion|Evasion|MP Regen|HP Regen|Charm|Block|Vanish|Rough|Knight Watch|Curse|Fizzle|Dazzle|Reverse Cycle|Rough <1>n<1> Tumble|Holy Impregnable|Eerie|Rage|Frost Fource|Funereal Fource|Fire Fource|Gale Fource|Life Fource|Bounce|Forbearance|Flashdance|Spell Res.|Breath Res.| Up|0 MP"
FX=[
"Team|Gegner|Gegner 2|Ang|Abw|Ges|Mag|Hei|Mut|Schutz|Ritt.|Unheil|Doppel|Doppelzauber|Lähmung|Beistand|Wundschutz|Feuerschild|Eisschild|Traum|Taub|Kampfgeist|Gift|Wirrwarr|Flucht|MP plus|LP plus|Reiz|Block|Tarnen|Mut|Ritterschutz|Fluch|Stille|Blind|Umkehr|Standfest|Gottesschutz|Omen|Wut|Eiskraft|Dunkelkraft|Feuerkraft|Windkraft|Lebenskraft|Spiegel|Schutzwall|Tanz|Magiesch.|Atemschutz| +|0 MP",
"Gruppo|Nemici|Nemici 2|Att|Dif|Agi|Mag|Cur|Ten|Difesa|Scudo|Malocchio|Bis|Magia doppia|Paralisi|Tutela|Protezione|Scudo fuoco|Scudo gelo|Sonno|Stop|Furore|Veleno|Caos|Schiva|Rec. PM|Rec. PV|Fasc.|Parata|Forma|Salto|Scudo sacro|Malocchio|Muto|Buio|Riflesso|Acrobazia|Difesa divina|Ombra|Ira|Gelo|Ombra|Fuoco|Vento|Vita|Riflesso|Protezione|Danza|Res. mag.|Res. soffio| +|0 PM",
"Grupo|Rivales|Rivales 2|Atq|Def|Agi|Mag|Cur|Ten|Cobertura|Guard.|Mal de ojo|Doble|Magia doble|Parálisis|Amparo|Protección|Escudo fuego|Escudo hielo|Sueño|Paro|Furia|Veneno|Confusión|Esquiva|Rec. PM|Rec. PV|Enc.|Bloq.|Oculto|Salto|Guardia|Maldición|Mudez|Ciego|Inversión|Acrobacia|Defensa divina|Susto|Ira|Hielo|Oscuridad|Fuego|Viento|Vida|Rebote|Protección|Danza|Res. mag.|Res. aliento| +|0 PM"]
FX_SHORT="Fizz.|Dazz.|Rotst.|Whip.|Chm.|Spl.|Sil.|Blk.|Brth.|Flash.|MP Reg.|Forb.|Eva.|Holy I.|Frost F.|Fire F.|Gale F.|Life F.|Fun. F.|Rev. C.|Fire B.|Ice B."
ABBR=["Stil.|Blnd.|Sch.|Hut|Ch.|Mag.|Ruhe|Blk.|Atem|Tanz|MP +|Wall|Aus.|Segen|Eis|Feuer|Wind|Leben|Nacht|Umkehr|F.Sch.|E.Sch.",
"Muto|Buio|Prot.|Dif.|Fas.|Mag.|Muto|Par.|Sof.|Danza|PM +|Prot.|Sch.|Sacra|Gelo|Fuoco|Vento|Vita|Ombra|Rifl.|Fuoco|Gelo",
"Mudo|Ceg.|Prot.|Cub.|Enc.|Mag.|Mudo|Blq.|Al.|Danza|PM +|Prot.|Esq.|Divina|Hielo|Fuego|Viento|Vida|Sombra|Inv.|Fuego|Hielo"]
