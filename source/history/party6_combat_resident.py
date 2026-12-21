# Historical Water’s Edition patch source. See README.md in this directory.
"""Keep battle calculation additions out of the native menu overlay partition.

Overlay 0 ends at 02184220 (+128 BSS). 021842A0 is the *next* partition,
occupied by overlays 7..14 independently of overlay 0. Old v4-v12 builds
incorrectly placed these additions there. A skill menu (overlay 13) therefore
destroyed them while the field/battle overlay 0 remained loaded.

Pack only our authored ARM pieces into a 4 KiB permanent reservation below
the existing EXP renderer. The original source modules remain reproducible.
"""
from party6_arm_linker import Linker
import party6_enemy_balance as balance
import party6_enemy_stats as stats
import party6_calculation_identity as identity
import party6_fixed_scaling as scaling

BASE = 0x023D2000
SIZE = 0x1000
OLD_START = 0x021842A0
OLD_END = scaling.END
GUARD = b'P6-CALC-RESIDENT!'
MODULES = (balance, identity, stats, scaling)


def build():
    linker = Linker(BASE)
    authored = []
    final_patches = {}
    for module in MODULES:
        for at, code in module.compiled():
            linker.add(at, code, code=not (module is scaling and at == scaling.TABLE),
                       name=f'{module.__name__}:{at:x}')
            authored.append((at, code))
        for ov, at, new, old in module.patches():
            if (ov, at) in final_patches:
                assert final_patches[ov, at] == old
            final_patches[ov, at] = new
    linker.add(stats.CLONES, bytes(8 * 0x58), name='enemy base copies')
    authored.append((stats.CLONES, bytes(8 * 0x58)))
    payload = linker.link()
    assert len(payload) <= SIZE - len(GUARD)
    payload = payload.ljust(SIZE - len(GUARD), b'\0') + GUARD
    patches = [(ov, at, linker.patch(at, old), old)
               for (ov, at), old in final_patches.items()]
    return payload, patches, linker, authored
