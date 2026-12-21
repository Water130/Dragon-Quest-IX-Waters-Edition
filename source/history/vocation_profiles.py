# Historical Water’s Edition patch source. See README.md in this directory.
"""Distinct skill-menu rows and equipment permissions, with versioned designs."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HISTORICAL_DESIGN = ROOT / 'DESIGN_EQUIPE_20261202.json'
CURRENT_DESIGN = ROOT / 'DESIGN_EQUIPE_20261203.json'


def load_profile(path=CURRENT_DESIGN):
    spec = json.loads(Path(path).read_text(encoding='utf-8'))
    catalog = json.loads((ROOT/'analysis/skill_catalog.json').read_text(encoding='utf-8'))
    names = {name: int(i) for i, name in catalog['tree_names'].items()}
    strict = spec.get('schema_version') == 2
    rows, masks = {}, {}
    assert len(spec['vocations']) == 12
    for v in spec['vocations']:
        vid = v['id']
        assert vid not in rows
        row = [names[n] for n in v['trees_after_explicit_replacements']]
        assert len(row) == len(set(row)) == 5 and row[-1] == vid+14
        assert all(1 <= t <= 14 for t in row[:4])
        allowed = {names[n] for n in v['requested_equipment_families']}
        if strict:
            assert len(allowed) == len(v['requested_equipment_families'])
            assert set(row[:4]) <= allowed
        else:
            allowed |= set(row[:4])  # Exact historical V2 semantics.
        assert all(1 <= t <= 14 for t in allowed)
        rows[vid] = row
        masks[vid] = sum(1 << t for t in allowed)
    assert set(rows) == set(range(1, 13))
    if strict:
        profiles = spec['profiles']
        assert len(profiles) == 6
        assert sorted(v for p in profiles for v in p['vocation_ids']) == list(range(1, 13))
        assert [p['character'] for p in profiles] == list(range(1, 7))
        for p in profiles:
            a, b = p['vocation_ids']
            shared = set(rows[a][:4]) | set(rows[b][:4])
            assert masks[a] == masks[b] == sum(1 << t for t in shared)
            assert p['distinct_tree_count'] == len(set(rows[a]+rows[b]))
            assert p['all_trees_cost'] == p['distinct_tree_count']*100
            assert p['points_at_level_65_in_both'] == 600
            assert p['additional_points_needed'] == p['all_trees_cost']-600
        assert set(t for row in rows.values() for t in row) == set(range(1, 27))
    return spec, rows, masks
