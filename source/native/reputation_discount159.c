/* The discount in the reputation shop, one for each rank. It sits behind Build 158's code in overlay 4, see
 * ../reputation_discount.py. */
typedef unsigned char u8;
typedef unsigned int u32;
#define FN(address, result, ...) ((result (*)(__VA_ARGS__))(address))
#define W(p, at) (*(u32 *)((u8 *)(p) + (at)))

/* The shop's own code and numbers, from ../history/vpc122.c */
#define DIVIDE FN(0x02175790, u32, u32, u32)
#define NUMBER FN(0x021758ec, char *, char *, u32)
#define DISCOUNT (*(u32 *)0x0217bfc0)
#define RANK (*(u32 *)0x0217bfc4)
#define TEXT(menu, id) FN(0x02156f04, u8 *, u8 *, u32)(menu, id)
enum {BRACKETS = 208};              /* Build 158's text to the right of the total */

/* Build 158's code for the total, then the percentage for each rank */
extern const struct { u8 *(*total)(u8 *, u32); u8 percent[12]; } words;

static char brackets[12];

/* What one of an item costs, rounded down */
static u32 price(u32 standard) {
    return DIVIDE(standard * (100 - words.percent[RANK - 1]), 100);
}
/* Build 158 makes room for the brackets if there's a discount and writes (-10%). Here they get the right number. */
static u8 *total(u8 *menu, u32 id) {
    DISCOUNT = words.percent[RANK - 1];
    u8 *window = words.total(menu, id), *text = DISCOUNT ? TEXT(menu, BRACKETS) : 0;
    if (text) {
        char *p = brackets;
        *p++ = '(', *p++ = '-';
        p = NUMBER(p, DISCOUNT);
        *p++ = '%', *p++ = ')', *p = 0;
        W(text, 0x20) = (u32)brackets;
    }
    return window;
}

__attribute__((section(".start"), used)) const u32 entries[2] = {(u32)price, (u32)total};
