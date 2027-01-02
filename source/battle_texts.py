"""Build 167: Right as Rain and the body slam have their own messages in battle again.

In data/prm/actmsg.gp2 messages with the same text share one place. That was so for 240 and 521, when somebody casts Right as
Rain, and for 287 and 524, when a mad moai, a mega moai or a darkonium slime throws itself at somebody. The game only uses 240
and 287. abilities.py wrote its texts for Reheal and Fource Break over the other two, and so over these as well.

They get the texts of the original game back, in a place of their own. 521 and 524 stay what abilities.py made of them. In
French the file gets a bit longer than 64 KB, which the game doesn't mind: its places are 32 bits wide."""
from euro152 import archive, nat, repack, pack

FILE = "data/prm/actmsg.gp2"
MESSAGES = {240: 521, 287: 524}     # Which one it shares its place with


def apply(source, clean, mod):
    rom, original = (mod.ndspy.rom.NintendoDSRom.fromFile(str(path)) for path in (source, clean))
    data, tables = rom.getFileByName(FILE), {}
    before = {name: nat(bytes(table)) for name, table in archive(original.getFileByName(FILE))[1]}
    for name, table in archive(data)[1]:
        texts = nat(bytes(table))
        for number, other in MESSAGES.items():
            if not texts[number] == texts[other] != before[name][number] == before[name][other]:
                raise ValueError(f"Messages {number} and {other} in {name} aren't what abilities.py makes of them")
            texts[number] = before[name][number]
        tables[name] = pack(texts)
        if nat(tables[name]) != texts:
            raise ValueError(name)
    rom.setFileByName(FILE, repack(data, tables))
    rom.saveToFile(str(source))
