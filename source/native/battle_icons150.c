/* Build 150: the effect icons of Build 149 again, and now the small cards take turns.
 *
 * - They have room for four at a time, or two next to a longer text, always on its left. All the
 *   cards show what went up, then what went down, then the special effects. Each turn takes one to
 *   three seconds, as chosen in Modifiers. A turn is only left out if nobody has anything for it, and
 *   there's another one like it if somebody has more. Static in Modifiers is Build 149's way.
 * - The big card has room for 14 or more, depending on the party. Only past that it takes turns too. */
#define BUILD150
#include "battle_icons149.c"
