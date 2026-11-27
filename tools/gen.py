#!/usr/bin/env python3
"""Generates all data/assets of the Forgotten Realms mod. Run: python3 tools/gen.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from gen_core import *
from gen_arch import ARCH
from gen_data import STRUCTS, RARITY

TIER = {'common': 1, 'rare': 1.3, 'epic': 1.6, 'legendary': 2, 'mythic': 2.5}


# ------------------------------------------------------------ textures
def mix(a, b, f):
    return tuple(int(a[i] * (1 - f) + b[i] * f) for i in range(3))


def skin(w, h, base, acc, seed, eyes):
    r = random.Random(seed)
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            c = base
            if (x // 4 + y // 4) % 4 == 0:
                c = mix(base, acc, 0.5)
            f = 0.78 + 0.4 * r.random()
            row.append(tuple(min(255, int(v * f)) for v in c) + (255,))
        rows.append(row)
    if eyes:
        for x, y in [(9, 11), (10, 11), (13, 11), (14, 11), (9, 12), (10, 12), (13, 12), (14, 12)]:
            rows[y][x] = acc + (255,)
    return png(w, h, rows)


def icon(shape, col):
    c = hexc(col)
    dark, light = mix(c, (0, 0, 0), .45), mix(c, (255, 255, 255), .5)
    g = [[(0, 0, 0, 0)] * 16 for _ in range(16)]
    def px(x, y, v):
        if 0 <= x < 16 and 0 <= y < 16:
            g[y][x] = v + (255,)
    wood = (110, 72, 38)
    if shape == 'sword':
        for i in range(9):
            px(4 + i, 11 - i, c); px(5 + i, 11 - i, light if i % 2 else c); px(3 + i, 11 - i, dark)
        for k in range(-2, 3):
            px(4 + k, 11 + k, (170, 140, 60))
        for k in range(1, 4):
            px(4 - k, 11 + k, wood)
    elif shape == 'staff':
        for i in range(10):
            px(3 + i, 13 - i, wood)
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                px(12 + dx, 3 + dy, c if abs(dx) + abs(dy) < 2 else light)
        px(12, 3, light)
    elif shape == 'hammer':
        for i in range(9):
            px(2 + i, 13 - i, wood)
        for dx in range(-3, 3):
            for dy in range(-1, 2):
                px(11 + dx, 4 + dy, c if dy else light)
        for dx in range(-3, 3):
            px(11 + dx, 6, dark)
    else:  # relic: faceted gem
        for y in range(2, 14):
            half = (6 - abs(y - 8)) if y <= 8 else (7 - abs(y - 8))
            for x in range(8 - half, 8 + half):
                px(x, y, light if x < 8 and y < 8 else (c if x < 8 else dark))
        px(6, 5, (255, 255, 255))
    return png(16, 16, g)


# ------------------------------------------------------------ build
mobs, relics, arts = [], [], []
for S in STRUCTS:
    S['seed'] = abs(hash(S['id'])) % 100000 if False else sum(map(ord, S['id'])) * 7
    mn = S['mobs'][0]
    S['minidef'] = {'hp': mn[3], 'name': mn[1]}
    S['boss_id'] = S['boss'][0]
    S['mob_ids'] = [m[0] for m in S['mobs']]
    S['mobs_full'] = S['mobs']
    S['mobs'] = S['mob_ids']          # architecture functions use ids
    S['boss_full'] = S['boss']
    S['boss'] = S['boss'][0]
    arch_t = ARCH[S['arch']](S)
    arch_t.save(S['id'])
    for m in S['mobs_full']:
        mobs.append((m, S, False))
    mobs.append((S['boss_full'], S, True))
    arts.append((S, S['art']))

# ------------------------------------------------------------ worldgen json
for i, S in enumerate(STRUCTS):
    sid = S['id']
    vals = [({'id': b, 'required': False} if not b.startswith('#') else b) for b in S['biomes']]
    wjson(DATA + f'tags/worldgen/biome/has_structure/{sid}.json', {'values': [v if isinstance(v, str) else v for v in vals]})
    wjson(DATA + f'worldgen/template_pool/{sid}.json', {'fallback': 'minecraft:empty', 'elements': [{'weight': 1, 'element': {
        'element_type': 'minecraft:single_pool_element', 'location': f'{NS}:{sid}', 'processors': 'minecraft:empty', 'projection': 'rigid'}}]})
    js = {'type': 'minecraft:jigsaw', 'biomes': f'#{NS}:has_structure/{sid}', 'step': 'surface_structures', 'spawn_overrides': {},
          'terrain_adaptation': 'beard_thin', 'start_pool': f'{NS}:{sid}', 'size': 1, 'max_distance_from_center': 80, 'use_expansion_hack': False}
    pl_ = S['place']
    if pl_ == 'surface':
        js['project_start_to_heightmap'] = 'WORLD_SURFACE_WG'
        js['start_height'] = {'absolute': -S.get('F', 6)}
    elif pl_ == 'ocean':
        js['project_start_to_heightmap'] = 'OCEAN_FLOOR_WG'
        js['start_height'] = {'absolute': -(5 if S['arch'] == 'ship' else S.get('F', 6))}
    else:
        js['step'] = 'underground_structures' if pl_ == 'under' else 'surface_structures'
        js['terrain_adaptation'] = 'none'
        js['start_height'] = {'type': 'minecraft:uniform', 'min_inclusive': {'absolute': S['ymin']}, 'max_inclusive': {'absolute': S['ymax']}}
    wjson(DATA + f'worldgen/structure/{sid}.json', js)
    sp, se = RARITY[S['rar']]
    wjson(DATA + f'worldgen/structure_set/{sid}.json', {'structures': [{'structure': f'{NS}:{sid}', 'weight': 1}],
          'placement': {'type': 'minecraft:random_spread', 'spacing': sp, 'separation': se, 'salt': 1000 + i * 37}})


# ------------------------------------------------------------ loot tables
def item_entry(n, w, lo, hi, ench=False):
    e = {'type': 'minecraft:item', 'name': n, 'weight': w}
    fn = []
    if hi > 1:
        fn.append({'function': 'minecraft:set_count', 'count': {'min': lo, 'max': hi}})
    if ench:
        fn.append({'function': 'minecraft:enchant_with_levels', 'levels': {'min': 15, 'max': 35}})
    if fn:
        e['functions'] = fn
    return e


def chest(path, pools):
    wjson(DATA + f'loot_table/{path}.json', {'type': 'minecraft:chest', 'pools': pools})


for S in STRUCTS:
    sid, tr = S['id'], TIER[S['rar']]
    art = f"{NS}:{S['art'][0]}"
    shard = lambda a, b, w=1: {'type': 'minecraft:item', 'name': f'{NS}:realm_shard', 'weight': w,
                               'functions': [{'function': 'minecraft:set_count', 'count': {'min': a, 'max': b}}]}
    theme = [item_entry(*l) for l in S['loot']]
    chest(f'chests/{sid}', [
        {'rolls': {'min': 3, 'max': 5}, 'entries': theme + [{'type': 'minecraft:empty', 'weight': 6}]},
        {'rolls': 1, 'entries': [shard(1, int(3 * tr))]},
        {'rolls': 1, 'conditions': [{'condition': 'minecraft:random_chance', 'chance': 0.2}],
         'entries': [item_entry('minecraft:enchanted_book', 1, 1, 1, True), item_entry('minecraft:diamond_sword', 1, 1, 1, True)]}])
    chest(f'chests/{sid}_secret', [
        {'rolls': {'min': 4, 'max': 6}, 'entries': theme},
        {'rolls': 1, 'entries': [shard(3, int(6 * tr))]},
        {'rolls': 1, 'entries': [item_entry('minecraft:diamond_chestplate', 1, 1, 1, True), item_entry('minecraft:diamond_pickaxe', 1, 1, 1, True), item_entry('minecraft:enchanted_book', 2, 1, 1, True)]},
        {'rolls': 1, 'conditions': [{'condition': 'minecraft:random_chance', 'chance': 0.12}], 'entries': [{'type': 'minecraft:item', 'name': art}]}])
    chest(f'chests/{sid}_vault', [
        {'rolls': {'min': 4, 'max': 7}, 'entries': theme},
        {'rolls': 1, 'entries': [shard(6, int(12 * tr))]},
        {'rolls': 1, 'entries': [item_entry('minecraft:netherite_ingot', 1, 1, 1), item_entry('minecraft:totem_of_undying', 2, 1, 1), item_entry('minecraft:diamond_block', 3, 1, 2)]},
        {'rolls': 1, 'conditions': [{'condition': 'minecraft:random_chance', 'chance': 0.3}], 'entries': [{'type': 'minecraft:item', 'name': art}]}])
    wjson(DATA + f'loot_table/miniboss/{sid}.json', {'type': 'minecraft:entity', 'pools': [
        {'rolls': 1, 'entries': [shard(3, int(6 * tr))]},
        {'rolls': {'min': 1, 'max': 3}, 'entries': theme},
        {'rolls': 1, 'conditions': [{'condition': 'minecraft:random_chance', 'chance': 0.08}], 'entries': [{'type': 'minecraft:item', 'name': art}]}]})

for m, S, boss in mobs:
    tr = TIER[S['rar']]
    pools = []
    if boss:
        pools = [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': f'{NS}:{m[0]}_relic'}]},
                 {'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': f'{NS}:realm_shard', 'functions': [{'function': 'minecraft:set_count', 'count': {'min': 8, 'max': int(16 * tr)}}]}]},
                 {'rolls': 1, 'conditions': [{'condition': 'minecraft:random_chance', 'chance': 0.45}], 'entries': [{'type': 'minecraft:item', 'name': f"{NS}:{S['art'][0]}"}]},
                 {'rolls': 1, 'entries': [item_entry('minecraft:diamond', 6, 3, 8), item_entry('minecraft:netherite_scrap', 2, 1, 3), item_entry('minecraft:experience_bottle', 5, 8, 16), item_entry('minecraft:totem_of_undying', 1, 1, 1)]}]
    else:
        pools = [{'rolls': 1, 'conditions': [{'condition': 'minecraft:random_chance', 'chance': 0.5}],
                  'entries': [{'type': 'minecraft:item', 'name': f'{NS}:realm_shard', 'functions': [{'function': 'minecraft:set_count', 'count': {'min': 1, 'max': 2}}]}]},
                 {'rolls': 1, 'entries': [item_entry(*S['loot'][0][:1], 1, 1, 2), {'type': 'minecraft:empty', 'weight': 3}]}]
    wjson(DATA + f'loot_table/entities/{m[0]}.json', {'type': 'minecraft:entity', 'pools': pools})

# ------------------------------------------------------------ textures + models + lang
lang = {'itemGroup.forgottenrealms': 'Forgotten Realms', 'item.forgottenrealms.realm_shard': 'Realm Shard'}
wfile(ASSETS + 'textures/item/realm_shard.png', icon('relic', '9a6aff'))
for n in ['realm_shard']:
    wjson(ASSETS + f'items/{n}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/{n}'}})
    wjson(ASSETS + f'models/item/{n}.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{NS}:item/{n}'}})


def item_assets(n, parent, tex):
    wfile(ASSETS + f'textures/item/{n}.png', tex)
    wjson(ASSETS + f'items/{n}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/{n}'}})
    wjson(ASSETS + f'models/item/{n}.json', {'parent': parent, 'textures': {'layer0': f'{NS}:item/{n}'}})


for S, a in arts:
    item_assets(a[0], 'minecraft:item/handheld', icon(a[7], a[6]))
    lang[f'item.{NS}.{a[0]}'] = a[1]
for m, S, boss in mobs:
    lang[f'entity.{NS}.{m[0]}'] = m[1]
    kind = m[2]
    w, h = (64, 32) if kind == 's' else (64, 64)
    wfile(ASSETS + f'textures/entity/{m[0]}.png', skin(w, h, hexc(m[7]), hexc(m[8]), sum(map(ord, m[0])), kind != 's'))
    if boss:
        item_assets(f'{m[0]}_relic', 'minecraft:item/generated', icon('relic', m[8]))
        lang[f'item.{NS}.{m[0]}_relic'] = 'Relic of ' + m[1].split(',')[0].replace('The ', '')
        relics.append(m[0])
wjson(ASSETS + 'lang/en_us.json', lang)

# ------------------------------------------------------------ Java definitions
q = lambda s: json.dumps(s)
L = ['package com.forgottenrealms;', '', 'import java.util.*;', '',
     '/** GENERATED by tools/gen.py - do not edit by hand. */', 'public final class Defs {',
     '  public record Mob(String id, String name, char kind, double hp, double dmg, double speed, float scale, boolean boss,',
     '                    String ability, String effect, String particle, String bar, String minions) {',
     '    public boolean has(String a) { return ability.contains(a); }',
     '    public boolean flying() { return kind == \'f\'; }',
     '  }',
     '  public record Art(String id, String name, float dmg, int durability, String rarity, String spec, boolean hammer) {}',
     '  public static final Map<String, Mob> MOBS = new LinkedHashMap<>();',
     '  public static final List<Art> ARTS = new ArrayList<>();',
     '  public static final List<String> RELICS = new ArrayList<>();',
     '  static {']
for m, S, boss in mobs:
    L.append(f'    MOBS.put({q(m[0])}, new Mob({q(m[0])}, {q(m[1])}, \'{m[2]}\', {m[3]}, {m[4]}, {m[5]}, {m[6]}f, {str(boss).lower()}, {q(m[9])}, {q(m[10])}, {q(S["particle"])}, {q(S["bar"])}, {q(",".join(S["mob_ids"]))}));')
for S, a in arts:
    L.append(f'    ARTS.add(new Art({q(a[0])}, {q(a[1])}, {a[2]}f, {a[3]}, {q(a[4])}, {q(a[5])}, {str(a[7] == "hammer").lower()}));')
for r in relics:
    L.append(f'    RELICS.add({q(r)});')
L += ['  }', '  private Defs() {}', '}']
wfile(JAVA + 'Defs.java', '\n'.join(L) + '\n')
print('structures:', len(STRUCTS), 'mobs:', len(mobs), 'artifacts:', len(arts), 'relics:', len(relics))
