/* Build 150: the effect icons of Build 149 again, and now the small cards take turns.
 *
 * - They have room for four at a time, or two next to a longer text, always on its left. If all of a
 *   card's icons fit, they stay. If not, it shows what went up, then what went down, then the special
 *   effects, and leaves out what it doesn't have. Each turn takes one to three seconds, as chosen in
 *   Modifiers, and the cards change at the same time. Static there is Build 149's way.
 * - With Together in Modifiers, all the cards show the same kind at the same time, and one that has
 *   nothing of it is empty. A turn is only left out if nobody has anything for it.
 * - The big card has room for 14 or more, depending on the party. Only past that it takes turns too. */
#define BUILD150
#include "battle_icons149.c"
