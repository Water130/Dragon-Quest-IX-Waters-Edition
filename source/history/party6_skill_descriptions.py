# Historical Water’s Edition patch source. See README.md in this directory.
"""Inject accurate scaling stat & damage/healing rates into every spell and
ability description in data/prm/actexp.gp2 (both French and English).

Uses ONLY verified DQ9 font glyphs (alphanumeric, space, +, -, ., !, <,>, <x>,
<1>, accented <'e>/<`e>/<^e>/<`a>/<^u>/<^i>/<^a>/<,c>/<oe>/etc.) so every
description renders crisply on both battle and field menus without clipping
or missing characters.

Sources of truth:
  1. Endgame Balance V3 active formulas (party6_endgame_balance.ROWS +
     Juggling 804 + Wolf Whistle 128).
  2. Native DQ9 formulas audited in analysis/scaling/catalog.json.
"""
import json
import pathlib
import re
import struct
import sys
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.append(str(ROOT / "vendor"))

import extract_skill_text as est
import party6_endgame_balance as eb

SELECTOR_LABELS = {
    "deftness": ("Adr", "Deft"),
    "deftness_half_might": ("Adr+PMag", "Deft+MMig"),
    "charm_might": ("Charme+PMag", "Charm+MMig"),
    "charm_deftness": ("Charme+Adr", "Charm+Deft"),
    "strength_half_agility": ("Force+Agi", "Str+Agi"),
    "strength_half_agility_deftness": ("For+Agi+Adr", "Str+Agi+Def"),
    "strength_might": ("Force+PMag", "Str+MMig"),
    "mending": ("PSoin", "MMend"),
    "might": ("PMag", "MMig"),
    "charm": ("Charme", "Charm"),
}

CATEGORY_STAT_LABELS = {
    "Puissance magique": ("PMag", "MMig"),
    "Puissance curative": ("PSoin", "MMend"),
    "Force + Puissance magique": ("Force+PMag", "Str+MMig"),
    "Force": ("Force", "Str"),
    "Adresse + Puissance magique": ("Adr+PMag", "Deft+MMig"),
    "Niveau": ("Niv", "Lv"),
    "Force + Adresse": ("Force+Adr", "Str+Deft"),
    "Charme + Puissance magique": ("Charme+PMag", "Charm+MMig"),
    "Adresse + attaque": ("Adr+Atq", "Deft+Atk"),
    "Charme": ("Charme", "Charm"),
    "Charme + Adresse": ("Charme+Adr", "Charm+Deft"),
}

FAMILY_EN = {
    "les dragons": "dragons",
    "les bêtes": "beasts",
    "les morts-vivants": "undead",
    "les démons": "demons",
    "les machines": "machines",
    "les gluants": "slimes",
    "les insectes": "bugs",
    "les plantes": "plants",
    "les oiseaux": "birds",
    "les aquatiques": "aquatics",
    "les élémentaires": "elementals",
    "la famille élémentaire": "elementals",
    "les humanoïdes": "humanoids",
    "les matériaux": "material",
    "les matières": "material",
    "les métaux": "metals",
}

FAMILY_FR = {
    "les dragons": "dragons",
    "les bêtes": "b<^e>tes",
    "les morts-vivants": "morts-viv.",
    "les démons": "d<'e>mons",
    "les machines": "machines",
    "les gluants": "gluants",
    "les insectes": "insectes",
    "les plantes": "plantes",
    "les oiseaux": "oiseaux",
    "les aquatiques": "aquat.",
    "les élémentaires": "<'e>l<'e>m.",
    "la famille élémentaire": "<'e>l<'e>m.",
    "les humanoïdes": "humano.",
    "les matériaux": "mat<'e>r.",
    "les matières": "mat<'e>r.",
    "les métaux": "m<'e>taux",
}

# Verified DQ9 ASCII punctuation allowed outside <...> tags
ALLOWED_RAW_PUNCT = set(" !+-.")


def encode_dq9_text(text: str) -> str:
    """Convert UTF-8 accented characters/symbols to verified DQ9 escape tags."""
    rep = [
        ("×", "<x>"),
        (",", "<,>"),
        ("’", "<1>"),
        ("'", "<1>"),
        ("É", "<'E>"),
        ("È", "<`E>"),
        ("é", "<'e>"),
        ("è", "<`e>"),
        ("ê", "<^e>"),
        ("ë", "<:e>"),
        ("à", "<`a>"),
        ("â", "<^a>"),
        ("î", "<^i>"),
        ("ï", "<:i>"),
        ("ô", "<^o>"),
        ("ù", "<`u>"),
        ("û", "<^u>"),
        ("ç", "<,c>"),
        ("œ", "<oe>"),
        ("!", "<!>"),
    ]
    out = text
    for k, v in rep:
        out = out.replace(k, v)
    return out


def visible_len(s: str) -> int:
    # Control tags like <PLTT=13> have zero width; glyph tags like <'e> or <x> have width 1.
    no_ctrl = re.sub(r"<PLTT=[^>]+>", "", s)
    return len(re.sub(r"<[^>]+>", "X", no_ctrl))


def format_decimal(s: str) -> str:
    return s.replace(",", ".")


def build_tags_for_action(aid: int, row: dict | None) -> tuple[str, str] | None:
    """Return (tag_fr, tag_en) using verified DQ9 tokens, or None if pure utility."""
    # 1. Endgame Balance V3 special overrides
    if aid == 804:  # Roi de la jongle / Have a Ball (0.3 * 1.25 = 0.375/hit x 6-8)
        return ("Charme+Adr <x>0.38 <x>6-8", "Charm+Deft <x>0.38 <x>6-8")
    if aid == 201:  # Gare au garou / Wolf Whistle (Atk*0.5 + Deft*0.34375 x 2)
        return ("Atq <x>0.5+Adr <x>0.34 <x>2", "Atk <x>0.5+Deft <x>0.34 <x>2")
    if aid == 127:  # Lancer ultime / Gigathrow: (125 + 2*Lv) + (0..440 from Deft) = 127..763
        return ("Niv+Adr 127-763", "Lv+Deft 127-763")
    if aid == 477:  # Autographe / Autograph: min(150, 30+2*Lv) + (0..380 from Charm) = 32..530
        return ("Niv+Charme 32-530", "Lv+Charm 32-530")
    if aid == 99:   # Scratch / Flailing Nails: 4 hits x 0.1..0.5
        return ("Atq <x>0.1-0.5 <x>4", "Atk <x>0.1-0.5 <x>4")
    if aid == 145:  # Prodige lunaire / Moonlight: 4*D/(foes+1) -> x0.5..x2.0
        return ("Atq <x>0.5-2.0", "Atk <x>0.5-2.0")
    if aid == 77:   # Coupe franche / Victimiser: x1.5 vs poison/para
        return ("Atq <x>1.5 si pois<,>para", "Atk <x>1.5 vs pois<,>para")
    if aid == 80:   # Persécutter / Persecutter: x2 vs sleep/confuse
        return ("Atq <x>2 si dort<,>conf", "Atk <x>2 vs sleep<,>conf")
    if aid in eb.BY_ID:
        _, sel, lo, hi, base, peak, _, mode = eb.BY_ID[aid]
        s_fr, s_en = SELECTOR_LABELS[sel]
        return (f"{s_fr} {base}-{peak}", f"{s_en} {base}-{peak}")

    if row is None:
        return None

    cat = row["category"]
    formula = row["formula"]

    if cat in ("Effet fixe / utilitaire", "Passif"):
        return None

    # 2. Success-rate scaling (status / instant death spells)
    if cat == "Puissance magique — réussite":
        return ("Taux PMag", "Rate MMig")
    if cat == "Puissance curative — réussite":
        return ("Taux PSoin", "Rate MMend")

    # 3. Target HP / MP spent / Fixed amount
    if cat == "PM engagés":
        m = re.search(r"([0-9,]+)\s*×\s*les PM", formula)
        mult = format_decimal(m.group(1)) if m else "1.5"
        return (f"PM <x>{mult}", f"MP <x>{mult}")
    if cat == "PV de la cible":
        m = re.search(r"(\d+)\s*%", formula)
        if m:
            return (f"{m.group(1)} pct PV cible", f"{m.group(1)} pct Target HP")
        return ("PV cible", "Target HP")
    if cat == "Montant fixe":
        m = re.search(r"(?:Base fixe\s*:|B\s*=)\s*(\d+)", formula)
        if m:
            return (f"Fixe {m.group(1)}", f"Fixed {m.group(1)}")
        return ("Fixe", "Fixed")

    # 4. Physical attack (Atq / Atk + multiplier + hits + family bonus)
    if cat == "Attaque physique":
        # Check hits ("2 impacts", "3 à 4 impacts", "4 impacts", etc.)
        m_hits = re.search(r"(\d+)\s*à\s*(\d+)\s*impacts?", formula)
        m_hits1 = re.search(r"(\d+)\s*impacts?", formula)
        hits_fr = hits_en = ""
        if m_hits:
            hits_fr = f" <x>{m_hits.group(1)}-{m_hits.group(2)}"
            hits_en = f" <x>{m_hits.group(1)}-{m_hits.group(2)}"
        elif m_hits1 and int(m_hits1.group(1)) > 1:
            hits_fr = f" <x>{m_hits1.group(1)}"
            hits_en = f" <x>{m_hits1.group(1)}"

        # Check family bonus: "D × 1,5 contre les dragons"
        m_fam = re.search(r"D\s*×\s*([0-9,]+)\s*contre\s+([^;.\n]+)", formula)
        if m_fam:
            mult = format_decimal(m_fam.group(1))
            fam_raw = m_fam.group(2).strip().lower()
            ff = FAMILY_FR[fam_raw]
            fe = FAMILY_EN[fam_raw]
            return (f"Atq <x>{mult} vs {ff}", f"Atk <x>{mult} vs {fe}")

        if "contre les métaux" in formula:
            return ("Atq <x>1.0 1-2 vs m<'e>taux", "Atk <x>1.0 1-2 vs metals")

        # Check true all-or-nothing critical moves ("tout ou rien" only, NOT "critiques interdits")
        if "tout ou rien" in formula:
            return ("Atq crit", "Atk crit")

        # Check multiplier "D × 1,25" or "× 1,2"
        m_mult = re.search(r"D\s*×\s*([0-9,]+)", formula)
        if not m_mult:
            m_mult = re.search(r"×\s*([0-9,]+)", formula)
        if m_mult:
            mult = format_decimal(m_mult.group(1))
            return (f"Atq <x>{mult}{hits_fr}", f"Atk <x>{mult}{hits_en}")

        if hits_fr:
            return (f"Atq <x>1.0{hits_fr}", f"Atk <x>1.0{hits_en}")
        return ("Atq <x>1.0", "Atk <x>1.0")

    # 5. Stat-scaled range formula:
    #    Form A: "B = low + partie entière((high − low) × ...)"
    #    Form B (Mod v6): "B = low + partie entière(delta × ...)" -> high = low + delta
    s_fr, s_en = CATEGORY_STAT_LABELS.get(cat, (cat[:8], cat[:8]))
    m_rng = re.search(r"B\s*=\s*(\d+)\s*\+\s*partie enti[èe]re\(\((\d+)\s*[−-]\s*\d+\)", formula)
    if m_rng:
        lo, hi = m_rng.group(1), m_rng.group(2)
        return (f"{s_fr} {lo}-{hi}", f"{s_en} {lo}-{hi}")
    m_delta = re.search(r"B\s*=\s*(\d+)\s*\+\s*partie enti[èe]re\((\d+)\s*×", formula)
    if m_delta:
        lo = int(m_delta.group(1))
        hi = lo + int(m_delta.group(2))
        return (f"{s_fr} {lo}-{hi}", f"{s_en} {lo}-{hi}")
    raise AssertionError(f"Unparsed formula for aid={aid} ({cat}): {formula}")


def append_tag(base_text: str, tag: str, max_vis: int = 84) -> str:
    """Append scaling/rate tag in golden yellow (<PLTT=13>...<PLTT=15>) cleanly."""
    base = base_text.strip()
    if not base or base == "DUMMY":
        return base_text
    yellow_tag = f"<PLTT=7>{tag}<PLTT=15>"
    sep = " " if base.endswith((".", "<!>", "!")) else ". "
    combined = f"{base}{sep}{yellow_tag}"
    if visible_len(combined) <= max_vis:
        return combined

    # Trim flavor text cleanly at a word boundary (without splitting <...> tags)
    budget = max_vis - visible_len(tag) - 2  # for ". "
    tokens = re.findall(r"<[^>]+>|.", base)
    if budget < 18:
        return f"{''.join(tokens[:18]).rstrip(' .')}. {yellow_tag}"
    # Truncate at last space within budget
    vis = 0
    cut = 0
    last_space = 0
    for idx, tok in enumerate(tokens):
        vis += 1
        if tok == " ":
            last_space = idx
        if vis <= budget:
            cut = idx + 1
        else:
            break
    if last_space >= 12:
        cut = last_space
    trimmed = "".join(tokens[:cut]).rstrip(" .<,>")
    # Remove dangling French/English prepositions at end
    for tail in (" de", " d<1>", " du", " des", " <`a>", " au", " aux", " en", " et", " un", " une", " le", " la", " les", " sur", " par", " pour", " avec", " of", " to", " a", " an", " the", " on", " in", " by", " for", " with", " and"):
        if trimmed.endswith(tail):
            trimmed = trimmed[: -len(tail)].rstrip(" .")
            break
    return f"{trimmed}. {yellow_tag}"


def pack_nat(entries: dict[str, str]) -> bytes:
    """Pack a {id_str: text} dictionary into DQ9's native .nat format."""
    items = sorted(((int(k), v) for k, v in entries.items()), key=lambda x: x[0])
    n = len(items)
    strings = bytearray()
    offsets = []
    # Deduplicate identical strings (e.g. empty strings) cleanly
    seen = {}
    for k, text in items:
        raw = text.encode("utf-8") + b"\x00"
        if raw in seen:
            off = seen[raw]
        else:
            off = len(strings)
            seen[raw] = off
            strings.extend(raw)
        offsets.append((k, off))
    # Pad string block to 4 bytes
    while len(strings) % 4 != 0:
        strings.append(0)
    header = (n & 4095) | (len(strings) << 12)
    out = bytearray(struct.pack("<I", header))
    for k, off in offsets:
        out.extend(struct.pack("<II", k, off))
    out.extend(strings)
    return bytes(out)


def repack_actexp_gp2(orig_gp2: bytes, replacements: dict[str, bytes]) -> bytes:
    """Repack actexp.gp2 replacing specified members (stored uncompressed codec=0)."""
    assert orig_gp2[:4] == b"GPC2"
    n_flags, f6, no_w, do_w, ns, f14, f16, f20 = struct.unpack_from("<HHHHHHII", orig_gp2, 4)
    n = n_flags & 4095
    no = no_w * 4
    do = do_w * 4
    assert not (f16 & (1 << 28)), "Expected region-headed members in actexp.gp2"
    names = est.region(orig_gp2[no:do])

    # Extract existing member entries in index order
    members = []
    for i in range(n):
        crc, a, c = struct.unpack_from("<III", orig_gp2, 24 + 12 * i)
        name_off = (a >> 24) | ((c >> 24) << 8)
        end = names.index(0, name_off)
        name = names[name_off:end].decode("ascii")
        assert zlib.crc32(name.encode()) == crc
        start = do + (a & 0xFFFFFF) * 4
        length = c & 0xFFFFFF
        raw_chunk = orig_gp2[start : start + length]
        if name in replacements:
            uncomp = replacements[name]
            # Store as codec 0 (uncompressed region): 4-byte header (size << 3 | 0) + data
            chunk = struct.pack("<I", len(uncomp) << 3) + uncomp
        else:
            chunk = raw_chunk
        members.append((crc, name_off, name, chunk))

    # Build new data area (4-byte aligned chunks) and updated index
    new_index = bytearray()
    data_area = bytearray()
    for crc, name_off, name, chunk in members:
        assert len(data_area) % 4 == 0
        start_words = len(data_area) // 4
        length = len(chunk)
        assert start_words <= 0xFFFFFF and length <= 0xFFFFFF
        a = start_words | ((name_off & 0xFF) << 24)
        c = length | (((name_off >> 8) & 0xFF) << 24)
        new_index.extend(struct.pack("<III", crc, a, c))
        data_area.extend(chunk)
        while len(data_area) % 4 != 0:
            data_area.append(0)

    new_f16 = (f16 & 0xF0000000) | ((len(data_area) // 4) & 0x0FFFFFFF)
    header = bytearray(orig_gp2[:24])
    struct.pack_into("<I", header, 16, new_f16)
    result = bytes(header) + bytes(new_index) + orig_gp2[no:do] + bytes(data_area)

    # Strict round-trip verification via extract_skill_text.archive()!
    codec, check_entries = est.archive(result)
    assert codec == 0 and len(check_entries) == n
    check_map = dict(check_entries)
    for nm, expected in replacements.items():
        assert check_map[nm] == expected, f"Round-trip mismatch for {nm}"
    return result


def patch_blue_text_palette(rom) -> list[str]:
    """Repurpose unused hot-pink text entry 7 (0x40FF) to crisp sky blue
    (0x7F0B = RGB(88,192,248) active, 0x5E28 = RGB(64,136,184) dimmed) across
    all DQ9 UI palette files containing the standard text palette bank."""
    sig_active = struct.pack("<9H", 0x0F0A, 0x5294, 0x40FF, 0x6B5A, 0x001F, 0x7FFF, 0x19DF, 0x6031, 0x031F)
    sig_dimmed = struct.pack("<9H", 0x0A47, 0x5294, 0x40FF, 0x4210, 0x0017, 0x5294, 0x1557, 0x6031, 0x0256)
    rep_active = struct.pack("<9H", 0x0F0A, 0x5294, 0x7F0B, 0x6B5A, 0x001F, 0x7FFF, 0x19DF, 0x6031, 0x031F)
    rep_dimmed = struct.pack("<9H", 0x0A47, 0x5294, 0x5E28, 0x4210, 0x0017, 0x5294, 0x1557, 0x6031, 0x0256)

    patched = []

    def walk(folder, prefix=""):
        for f in folder.files:
            p = prefix + f
            try:
                raw = bytes(rom.getFileByName(p))
            except Exception:
                continue
            if sig_active in raw:
                new_raw = raw.replace(sig_active, rep_active).replace(sig_dimmed, rep_dimmed)
                assert new_raw != raw
                rom.setFileByName(p, new_raw)
                patched.append(p)
        for nm, sub in folder.folders:
            walk(sub, prefix + nm + "/")

    walk(rom.filenames)
    assert "data/ani/bg_btl3.pac" in patched and "data/ani/bg_def.bncl" in patched, patched
    return sorted(patched)


def build_actexp_gp2(orig_gp2: bytes) -> tuple[bytes, dict]:
    cat = json.loads((ROOT / "analysis/scaling/catalog.json").read_text(encoding="utf-8"))
    by_aid = {}
    for row in cat:
        m = re.search(r"action (\d+)", row["source"], re.IGNORECASE)
        if m and int(m.group(1)) > 0:
            by_aid[int(m.group(1))] = row

    _, entries = est.archive(orig_gp2)
    emap = dict(entries)
    fr = est.nat(emap["actexp_fr.nat"])
    en = est.nat(emap["actexp_en.nat"])

    new_fr = dict(fr)
    new_en = dict(en)
    updated = []
    for k in sorted(fr.keys(), key=int):
        aid = int(k)
        if aid == 0:
            continue
        tags = build_tags_for_action(aid, by_aid.get(aid))
        if tags is None:
            continue
        t_fr, t_en = tags
        cand_fr = append_tag(fr[k], t_fr)
        cand_en = append_tag(en[k], t_en)
        # Validate every non-tag char is strictly ASCII and 100% font-safe!
        for lang, txt in (("fr", cand_fr), ("en", cand_en)):
            stripped = re.sub(r"<[^>]+>", "", txt)
            bad = [ch for ch in stripped if ord(ch) >= 128 or (not ch.isalnum() and ch not in ALLOWED_RAW_PUNCT)]
            assert not bad, f"Unsafe glyph {bad} in {lang} aid={aid}: {txt!r}"
        new_fr[k] = cand_fr
        new_en[k] = cand_en
        updated.append(dict(id=aid, fr=cand_fr, en=cand_en))

    fr_bin = pack_nat(new_fr)
    en_bin = pack_nat(new_en)
    assert est.nat(fr_bin) == new_fr
    assert est.nat(en_bin) == new_en

    repacked = repack_actexp_gp2(orig_gp2, {"actexp_fr.nat": fr_bin, "actexp_en.nat": en_bin})
    info = dict(
        total_entries=len(fr),
        updated_count=len(updated),
        max_vis_fr=max(visible_len(v) for v in new_fr.values()),
        max_vis_en=max(visible_len(v) for v in new_en.values()),
        orig_bytes=len(orig_gp2),
        new_bytes=len(repacked),
        samples=updated[:12],
    )
    return repacked, info
