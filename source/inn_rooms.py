"""Build 177: Attributes, Equip and Transmog open again in the inn's rooms behind the lobby.

The game has six ways to divide the memory for a place, and the list of maps says which one each map uses. The person on those
three screens is loaded into the first part. In these twenty rooms that part is the smallest. The base game only has 52 bytes
left there on Equip, so it became too small when two_weapons.py made the shield's block as large as a weapon's. Now it's
12 KB larger, which leaves at least 8 KB. It comes from the extra memory, like the other parts."""
import struct

AT, PART, SIZE, MORE = 0x021D68A4, 0, 0x2B800, 0x3000


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    ovs = rom.loadArm9Overlays()
    field = bytearray(ovs[17].data)
    mod._patch_buf142(field, ovs[17].ramAddress, AT, struct.pack("<2I", PART, SIZE), struct.pack("<2I", PART, SIZE + MORE), "inn rooms")
    ovs[17].data = bytes(field)
    rom.files[ovs[17].fileID] = ovs[17].save(compress=ovs[17].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))
