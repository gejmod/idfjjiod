import os, math, random, struct, gzip, json, zlib

NS = 'forgottenrealms'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')) + '/'
RES = ROOT + 'src/main/resources/'
DATA = RES + f'data/{NS}/'
ASSETS = RES + f'assets/{NS}/'
JAVA = ROOT + 'src/main/java/com/forgottenrealms/'
DATA_VERSION = 4671  # Minecraft 1.21.11


def wfile(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb' if isinstance(content, bytes) else 'w') as f:
        f.write(content)


def wjson(path, obj):
    wfile(path, json.dumps(obj, indent=1))


# ---------------- minimal NBT writer ----------------
def ns_(s):
    b = s.encode()
    return struct.pack('>H', len(b)) + b


def pl(t, v):
    if t == 1: return struct.pack('>b', v)
    if t == 2: return struct.pack('>h', v)
    if t == 3: return struct.pack('>i', v)
    if t == 5: return struct.pack('>f', v)
    if t == 6: return struct.pack('>d', v)
    if t == 8: return ns_(v)
    if t == 9:
        et, items = v
        return struct.pack('>bi', et, len(items)) + b''.join(pl(et, i[1] if isinstance(i, tuple) and len(i) == 2 and i[0] == et else i) for i in items)
    if t == 10:
        return b''.join(bytes([tt]) + ns_(k) + pl(tt, vv) for k, (tt, vv) in v.items()) + b'\x00'
    raise ValueError(t)


I = lambda v: (3, int(v))
SH = lambda v: (2, int(v))
BY = lambda v: (1, int(v))
ST = lambda v: (8, v)
DB = lambda v: (6, float(v))
FL = lambda v: (5, float(v))
LS = lambda et, l: (9, (et, l))
CP = lambda d: (10, d)


def parse_block(b):
    if '[' in b:
        n, p = b.rstrip(']').split('[')
        return n, dict(kv.split('=') for kv in p.split(','))
    return b, None


class T:
    """Structure template builder (only explicitly set cells are placed)."""

    def __init__(s, w, h, d, air='minecraft:air', seed=1):
        s.w, s.h, s.d = w, h, d
        s.b, s.nbt, s.ents = {}, {}, []
        s.A = air
        s.r = random.Random(seed)

    def ok(s, x, y, z):
        return 0 <= x < s.w and 0 <= y < s.h and 0 <= z < s.d

    def pick(s, l):
        return s.r.choice(l) if isinstance(l, list) else l

    def set(s, x, y, z, b):
        x, y, z = int(x), int(y), int(z)
        if s.ok(x, y, z):
            s.b[(x, y, z)] = s.pick(b)
            s.nbt.pop((x, y, z), None)

    def get(s, x, y, z):
        return s.b.get((int(x), int(y), int(z)))

    def fill(s, x1, y1, z1, x2, y2, z2, b):
        x1, y1, z1, x2, y2, z2 = (int(round(v)) for v in (x1, y1, z1, x2, y2, z2))
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    s.set(x, y, z, b)

    def box(s, x1, y1, z1, x2, y2, z2, wall, inner=None):
        s.fill(x1, y1, z1, x2, y2, z2, wall)
        if x2 - x1 > 1 and y2 - y1 > 1 and z2 - z1 > 1:
            s.fill(x1 + 1, y1 + 1, z1 + 1, x2 - 1, y2 - 1, z2 - 1, inner or s.A)

    def cyl(s, cx, cz, r, y1, y2, b, inner=None):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            for z in range(int(cz - r) - 1, int(cz + r) + 2):
                dd = math.hypot(x - cx, z - cz)
                if dd <= r:
                    for y in range(y1, y2 + 1):
                        if inner is not None and dd < r - 1.2:
                            s.set(x, y, z, inner)
                        else:
                            s.set(x, y, z, b)

    def ell(s, cx, cy, cz, rx, ry, rz, b, only_empty=False):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
                for z in range(int(cz - rz) - 1, int(cz + rz) + 2):
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2 <= 1:
                        if only_empty and s.get(x, y, z) is not None:
                            continue
                        s.set(x, y, z, b)

    def disc(s, cx, cz, r, y, b):
        s.cyl(cx, cz, r, y, y, b)

    def chest(s, x, y, z, loot, f='north'):
        s.set(x, y, z, f'minecraft:chest[facing={f}]')
        s.nbt[(int(x), int(y), int(z))] = {'id': ST('minecraft:chest'), 'LootTable': ST(f'{NS}:chests/{loot}')}

    def spawner(s, x, y, z, mob):
        s.set(x, y, z, 'minecraft:spawner')
        e = lambda: CP({'entity': CP({'id': ST(f'{NS}:{mob}')})})
        s.nbt[(int(x), int(y), int(z))] = {
            'id': ST('minecraft:mob_spawner'), 'SpawnData': e(),
            'SpawnPotentials': LS(10, [CP({'weight': I(1), 'data': e()})]),
            'SpawnCount': SH(2), 'MaxNearbyEntities': SH(5), 'RequiredPlayerRange': SH(24),
            'SpawnRange': SH(4), 'MinSpawnDelay': SH(200), 'MaxSpawnDelay': SH(500)}

    def mob(s, x, y, z, mid, extra=None):
        n = {'id': ST(f'{NS}:{mid}'), 'PersistenceRequired': BY(1)}
        if extra:
            n.update(extra)
        s.ents.append((int(x), int(y), int(z), n))

    def mini(s, x, y, z, mid, sid, hp, name):
        s.mob(x, y, z, mid, {
            'CustomName': ST('Elite ' + name), 'CustomNameVisible': BY(1),
            'Health': FL(hp * 3), 'DeathLootTable': ST(f'{NS}:miniboss/{sid}'),
            'attributes': LS(10, [CP({'id': ST('minecraft:max_health'), 'base': DB(hp * 3)}),
                                   CP({'id': ST('minecraft:scale'), 'base': DB(1.5)})])})

    def ladder(s, x, y1, y2, z, facing):
        for y in range(y1, y2 + 1):
            s.set(x, y, z, f'minecraft:ladder[facing={facing}]')

    def scatter(s, x1, z1, x2, z2, y, b, prob):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if s.get(x, y, z) == s.A and s.r.random() < prob:
                    s.set(x, y, z, b)

    def save(s, name):
        pal, idx, blocks = [], {}, []
        for (x, y, z), b in s.b.items():
            if b not in idx:
                idx[b] = len(pal)
                pal.append(b)
            d = {'pos': LS(3, [x, y, z]), 'state': I(idx[b])}
            if (x, y, z) in s.nbt:
                d['nbt'] = CP(s.nbt[(x, y, z)])
            blocks.append(CP(d))
        palette = []
        for b in pal:
            n, p = parse_block(b)
            d = {'Name': ST(n)}
            if p:
                d['Properties'] = CP({k: ST(v) for k, v in p.items()})
            palette.append(CP(d))
        ents = [CP({'pos': LS(6, [x + .5, float(y), z + .5]), 'blockPos': LS(3, [x, y, z]), 'nbt': CP(n)})
                for x, y, z, n in s.ents]
        root = {'DataVersion': I(DATA_VERSION), 'size': LS(3, [s.w, s.h, s.d]),
                'palette': LS(10, palette), 'blocks': LS(10, blocks), 'entities': LS(10, ents)}
        raw = b'\x0a' + ns_('') + pl(10, root)
        wfile(DATA + f'structure/{name}.nbt', gzip.compress(raw))


# ---------------- PNG writer ----------------
def png(w, h, rows):
    raw = b''.join(b'\x00' + bytes(c for px in row for c in px) for row in rows)

    def ch(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
            + ch(b'IDAT', zlib.compress(raw, 9)) + ch(b'IEND', b''))


def hexc(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
