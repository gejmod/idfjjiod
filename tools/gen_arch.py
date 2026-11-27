from gen_core import *


def mob_at(t, S, x, y, z, i=0):
    t.mob(x, y, z, S['mobs'][i % len(S['mobs'])])


def mini_at(t, S, x, y, z):
    m = S['minidef']
    t.mini(x, y, z, S['mobs'][0], S['id'], m['hp'], m['name'])


# ------------------------------------------------------------------ DUNGEON
def dungeon(S):
    p, W, D, H, F = S['p'], S['w'], S['d'], S['H'], S['F']
    tw = S.get('towers', False)
    h = F + H + 1 + (9 if tw else 0) + 1
    t = T(W, h, D, S.get('air', 'minecraft:air'), S['seed'])
    A, cx, sid = t.A, W // 2, S['id']
    t.fill(0, 0, 0, W - 1, F - 1, D - 1, p['found'])
    t.box(0, F, 0, W - 1, F + H, D - 1, p['wall'], A)
    t.fill(1, F, 1, W - 2, F, D - 2, p['floor'])
    t.fill(0, F + H, 0, W - 1, F + H, D - 1, p['roof'])
    # entrance
    t.fill(cx - 1, F + 1, 0, cx + 1, F + 3, 0, A)
    for sx in (cx - 2, cx + 2):
        t.fill(sx, F + 1, 0, sx, F + 4, 0, p['pillar'])
    n = (D - 18) // 7
    bz = 2 + 7 * n
    zs = [2 + 7 * k for k in range(n + 1)]
    # boss hall wall + corridor walls
    t.fill(1, F + 1, bz, W - 2, F + H - 1, bz, p['wall'])
    t.fill(cx - 1, F + 1, bz, cx + 1, F + 4, bz, A)
    for sx in (cx - 2, cx + 2):
        t.fill(sx, F + 1, 2, sx, F + H - 1, bz - 1, p['wall'])
    for k in range(n + 1):
        t.fill(1, F + 1, zs[k], cx - 3, F + H - 1, zs[k], p['wall'])
        t.fill(cx + 3, F + 1, zs[k], W - 2, F + H - 1, zs[k], p['wall'])
    # corridor lights / pillars
    for z in range(4, bz, 4):
        t.set(cx, F + H - 1, z, p['light'])
    rooms = [(side, k) for side in (0, 1) for k in range(n)]
    t.r.shuffle(rooms)
    roles = ['secret', 'mini'] + ['spawn', 'treasure', 'guard'] * 6
    for i, (side, k) in enumerate(rooms):
        role = roles[i]
        x1, x2 = (1, cx - 3) if side == 0 else (cx + 3, W - 2)
        dx = cx - 2 if side == 0 else cx + 2
        z0, z1 = zs[k] + 1, zs[k + 1] - 1
        rx, rz = (x1 + x2) // 2, zs[k] + 3
        t.fill(dx, F + 1, rz, dx, F + 3, rz, A)  # doorway
        t.set(rx, F + H - 1, rz, p['light'])
        cxn = x1 + 1 if side == 0 else x2 - 1
        if p.get('lining') and role != 'secret':
            ox = 1 if side == 0 else W - 2
            t.fill(ox, F + 1, z0 + 1, ox, F + 2, z1 - 1, p['lining'])
        if role == 'spawn':
            t.spawner(rx, F + 1, rz, S['mobs'][i % 3])
            t.chest(cxn, F + 1, z0, sid, 'south')
        elif role == 'treasure':
            t.chest(cxn, F + 1, z0, sid, 'south')
            t.chest(cxn, F + 1, z1, sid, 'north')
        elif role == 'guard':
            mob_at(t, S, rx, F + 1, rz - 1, i)
            mob_at(t, S, rx, F + 1, rz + 1, i + 1)
            t.chest(cxn, F + 1, z0, sid, 'south')
        elif role == 'mini':
            mini_at(t, S, rx, F + 1, rz)
            t.chest(cxn, F + 1, z0, sid, 'south')
        else:  # secret room behind cracked wall
            t.fill(dx, F + 1, rz, dx, F + 3, rz, p['crack'])
            t.chest(cxn, F + 1, z0, sid + '_secret', 'south')
            t.chest(cxn, F + 1, z1, sid + '_secret', 'north')
    # boss hall
    hz = (bz + D) // 2 + 1
    for ddx in range(-4, 5):
        for ddz in range(-4, 5):
            if ddx * ddx + ddz * ddz <= 16:
                t.set(cx + ddx, F, hz + ddz, p['accent'])
    for z in range(bz + 3, D - 3, 4):
        for x in (4, W - 5):
            t.fill(x, F + 1, z, x, F + H - 1, z, p['pillar'])
            t.set(x, F + H - 1, z, p['light'])
    if p.get('liquid'):
        for sx in (2, W - 7):
            t.fill(sx, F, bz + 4, sx + 3, F, D - 5, p['liquid'])
    t.mob(cx, F + 1, hz, S['boss'])
    t.chest(cx - 1, F + 1, D - 3, sid + '_vault', 'south')
    t.chest(cx + 1, F + 1, D - 3, sid + '_vault', 'south')
    for x in (3, W - 4):
        t.set(x, F + H - 1, D - 3, p['light'])
    mob_at(t, S, cx, F + 1, 6, 0)
    mob_at(t, S, cx, F + 1, bz - 5, 1)
    mob_at(t, S, cx - 6, F + 1, bz + 5, 2)
    mob_at(t, S, cx + 6, F + 1, bz + 5, 0)
    if tw:
        for tx, tz in [(0, 0), (W - 5, 0), (0, D - 5), (W - 5, D - 5)]:
            t.box(tx, F, tz, tx + 4, F + H + 7, tz + 4, p['pillar'], A)
            for i in range(3):
                t.fill(tx + i, F + H + 8 + i, tz + i, tx + 4 - i, F + H + 8 + i, tz + 4 - i, p['roof'])
            t.set(tx + 2, F + H + 10, tz + 2, p['light'])
    if p.get('overlay'):
        t.scatter(1, 1, W - 2, D - 2, F + 1, p['overlay'], p.get('ovp', 0.05))
    return t


# ------------------------------------------------------------------ PYRAMID
def pyramid(S):
    p, W, F = S['p'], S['w'], S['F']
    c, sid = W // 2, S['id']
    layers = (W + 1) // 2
    t = T(W, F + layers + 1, W, 'minecraft:air', S['seed'])
    A = t.A
    t.fill(0, 0, 0, W - 1, F - 1, W - 1, p['found'])
    for l in range(layers):
        t.fill(l, F + l, l, W - 1 - l, F + l, W - 1 - l, p['wall'])
    hw = c - 10
    t.fill(c - hw, F + 1, c - hw, c + hw, F + 12, c + hw, A)
    t.fill(c - hw, F, c - hw, c + hw, F, c + hw, p['floor'])
    t.fill(c - 1, F + 1, 0, c + 1, F + 3, c - hw, A)  # entrance tunnel
    for x in (c - 8, c + 8):
        for z in range(c - hw + 3, c + hw - 2, 6):
            t.fill(x, F + 1, z, x, F + 12, z, p['pillar'])
            t.set(x, F + 11, z, p['light'])
    for i, (sx, sz) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        t.spawner(c + sx * (hw - 4), F + 1, c + sz * (hw - 4), S['mobs'][i % 3])
        t.chest(c + sx * (hw - 1), F + 1, c + sz * (hw - 1), sid, 'south')
    for ddx in range(-5, 6):
        for ddz in range(-5, 6):
            if ddx * ddx + ddz * ddz <= 25:
                t.set(c + ddx, F, c + ddz, p['accent'])
    t.mob(c, F + 1, c, S['boss'])
    mini_at(t, S, c - hw + 6, F + 1, c)
    mini_at(t, S, c + hw - 6, F + 1, c + 4)
    for z in (c - hw + 8, c + hw - 8):
        for x in (c - 3, c + 3):
            mob_at(t, S, x, F + 1, z, x + z)
    # secret vault under the hall, sealed by a cracked floor block
    t.fill(c - 6, 2, c - 6, c + 6, 6, c + 6, A)
    t.fill(c + 7, 2, c, c + 7, F - 1, c, A)
    t.set(c + 7, F, c, p['crack'])
    t.chest(c - 5, 2, c - 5, sid + '_secret')
    t.chest(c + 5, 2, c - 5, sid + '_secret')
    t.chest(c, 2, c + 5, sid + '_vault')
    t.spawner(c, 2, c, S['mobs'][1])
    t.set(c - 5, 6, c, p['light'])
    t.set(c + 5, 6, c, p['light'])
    t.scatter(c - hw, c - hw, c + hw, c + hw, F + 1, p['overlay'], 0.03)
    return t


# ------------------------------------------------------------------ TREE
def tree(S):
    p, W, F = S['p'], S['w'], 6
    c, sid = W // 2, S['id']
    t = T(W, S['h'], W, 'minecraft:air', S['seed'])
    A = t.A
    R, rin = 7, 5.8
    top = F + 46
    t.disc(c, c, 24, F - 1, p['ground'])
    t.fill(0, 0, 0, 0, 0, 0, p['found'])
    t.cyl(c, c, R + 2, 0, F - 2, p['found'])
    t.cyl(c, c, R, F, top, p['log'], A)
    lz = c + int(rin)
    for y in (F - 1, F + 16, F + 32):
        t.disc(c, c, int(rin), y, p['floor'])
        if y != F - 1:
            for dx in (-1, 0, 1):
                t.fill(c + dx, y, lz - 2, c + dx, y, lz, A)
    t.ladder(c, F, F + 34, lz, 'north')
    t.fill(c - 1, F, c + 6, c + 1, F + 2, c + 7, A)  # doorway
    for y in (F, F + 17, F + 33):
        for ddx, ddz in [(-4, 0), (4, 0), (0, -4), (3, 3), (-3, 3)]:
            t.set(c + ddx, y + 4, c + ddz, p['light'])
    # level 0: roots
    t.spawner(c - 3, F, c - 2, S['mobs'][0]); t.spawner(c + 3, F, c - 2, S['mobs'][1])
    t.chest(c, F, c - 4, sid, 'south'); t.chest(c - 4, F, c, sid, 'east')
    mob_at(t, S, c, F, c, 2)
    # level 1
    mini_at(t, S, c, F + 17, c - 1)
    t.spawner(c + 3, F + 17, c - 2, S['mobs'][2]); t.spawner(c - 3, F + 17, c - 2, S['mobs'][1])
    t.chest(c - 4, F + 17, c, sid, 'east'); t.chest(c + 4, F + 17, c, sid, 'west')
    t.chest(c, F + 17, c - 4, sid + '_secret', 'south')
    # level 2: the heart
    t.disc(c, c, 3, F + 32, p['light'])
    t.mob(c, F + 33, c, S['boss'])
    t.chest(c - 4, F + 33, c - 2, sid + '_vault', 'east'); t.chest(c + 4, F + 33, c - 2, sid + '_vault', 'west')
    # branches, canopy, roots
    for dx, dz in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]:
        for i in range(R, R + 16):
            x, z, y = c + dx * i, c + dz * i, F + 34 + (i - R) // 4
            t.fill(x - 1, y - 1, z - 1, x + 1, y + 1, z + 1, p['log'])
        t.ell(c + dx * (R + 16), F + 40, c + dz * (R + 16), 9, 6, 9, p['leaves'], True)
    t.ell(c, top - 3, c, 25, 13, 25, p['leaves'], True)
    for k in range(10):
        a = 2 * math.pi * k / 10
        for i in range(R - 2, R + 18):
            x, z, y = c + math.cos(a) * i, c + math.sin(a) * i, F + 4 - int((i - R + 2) * 0.45)
            if y >= 0:
                t.set(x, y, z, p['root']); t.set(x, y + 1, z, p['root'])
    return t


# ------------------------------------------------------------------ FLOATING
def floating(S):
    p, W, sid = S['p'], S['w'], S['id']
    c = W // 2
    t = T(W, S['h'], W, 'minecraft:air', S['seed'])
    A = t.A
    base = 18

    def island(cx, cz, top, r, depth):
        for x in range(cx - r - 3, cx + r + 4):
            for z in range(cz - r - 3, cz + r + 4):
                d = math.hypot(x - cx, z - cz)
                edge = r * (0.85 + 0.2 * math.sin(x * 0.7) * math.cos(z * 0.6))
                if d > edge:
                    continue
                dep = int(depth * (1 - d / edge) ** 1.2) + 2
                for k in range(dep):
                    t.set(x, top - k, z, p['top'] if k == 0 else (p['under'] if k < 3 else p['rock']))
    island(c, c, base, 17, 14)
    R = 8
    t.cyl(c, c, R, base + 1, base + 24, p['wall'], A)
    lz = c + int(R - 1.2)
    t.fill(c - 1, base + 1, c + 7, c + 1, base + 3, c + 8, A)
    t.disc(c, c, 6, base, p['floor'])
    for y in (base + 9, base + 17):
        t.disc(c, c, 6, y, p['floor'])
        for dx in (-1, 0, 1):
            t.fill(c + dx, y, lz - 2, c + dx, y, lz, A)
    t.ladder(c, base + 1, base + 17, lz, 'north')
    for y in (base + 4, base + 12, base + 20):
        for ddx, ddz in [(-5, 0), (5, 0), (0, -5)]:
            t.set(c + ddx, y, c + ddz, p['light'])
    t.spawner(c - 3, base + 1, c - 2, S['mobs'][0]); t.spawner(c + 3, base + 1, c - 2, S['mobs'][2])
    t.chest(c, base + 1, c - 5, sid, 'south')
    mini_at(t, S, c, base + 10, c - 1)
    t.chest(c - 5, base + 10, c, sid, 'east'); t.chest(c + 5, base + 10, c, sid + '_secret', 'west')
    t.disc(c, c, 4, base + 17, p['accent'])
    t.mob(c, base + 18, c, S['boss'])
    t.chest(c - 4, base + 18, c - 3, sid + '_vault', 'east'); t.chest(c + 4, base + 18, c - 3, sid + '_vault', 'west')
    for k in range(8):  # crenellations
        a = k * math.pi / 4
        t.fill(c + R * math.cos(a), base + 25, c + R * math.sin(a), c + R * math.cos(a), base + 25, c + R * math.sin(a), p['pillar'])
    sats = []
    for k, dy in enumerate([-3, 2, -2, 3]):
        a = math.pi / 4 + k * math.pi / 2
        sx, sz = c + int(29 * math.cos(a)), c + int(29 * math.sin(a))
        top = base + dy
        sats.append((sx, sz, top))
        island(sx, sz, top, 8, 9)
        for ddx, ddz in [(-3, -3), (3, -3), (-3, 3), (3, 3)]:
            t.fill(sx + ddx, top + 1, sz + ddz, sx + ddx, top + 5, sz + ddz, p['pillar'])
        t.fill(sx - 3, top + 6, sz - 3, sx + 3, top + 6, sz + 3, p['roof'])
        t.chest(sx, top + 1, sz, sid)
        t.spawner(sx + 2, top + 1, sz + 2, S['mobs'][k % 3])
        mob_at(t, S, sx - 2, top + 3, sz, k)
        t.set(sx, top + 5, sz, p['light'])
        for u in range(0, 101):  # bridge to main island
            f = u / 100
            x, z = c + (sx - c) * f, c + (sz - c) * f
            y = round(base + (top - base) * f)
            if math.hypot(x - c, z - c) > 10:
                t.fill(int(x) - 1, y, int(z) - 1, int(x) + 1, y, int(z) + 1, p['bridge'])
    for _ in range(14):
        a, d = t.r.random() * 6.28, 30 + t.r.random() * 8
        t.ell(c + d * math.cos(a), base + t.r.randint(-10, 12), c + d * math.sin(a), 3, 2, 3, p['rock'])
    return t


# ------------------------------------------------------------------ CAVERN
def spike(t, x, y, z, h, b, light=None, dy=1):
    for i in range(h):
        w = 1 if i < h * 0.4 else 0
        t.fill(x - w, y + i * dy, z, x + w, y + i * dy, z, b)
        t.fill(x, y + i * dy, z - w, x, y + i * dy, z + w, b)
    if light:
        t.set(x, y + (h // 2) * dy, z, light)


def cavern(S):
    p, W, H, D, F = S['p'], S['w'], S['h'], S['d'], S['F']
    style, sid = S['style'], S['id']
    t = T(W, H, D, 'minecraft:air', S['seed'])
    A = t.A
    cx, cz = W / 2, D / 2
    rx, rz, ry = W / 2 - 2, D / 2 - 2, H - F - 2
    icx, icz = W // 2, D // 2
    airs = []
    for x in range(W):
        for z in range(D):
            dx, dz = (x + .5 - cx) / rx, (z + .5 - cz) / rz
            if dx * dx + dz * dz < 1:
                t.fill(x, 0, z, x, F - 1, z, p['found'])
                t.set(x, F, z, p['floor'])
                for y in range(F + 1, H):
                    dy = (y - F) / ry
                    if dx * dx + dy * dy + dz * dz < 1 - t.r.random() * 0.12:
                        t.set(x, y, z, A)
                        airs.append((x, y, z))

    def ceil(x, z):
        return max((y for y in range(F + 1, H) if t.get(x, y, z) == A), default=F + 1)
    free = lambda x, z: t.get(x, F + 1, z) == A
    # stalagmites / stalactites
    for _ in range(34):
        x, z = t.r.randint(3, W - 4), t.r.randint(3, D - 4)
        if free(x, z):
            spike(t, x, F + 1, z, t.r.randint(3, 9), p['pillar'])
    for _ in range(24):
        x, z = t.r.randint(3, W - 4), t.r.randint(3, D - 4)
        if free(x, z):
            c2 = ceil(x, z)
            spike(t, x, c2, z, t.r.randint(2, 7), p['pillar'], None, -1)
    # central platform
    for ddx in range(-7, 8):
        for ddz in range(-7, 8):
            if ddx * ddx + ddz * ddz <= 49 and style != 'ziggurat':
                t.set(icx + ddx, F, icz + ddz, p['accent'] if ddx * ddx + ddz * ddz <= 25 else p['floor'])
                for y in range(F + 1, F + 8):
                    if ddx * ddx + ddz * ddz <= 49 and (icx + ddx, y, icz + ddz) in t.b and t.get(icx + ddx, y, icz + ddz) != A:
                        t.set(icx + ddx, y, icz + ddz, A)
    # style specifics
    if style == 'city':
        placed = []
        for _ in range(200):
            if len(placed) >= 10:
                break
            hx, hz = t.r.randint(4, W - 12), t.r.randint(4, D - 12)
            if math.hypot(hx + 3 - icx, hz + 3 - icz) < 17 or any(abs(hx - a) < 10 and abs(hz - b) < 10 for a, b in placed):
                continue
            if not all(t.get(x, F + 1, z) == A and t.get(x, F + 5, z) == A for x, z in [(hx, hz), (hx + 7, hz), (hx, hz + 7), (hx + 7, hz + 7)]):
                continue
            placed.append((hx, hz))
            t.box(hx, F, hz, hx + 7, F + 5, hz + 7, p['wall'], A)
            t.fill(hx, F, hz, hx + 7, F, hz + 7, p['floor'])
            t.fill(hx - 1, F + 6, hz - 1, hx + 8, F + 6, hz + 8, p['roof'])
            if abs(hx + 3 - icx) > abs(hz + 3 - icz):
                dx0 = hx + 7 if hx < icx else hx
                t.fill(dx0, F + 1, hz + 3, dx0, F + 3, hz + 4, A)
            else:
                dz0 = hz + 7 if hz < icz else hz
                t.fill(hx + 3, F + 1, dz0, hx + 4, F + 3, dz0, A)
            t.set(hx + 3, F + 4, hz + 3, p['light'])
            k = len(placed)
            t.chest(hx + 1, F + 1, hz + 1, sid, 'south')
            t.set(hx + 6, F + 1, hz + 1, 'minecraft:blast_furnace[facing=south]')
            t.set(hx + 6, F + 1, hz + 2, 'minecraft:anvil[facing=east]')
            if k % 2 == 0:
                t.spawner(hx + 4, F + 1, hz + 5, S['mobs'][k % 3])
            else:
                mob_at(t, S, hx + 4, F + 1, hz + 5, k)
        # throne hall
        t.box(icx - 8, F, icz - 8, icx + 8, F + 9, icz + 8, p['wall'], A)
        t.fill(icx - 8, F, icz - 8, icx + 8, F, icz + 8, p['accent'])
        t.fill(icx - 8, F + 9, icz - 8, icx + 8, F + 9, icz + 8, p['roof'])
        for ddx, ddz in [(0, -8), (0, 8), (-8, 0), (8, 0)]:
            t.fill(icx + ddx - (1 if ddx == 0 else 0), F + 1, icz + ddz - (1 if ddz == 0 else 0),
                   icx + ddx + (1 if ddx == 0 else 0), F + 4, icz + ddz + (1 if ddz == 0 else 0), A)
        for ddx, ddz in [(-4, -4), (4, -4), (-4, 4), (4, 4)]:
            t.fill(icx + ddx, F + 1, icz + ddz, icx + ddx, F + 8, icz + ddz, p['pillar'])
            t.set(icx + ddx, F + 8, icz + ddz, p['light'])
        t.mob(icx, F + 1, icz, S['boss'])
        t.chest(icx - 2, F + 1, icz - 7, sid + '_vault', 'south'); t.chest(icx + 2, F + 1, icz - 7, sid + '_vault', 'south')
    elif style == 'ziggurat':
        for i in range(16):
            half = 20 - i
            t.fill(icx - half, F + 1 + i, icz - half, icx + half, F + 1 + i, icz + half, p['wall'] if i % 2 else p['floor'])
        top = F + 17
        t.fill(icx - 4, top, icz - 4, icx + 4, top, icz + 4, p['accent'])
        for ddx, ddz in [(-4, -4), (4, -4), (-4, 4), (4, 4)]:
            t.fill(icx + ddx, top + 1, icz + ddz, icx + ddx, top + 8, icz + ddz, p['pillar'])
            t.set(icx + ddx, top + 8, icz + ddz, p['light'])
        t.mob(icx, top + 1, icz, S['boss'])
        t.chest(icx - 3, top + 1, icz - 3, sid + '_vault'); t.chest(icx + 3, top + 1, icz - 3, sid + '_vault')
        mini_at(t, S, icx - 12, F + 6, icz)
    else:
        t.mob(icx, F + 1, icz, S['boss'])
        t.chest(icx - 3, F + 1, icz - 5, sid + '_vault', 'south'); t.chest(icx + 3, F + 1, icz - 5, sid + '_vault', 'south')
    if style == 'crystal':
        for _ in range(60):
            x, z = t.r.randint(3, W - 4), t.r.randint(3, D - 4)
            if free(x, z):
                spike(t, x, F + 1, z, t.r.randint(4, 12), p['crystal'], p['light'])
        for _ in range(30):
            x, z = t.r.randint(3, W - 4), t.r.randint(3, D - 4)
            if free(x, z):
                spike(t, x, ceil(x, z), z, t.r.randint(3, 8), p['crystal'], None, -1)
    if style == 'web':
        for (x, y, z) in airs:
            if t.get(x, y, z) == A and t.r.random() < 0.04:
                t.set(x, y, z, 'minecraft:cobweb')
        for k in range(7):
            x, z = t.r.randint(8, W - 9), t.r.randint(8, D - 9)
            if math.hypot(x - icx, z - icz) < 10 or not free(x, z):
                continue
            t.ell(x, F + 3, z, 2.5, 3.5, 2.5, 'minecraft:white_wool')
            t.ell(x, F + 3, z, 1.5, 2.5, 1.5, A)
            t.chest(x, F + 1, z, sid + ('_secret' if k % 3 == 0 else ''))
            if k % 2 == 0:
                t.spawner(x, F + 2, z + 1, S['mobs'][k % 3])
    if style == 'bones':
        for ox, oz in [(icx - 24, icz - 14), (icx + 12, icz + 10)]:
            Rr = 8
            for i in range(8):
                z = oz + i * 3
                for ang in range(0, 181, 5):
                    if t.r.random() < 0.9:
                        r2 = math.radians(ang)
                        t.set(ox + math.cos(r2) * Rr, F + 1 + math.sin(r2) * Rr * 0.9, z, p['bone'])
                t.set(ox, F + 1 + int(Rr * 0.9) + 1, z, p['bone'])
            for z in range(oz, oz + 22):
                t.set(ox, F + 1 + int(Rr * 0.9) + 1, z, p['bone'])
            for i in range(14):
                t.fill(ox, F + 1, oz + 22 + i, ox, F + 1 + max(0, 3 - i // 4), oz + 22 + i, p['bone'])
            sz0 = oz - 9
            t.box(ox - 3, F + 1, sz0, ox + 3, F + 6, sz0 + 8, p['bone'], A)
            t.set(ox - 2, F + 4, sz0, A); t.set(ox + 2, F + 4, sz0, A)
            t.fill(ox - 2, F + 1, sz0 + 2, ox + 2, F + 1, sz0 + 6, 'minecraft:gold_block')
            t.chest(ox, F + 2, sz0 + 4, sid + '_secret')
            t.fill(ox - 1, F + 1, sz0, ox + 1, F + 2, sz0, A)
    # ring of spawners / chests / minibosses / secret alcove
    fr = 0.8 if style == 'ziggurat' else 0.62
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.3
        x, z = icx + int(rx * fr * math.cos(a)), icz + int(rz * fr * math.sin(a))
        if not free(x, z):
            continue
        if k in (2, 6):
            mini_at(t, S, x, F + 1, z)
            t.chest(x + 2, F + 1, z, sid)
        elif k == 4:
            t.box(x - 2, F + 1, z - 2, x + 2, F + 4, z + 2, p['crack'], A)
            t.fill(x, F + 1, z - 2, x, F + 2, z - 2, A); t.fill(x, F + 1, z - 2, x, F + 2, z - 2, p['crack'])
            t.chest(x - 1, F + 1, z, sid + '_secret'); t.chest(x + 1, F + 1, z, sid + '_secret')
        else:
            t.spawner(x, F + 1, z, S['mobs'][k % 3])
            t.chest(x + 2, F + 1, z + 1, sid)
        mob_at(t, S, x + 3, F + 1, z - 2, k)
    if p.get('overlay'):
        t.scatter(2, 2, W - 3, D - 3, F + 1, p['overlay'], p.get('ovp', 0.04))
    return t


# ------------------------------------------------------------------ VILLAGE
def village(S):
    p, W, F, sid = S['p'], S['w'], S['F'], S['id']
    c = W // 2
    t = T(W, F + 16, W, 'minecraft:air', S['seed'])
    A = t.A
    t.disc(c, c, 10, F - 1, 'minecraft:gravel'); t.disc(c, c, 10, F, 'minecraft:dirt_path')
    t.fill(c - 1, F + 1, c - 1, c + 1, F + 1, c + 1, 'minecraft:cobblestone')  # well
    t.fill(c, F + 1, c, c, F + 1, c, 'minecraft:water')
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.4
        hx, hz = c + int(21 * math.cos(a)) - 4, c + int(21 * math.sin(a)) - 4
        t.fill(hx, F - 3, hz, hx + 8, F - 1, hz + 8, 'minecraft:cobblestone')
        t.box(hx, F, hz, hx + 8, F + 5, hz + 8, p['wall'], A)
        t.fill(hx, F, hz, hx + 8, F, hz + 8, p['floor'])
        for cxn, czn in [(hx, hz), (hx + 8, hz), (hx, hz + 8), (hx + 8, hz + 8)]:
            t.fill(cxn, F + 1, czn, cxn, F + 5, czn, p['log'])
        for i in range(5):
            t.fill(hx - 1, F + 6 + i, hz + i, hx + 9, F + 6 + i, hz + 8 - i, p['roof'])
        if abs(hx + 4 - c) > abs(hz + 4 - c):
            dx0 = hx + 8 if hx < c else hx
            t.fill(dx0, F + 1, hz + 3, dx0, F + 2, hz + 3, A)
        else:
            dz0 = hz + 8 if hz < c else hz
            t.fill(hx + 3, F + 1, dz0, hx + 3, F + 2, dz0, A)
        t.set(hx + 4, F + 4, hz + 4, 'minecraft:lantern')
        t.set(hx + 1, F + 1, hz + 1, 'minecraft:crafting_table')
        t.chest(hx + 7, F + 1, hz + 7, sid, 'north')
        mob_at(t, S, hx + 4, F + 1, hz + 4, k)
        if k % 3 == 0:
            t.spawner(hx + 2, F + 1, hz + 6, S['mobs'][1])
    # town hall + cellar
    hx, hz = c - 8, 4
    t.box(hx, F, hz, hx + 16, F + 8, hz + 12, p['wall'], A)
    t.fill(hx, F, hz, hx + 16, F, hz + 12, p['floor'])
    t.fill(hx, F + 8, hz, hx + 16, F + 8, hz + 12, p['roof'])
    t.fill(c - 1, F + 1, hz + 12, c + 1, F + 4, hz + 12, A)
    for x in (hx + 3, hx + 13):
        for z in (hz + 3, hz + 9):
            t.fill(x, F + 1, z, x, F + 7, z, p['log'])
    t.set(c, F + 7, hz + 6, 'minecraft:lantern')
    mini_at(t, S, c + 4, F + 1, hz + 6)
    t.chest(hx + 15, F + 1, hz + 1, sid + '_secret', 'west')
    sx, sz = c - 6, hz + 2
    t.box(sx - 1, F - 8, sz - 1, sx + 1, F - 1, sz + 1, p['cellar'], A)
    t.fill(sx, F - 7, sz, sx, F, sz, A)
    t.ladder(sx, F - 7, F, sz, 'north')
    t.fill(sx + 1, F - 7, sz, sx + 1, F - 6, sz, A)
    t.box(c - 4, F - 8, hz + 1, c + 10, F - 1, hz + 11, p['cellar'], A)
    t.fill(c - 4, F - 8, hz + 1, c + 10, F - 8, hz + 11, p['cellar'])
    t.fill(c - 4, F - 7, sz, c - 4, F - 6, sz, A)
    t.mob(c + 3, F - 7, hz + 6, S['boss'])
    t.chest(c + 9, F - 7, hz + 2, sid + '_vault', 'west'); t.chest(c + 9, F - 7, hz + 10, sid + '_vault', 'west')
    t.set(c + 3, F - 2, hz + 6, 'minecraft:lantern')
    t.set(c - 2, F - 2, hz + 3, 'minecraft:lantern')
    t.spawner(c + 6, F - 7, hz + 3, S['mobs'][2])
    return t


# ------------------------------------------------------------------ SHIPS
def ship(S):
    p, W, D, sid = S['p'], S['w'], S['d'], S['id']
    F = 5
    t = T(W, F + 26, D, 'minecraft:water', S['seed'])
    A = t.A

    def hull(ox, oz, L, B, boss):
        y0 = F + 1
        for i in range(L):
            f = i / (L - 1)
            w = int(round(B * math.sqrt(max(0, 1 - (2 * f - 1) ** 6)))) + 1
            for y in range(y0, y0 + 8):
                wy = w * (0.4 + 0.6 * (y - y0) / 7)
                for dx in range(-w, w + 1):
                    ax = abs(dx)
                    if ax > wy:
                        continue
                    if y == y0 + 7:
                        if t.r.random() > 0.06:
                            t.set(ox + dx, y, oz + i, p['deck'])
                    elif ax > wy - 1 or y == y0 or i in (0, L - 1):
                        if t.r.random() > 0.1:
                            t.set(ox + dx, y, oz + i, p['hull'])
                    else:
                        t.set(ox + dx, y, oz + i, A)
        for m in (L // 3, 2 * L // 3):
            t.fill(ox, y0 + 8, oz + m, ox, y0 + 22, oz + m, 'minecraft:dark_oak_log')
            t.fill(ox - 4, y0 + 19, oz + m, ox + 4, y0 + 19, oz + m, 'minecraft:dark_oak_log[axis=x]')
            for x in range(ox - 4, ox + 5):
                for y in range(y0 + 12, y0 + 19):
                    if t.r.random() < 0.6 and x != ox:
                        t.set(x, y, oz + m + 1, 'minecraft:white_wool')
        if boss:
            cz = oz + L - 9
            t.box(ox - 3, y0 + 8, cz, ox + 3, y0 + 12, cz + 7, p['hull'], A)
            t.fill(ox, y0 + 8, cz, ox, y0 + 10, cz, A)
            t.mob(ox, y0 + 8, cz + 3, S['boss'])
            t.chest(ox - 2, y0 + 8, cz + 6, sid + '_vault', 'north'); t.chest(ox + 2, y0 + 8, cz + 6, sid + '_vault', 'north')
        return y0
    y0 = hull(22, 4, 44, 6, True)
    for k, z in enumerate((14, 22, 30)):
        t.chest(22 + (k % 2) * 3 - 1, y0 + 1, oz := 4 + z, sid, 'south')
        t.spawner(22 - (k % 2) * 3, y0 + 1, 4 + z + 2, S['mobs'][k])
    t.chest(22, y0 + 1, 4 + 8, sid + '_secret')
    mini_at(t, S, 22, y0 + 1, 4 + 18)
    hull(56, 12, 28, 4, False)
    t.chest(56, y0 + 1, 12 + 12, sid, 'south'); t.chest(55, y0 + 1, 12 + 16, sid + '_secret', 'south')
    t.spawner(57, y0 + 1, 12 + 8, S['mobs'][1])
    for k in range(4):
        mob_at(t, S, 22 + (k - 2), y0 + 8, 4 + 12 + k * 4, k)
    return t


ARCH = {'dungeon': dungeon, 'pyramid': pyramid, 'tree': tree, 'floating': floating,
        'cavern': cavern, 'village': village, 'ship': ship}
