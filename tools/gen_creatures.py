#!/usr/bin/env python3
import os, random, struct, zlib, colorsys, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = 16

ELEMENTS = ["Fire", "Water", "Leaf", "Volt", "Rock", "Ghost", "Ice", "Sky"]
PAL = {
    "Fire":  [(70, 22, 18), (240, 110, 50), (190, 60, 40), (255, 210, 90), (255, 80, 80)],
    "Water": [(15, 32, 75), (70, 150, 240), (40, 92, 190), (170, 225, 255), (255, 150, 180)],
    "Leaf":  [(20, 52, 26), (100, 200, 90), (50, 140, 70), (220, 240, 140), (255, 140, 160)],
    "Volt":  [(75, 52, 10), (250, 220, 60), (205, 155, 30), (255, 250, 195), (255, 90, 70)],
    "Rock":  [(48, 36, 26), (175, 145, 112), (122, 96, 76), (218, 198, 162), (230, 120, 110)],
    "Ghost": [(32, 20, 58), (150, 110, 210), (100, 70, 160), (222, 192, 255), (255, 120, 200)],
    "Ice":   [(30, 62, 95), (185, 232, 250), (118, 188, 225), (255, 255, 255), (255, 160, 190)],
    "Sky":   [(52, 56, 72), (246, 246, 240), (188, 194, 212), (130, 190, 250), (255, 150, 150)],
}
EYE_WHITE, PUPIL = (255, 255, 255), (22, 22, 32)

CREATURES = [
    ("Puddlop", "Water", 0), ("Emberkin", "Fire", 0), ("Mossling", "Leaf", 0),
    ("Zapkit", "Volt", 0), ("Pebblo", "Rock", 0), ("Wispet", "Ghost", 0),
    ("Frostub", "Ice", 0), ("Fluffin", "Sky", 0), ("Blobbit", "Water", 0),
    ("Cindrop", "Fire", 0), ("Sproutle", "Leaf", 0), ("Boltkin", "Volt", 0),
    ("Rumbit", "Rock", 0), ("Gloomp", "Ghost", 0), ("Snowbun", "Ice", 0),
    ("Featherby", "Sky", 0), ("Bubblefin", "Water", 0), ("Ashmouse", "Fire", 0),
    ("Thornip", "Leaf", 0), ("Fizzlet", "Volt", 0), ("Crumbo", "Rock", 0),
    ("Shadeling", "Ghost", 0), ("Chillo", "Ice", 0), ("Breezle", "Sky", 0),
    ("Tidalope", "Water", 1), ("Blazehorn", "Fire", 1), ("Fernox", "Leaf", 1),
    ("Voltaroo", "Volt", 1), ("Bouldash", "Rock", 1), ("Spookle", "Ghost", 1),
    ("Glacimo", "Ice", 1), ("Galewing", "Sky", 1), ("Coralux", "Water", 1),
    ("Magmole", "Fire", 1), ("Vinewhisk", "Leaf", 1), ("Sparkfang", "Volt", 1),
    ("Granitusk", "Rock", 1), ("Murkmoth", "Ghost", 1), ("Icicrest", "Ice", 1),
    ("Zephyrix", "Sky", 1), ("Dewdrake", "Water", 1), ("Pyrocub", "Fire", 1),
    ("Abyssail", "Water", 2), ("Infernova", "Fire", 2), ("Elderoak", "Leaf", 2),
    ("Thunderion", "Volt", 2), ("Titanstone", "Rock", 2), ("Nightveil", "Ghost", 2),
    ("Auroraith", "Ice", 2), ("Celestorm", "Sky", 2),

    ("Splashkin", "Water", 0), ("Sizzlet", "Fire", 0), ("Budlet", "Leaf", 0),
    ("Staticat", "Volt", 0), ("Gravelump", "Rock", 0), ("Boolet", "Ghost", 0),
    ("Frostling", "Ice", 0), ("Puffkin", "Sky", 0), ("Drizzlet", "Water", 0),
    ("Charbit", "Fire", 0), ("Cloverkin", "Leaf", 0), ("Buzzlet", "Volt", 0),
    ("Cobblet", "Rock", 0), ("Fogling", "Ghost", 0), ("Sleetkit", "Ice", 0),
    ("Cloudlet", "Sky", 0), ("Puddlepup", "Water", 0), ("Flickit", "Fire", 0),
    ("Acornut", "Leaf", 0), ("Joltbug", "Volt", 0), ("Rocklet", "Rock", 0),
    ("Hauntlet", "Ghost", 0), ("Brrbit", "Ice", 0), ("Flutterkin", "Sky", 0),
    ("Ripplet", "Water", 0), ("Smolderpup", "Fire", 0), ("Twiglet", "Leaf", 0),
    ("Ampling", "Volt", 0), ("Slatebug", "Rock", 0), ("Murkling", "Ghost", 0),
    ("Hailpup", "Ice", 0), ("Gustlet", "Sky", 0), ("Kelpup", "Water", 0),
    ("Kindlit", "Fire", 0), ("Leaflop", "Leaf", 0), ("Sparkpup", "Volt", 0),
    ("Dustbun", "Rock", 0), ("Spectrot", "Ghost", 0), ("Icelet", "Ice", 0),
    ("Wingling", "Sky", 0), ("Tidbit", "Water", 0), ("Toastee", "Fire", 0),
    ("Pipsqueed", "Leaf", 0), ("Fuzzwatt", "Volt", 0), ("Pebblepup", "Rock", 0),
    ("Wispurr", "Ghost", 0), ("Chillbug", "Ice", 0), ("Breezekit", "Sky", 0),

    ("Torrentail", "Water", 1), ("Scorchmane", "Fire", 1), ("Bramblepaw", "Leaf", 1),
    ("Arcfang", "Volt", 1), ("Cragmaw", "Rock", 1), ("Gravewing", "Ghost", 1),
    ("Frostfang", "Ice", 1), ("Stratowing", "Sky", 1), ("Brinehorn", "Water", 1),
    ("Emberwolf", "Fire", 1), ("Mosshorn", "Leaf", 1), ("Stormpaw", "Volt", 1),
    ("Quarrock", "Rock", 1), ("Hollowisp", "Ghost", 1), ("Glacimaw", "Ice", 1),
    ("Cyclonix", "Sky", 1), ("Seaspire", "Water", 1), ("Cinderhoof", "Fire", 1),
    ("Petalynx", "Leaf", 1), ("Dynamole", "Volt", 1), ("Slabjaw", "Rock", 1),
    ("Duskfang", "Ghost", 1), ("Snowdrake", "Ice", 1), ("Skyhorn", "Sky", 1),
    ("Gulfin", "Water", 1), ("Flarewing", "Fire", 1), ("Oakguard", "Leaf", 1),
    ("Teslaw", "Volt", 1), ("Shalehorn", "Rock", 1), ("Wraithpaw", "Ghost", 1),
    ("Hailhorn", "Ice", 1), ("Nimbusk", "Sky", 1), ("Tideclaw", "Water", 1),
    ("Lavaback", "Fire", 1), ("Vinelash", "Leaf", 1), ("Voltwing", "Volt", 1),
    ("Gloomtail", "Ghost", 1),

    ("Leviathorn", "Water", 2), ("Sunforge", "Fire", 2), ("Verdantus", "Leaf", 2),
    ("Stormcrown", "Volt", 2), ("Monolithos", "Rock", 2), ("Eclipsera", "Ghost", 2),
    ("Glacieros", "Ice", 2), ("Aetherwing", "Sky", 2), ("Tsunamaw", "Water", 2),
    ("Blazeheart", "Fire", 2), ("Gaiaroot", "Leaf", 2), ("Voltaris", "Volt", 2),
    ("Cragmonarch", "Rock", 2), ("Phantasmor", "Ghost", 2), ("Borealynx", "Ice", 2),
    ("Tempestria", "Sky", 2),
]
FIRST_GEN = 50

BODIES = {
    "blob": (10.0, 5.5, 4.5), "egg": (9.5, 4.6, 5.4), "wide": (10.5, 6.6, 3.9),
    "tall": (9.0, 3.8, 5.9), "round": (9.5, 5.2, 5.2),
}
EXTRA_BODIES = {"pear": (10.0, 4.6, 5.0, 0.35), "acorn": (9.5, 5.0, 5.2, -0.3), "bean": (10.5, 5.8, 4.2, 0.2)}
ALL_BODIES = {**{k: v + (0.0,) for k, v in BODIES.items()}, **EXTRA_BODIES}

TOPS = ["pointy", "round", "bunny", "horns", "antenna", "crest", "sprout", "none"]
EXTRA_TOPS = ["tuft", "flame"]
TOP_BIAS = {
    "Fire": ["pointy", "crest", "horns"], "Water": ["round", "none", "antenna"],
    "Leaf": ["sprout", "round", "pointy"], "Volt": ["pointy", "antenna", "bunny"],
    "Rock": ["horns", "crest", "none"], "Ghost": ["none", "antenna", "horns"],
    "Ice": ["crest", "pointy", "round"], "Sky": ["crest", "round", "bunny"],
}
TOP_BIAS2 = {
    "Fire": ["flame"], "Water": ["tuft"], "Leaf": ["tuft"], "Volt": ["flame"],
    "Rock": ["tuft"], "Ghost": ["flame"], "Ice": ["tuft"], "Sky": ["tuft"],
}
SIDE_BIAS = {"Sky": "wings", "Water": "fins", "Ghost": "none"}


def rgb565(c):
    r, g, b = c
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)


def jitter(c, rng, amt):
    h, l, s = colorsys.rgb_to_hls(*[v / 255 for v in c])
    h = (h + rng.uniform(-amt, amt)) % 1.0
    l = min(0.95, max(0.05, l + rng.uniform(-0.06, 0.06)))
    return tuple(int(round(v * 255)) for v in colorsys.hls_to_rgb(h, l, s))


def make_spec_v1(idx, name, element, tier):
    rng = random.Random(1000 + idx * 7919)
    body = rng.choice(list(BODIES))
    if tier == 2:
        body = rng.choice(["round", "egg", "blob"])
    tops = [rng.choice(TOP_BIAS[element] if rng.random() < 0.75 else TOPS)]
    if tier == 2:
        extra = rng.choice([t for t in TOPS if t not in tops and t not in ("none", "bunny")])
        tops.append(extra)
    side = SIDE_BIAS.get(element) if rng.random() < 0.7 else rng.choice(["arms", "none", "fins"])
    if tier == 2 and side in (None, "none", "arms"):
        side = "wings"
    side = side or rng.choice(["arms", "none"])
    eyes = rng.choice(["big", "big", "dot", "angry"] + (["cyclops"] if element in ("Ghost", "Rock", "Volt") else []))
    if tier == 2 and eyes == "dot":
        eyes = "angry"
    return {
        "name": name, "element": element, "tier": tier, "body": body, "tops": tops,
        "side": side, "eyes": eyes, "feet": element != "Ghost",
        "belly": rng.random() < 0.8, "spots": rng.random() < 0.3,
        "cheeks": element in ("Fire", "Volt", "Sky", "Leaf") or rng.random() < 0.3,
        "mouth": rng.choice(["smile", "open", "fang", "dot"]),
        "anim": ("flap" if side == "wings" else "sway" if element == "Ghost"
                 else rng.choice(["bounce", "blink", "hopblink"])),
        "rng_seed": idx, "pattern": None,
    }


def make_spec_v2(seed, name, element, tier):
    rng = random.Random(77000 + seed * 104729)
    body = rng.choice(list(ALL_BODIES))
    if tier == 2:
        body = rng.choice(["round", "egg", "blob", "pear", "acorn"])
    all_tops = TOPS + EXTRA_TOPS
    tops = [rng.choice(TOP_BIAS[element] + TOP_BIAS2[element] if rng.random() < 0.7 else all_tops)]
    if tier >= 1 and rng.random() < (1.0 if tier == 2 else 0.35):
        tops.append(rng.choice([t for t in all_tops if t not in tops and t not in ("none", "bunny")]))
    side = SIDE_BIAS.get(element) if rng.random() < 0.6 else rng.choice(["arms", "none", "fins", "wings"])
    if tier == 2 and side in (None, "none", "arms"):
        side = "wings"
    side = side or rng.choice(["arms", "none"])
    eyes = rng.choice(["big", "big", "dot", "angry", "wide"] + (["cyclops"] if element in ("Ghost", "Rock", "Volt") else []))
    if tier == 2 and eyes == "dot":
        eyes = "angry"
    return {
        "name": name, "element": element, "tier": tier, "body": body, "tops": tops,
        "side": side, "eyes": eyes, "feet": element != "Ghost",
        "belly": rng.random() < 0.7, "spots": False,
        "pattern": rng.choice([None, None, "spots", "stripes", "bandit"]),
        "cheeks": element in ("Fire", "Volt", "Sky", "Leaf") or rng.random() < 0.3,
        "mouth": rng.choice(["smile", "open", "fang", "dot"]),
        "anim": ("flap" if side == "wings" else "sway" if element == "Ghost"
                 else rng.choice(["bounce", "blink", "hopblink"])),
        "rng_seed": seed,
    }


def build(spec, frame):
    g = [[0] * N for _ in range(N)]
    mask = [[False] * N for _ in range(N)]
    cy, rx, ry, taper = ALL_BODIES[spec["body"]]
    if spec["tier"] == 2:
        rx += 0.4; ry += 0.3

    def put(x, y, v=True):
        if 0 <= x < N and 0 <= y < N:
            mask[y][x] = v

    def mput(x, y, v=True):
        put(x, y, v); put(N - 1 - x, y, v)

    for y in range(N):
        for x in range(N):
            dyr = (y - cy) / ry
            rxy = rx * (1 + taper * dyr)
            if rxy <= 0:
                continue
            dx, dy = (x - 7.5) / rxy, dyr
            if dx * dx + dy * dy <= 1.0:
                mask[y][x] = True
    top = min(y for y in range(N) if any(mask[y]))
    bottom = max(y for y in range(N) if any(mask[y]))

    accent_cells = []
    for t in spec["tops"]:
        if t == "pointy":
            for i in range(3):
                for w in range(3 - i):
                    mput(4 + w, top - i)
            accent_cells += [(5, top), (10, top)]
        elif t == "round":
            for x, y in [(4, top - 1), (5, top - 1), (4, top - 2), (5, top - 2), (3, top - 1)]:
                mput(x, y)
            accent_cells += [(4, top - 1), (11, top - 1)]
        elif t == "bunny":
            for i in range(5):
                mput(5, top - i); mput(6, top - i)
            accent_cells += [(5, top - 2), (5, top - 3), (10, top - 2), (10, top - 3)]
        elif t == "horns":
            for i, x in enumerate([5, 4, 3]):
                mput(x, top - i)
        elif t == "antenna":
            for i in range(3):
                mput(6, top - i)
            mput(5, top - 3); mput(6, top - 3)
            accent_cells += [(5, top - 3), (10, top - 3)]
        elif t == "crest":
            for i in range(3):
                put(7, top - i); put(8, top - i)
            put(7, top - 3)
            accent_cells += [(7, top - 1), (8, top - 1), (7, top - 2)]
        elif t == "sprout":
            put(7, top - 1); put(7, top - 2); put(8, top - 3); put(9, top - 3); put(6, top - 3); put(5, top - 4)
            accent_cells += [(8, top - 3), (9, top - 3), (6, top - 3), (5, top - 4)]
        elif t == "tuft":
            mput(6, top - 1); mput(7, top - 1); mput(7, top - 2); mput(5, top)
            accent_cells += [(7, top - 1), (8, top - 1)]
        elif t == "flame":
            for i in range(4):
                mput(7, top - i)
            mput(6, top - 1); mput(6, top - 2); mput(5, top - 1)
            accent_cells += [(7, top - 1), (8, top - 1), (7, top - 2), (8, top - 2)]

    mid = int(round(cy))
    side = spec["side"]
    left = min(x for x in range(N) if mask[mid][x])
    if side == "arms":
        mput(left - 1, mid + 1); mput(left - 1, mid + 2)
    elif side == "fins":
        mput(left - 1, mid); mput(left - 1, mid + 1); mput(left - 2, mid + 1)
    elif side == "wings":
        if frame == 0:
            for i in range(4):
                mput(left - 1 - i // 2, mid - i)
                mput(left - 1, mid - i)
            mput(left - 2, mid - 3); mput(left - 3, mid - 3)
        else:
            for i in range(3):
                mput(left - 1 - i, mid + i // 2)
                mput(left - 1, mid + i)
            mput(left - 3, mid + 2)

    if spec["feet"]:
        for x in (4, 5):
            mput(x, bottom + 1)
    else:
        for x in range(0, 16, 3):
            put(x, bottom, False)

    for y in range(N):
        for x in range(N):
            if mask[y][x]:
                g[y][x] = 2
    for y in range(N):
        for x in range(N):
            if mask[y][x]:
                below = y + 1 < N and mask[y + 1][x]
                right = x + 1 < N and mask[y][x + 1]
                if not below or not right:
                    g[y][x] = 3
    if spec["pattern"] == "stripes":
        for y in range(N):
            if (y - int(cy)) % 3 == 0:
                for x in range(N):
                    if g[y][x] == 2:
                        g[y][x] = 3
    if spec["belly"]:
        for y in range(N):
            for x in range(N):
                dx, dy = (x - 7.5) / (rx * 0.55), (y - (cy + ry * 0.35)) / (ry * 0.5)
                if mask[y][x] and dx * dx + dy * dy <= 1.0:
                    g[y][x] = 4
    if spec["spots"] or spec["pattern"] == "spots":
        srng = random.Random(spec["rng_seed"])
        for _ in range(4):
            x, y = srng.randint(3, 6), srng.randint(int(cy - ry * 0.6), int(cy + 1))
            for xx in (x, N - 1 - x):
                if mask[y][xx] and g[y][xx] == 2:
                    g[y][xx] = 3
    for x, y in accent_cells:
        if 0 <= x < N and 0 <= y < N and mask[y][x]:
            g[y][x] = 4
    for y in range(N):
        for x in range(N):
            if mask[y][x]:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < N and 0 <= ny < N) or not mask[ny][nx]:
                        g[y][x] = 1
                        break

    ey = int(round(cy - ry * 0.25))
    blink = frame == 1 and spec["anim"] in ("blink", "hopblink")
    e = spec["eyes"]
    if spec["pattern"] == "bandit":
        for y in (ey, ey + 1):
            for x in range(3, 13):
                if g[y][x] in (2, 3, 4):
                    g[y][x] = 3

    def eye(x0):
        if blink:
            g[ey + 1][x0] = 1; g[ey + 1][x0 + 1] = 1
            return
        if e == "dot":
            g[ey + 1][x0 + 1 if x0 < 8 else x0] = 6
        else:
            g[ey][x0] = 5; g[ey][x0 + 1] = 6; g[ey + 1][x0] = 6; g[ey + 1][x0 + 1] = 6
            if e == "angry":
                g[ey - 1][x0 + (1 if x0 < 8 else 0)] = 1

    if e == "cyclops":
        if blink:
            for x in range(6, 10):
                g[ey + 1][x] = 1
        else:
            for x in range(6, 10):
                g[ey - 1][x] = 1; g[ey + 2][x] = 1
                g[ey][x] = 5; g[ey + 1][x] = 5
            g[ey][7] = 6; g[ey][8] = 6; g[ey + 1][7] = 6; g[ey + 1][8] = 6; g[ey][7] = 5
    elif e == "wide":
        eye(4); eye(10)
    else:
        eye(5); eye(9)
    my = ey + (3 if e == "cyclops" else 2)
    m = spec["mouth"]
    if my < N:
        if m == "smile":
            g[my][7] = 1; g[my][8] = 1
        elif m == "open":
            g[my][7] = 1; g[my][8] = 1; g[my + 1][7] = 7; g[my + 1][8] = 7
        elif m == "fang":
            g[my][7] = 1; g[my][8] = 1; g[my + 1][8] = 5
        else:
            g[my][8] = 1
    if spec["cheeks"]:
        for x in ((3, 12) if e == "wide" else (4, 11)):
            if g[ey + 1][x] in (2, 3, 4):
                g[ey + 1][x] = 7

    if frame == 1 and spec["anim"] in ("bounce", "hopblink"):
        g = [[0] * N] + g[:-1]
    if frame == 1 and spec["anim"] == "sway":
        g = [[0] + row[:-1] for row in g]
    return g


def palette(spec, idx):
    rng = random.Random(500 + idx)
    o, m, s, a, c = PAL[spec["element"]]
    amt = 0.035 if spec["element"] not in ("Sky", "Ice") else 0.01
    if idx >= FIRST_GEN:
        amt *= 2.2
    m2, s2, a2 = jitter(m, rng, amt), jitter(s, rng, amt), jitter(a, rng, amt * 1.5)
    return [(0, 0, 0), o, m2, s2, a2, EYE_WHITE, PUPIL, c]


def pack(g):
    out = []
    for y in range(N):
        for x in range(0, N, 2):
            out.append((g[y][x] << 4) | g[y][x + 1])
    return bytes(out)


def write_png(path, w, h, pixels):
    raw = b"".join(b"\x00" + bytes(v for px in pixels[y * w:(y + 1) * w] for v in px) for y in range(h))
    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def signature(sp):
    base = (sp["body"], tuple(sp["tops"]), sp["side"], sp["eyes"], sp["element"])
    return base if sp["pattern"] is None and not sp.get("v2") else base + (sp["pattern"], sp["mouth"])


def main():
    names = [c[0] for c in CREATURES]
    assert len(names) == len(set(names)), "duplicate creature name"
    specs, sigs = [], set()
    for i, (name, el, tier) in enumerate(CREATURES):
        if i < FIRST_GEN:
            make = lambda seed: make_spec_v1(seed, name, el, tier)
        else:
            make = lambda seed: dict(make_spec_v2(seed, name, el, tier), v2=True)
        sp, bump = make(i), 0
        while signature(sp) in sigs:
            bump += 1
            sp = make(i + 100 * bump if i < FIRST_GEN else i + 1000 * bump)
        sigs.add(signature(sp))
        specs.append(sp)

    frames = [[build(sp, 0), build(sp, 1)] for sp in specs]
    pals = [palette(sp, i) for i, sp in enumerate(specs)]

    lines = ["#pragma once", "#include <Arduino.h>", f"#define NUM_CREATURES {len(specs)}",
             'static const char* const ELEMENT_NAMES[] = {' + ", ".join(f'"{e}"' for e in ELEMENTS) + "};",
             "struct CreatureInfo { const char* name; uint8_t element; uint8_t tier; uint16_t pal[8]; };",
             "static const CreatureInfo CREATURES[NUM_CREATURES] = {"]
    for sp, p in zip(specs, pals):
        lines.append(f'  {{"{sp["name"]}", {ELEMENTS.index(sp["element"])}, {sp["tier"]}, {{'
                     + ", ".join(f"0x{rgb565(c):04X}" for c in p) + "}},")
    lines.append("};")
    lines.append("static const uint8_t SPRITES[NUM_CREATURES][2][128] PROGMEM = {")
    for fr in frames:
        parts = ["{" + ",".join(f"0x{b:02X}" for b in pack(f)) + "}" for f in fr]
        lines.append("  {" + ",\n   ".join(parts) + "},")
    lines.append("};")
    js = {"n": names, "e": [ELEMENTS.index(sp["element"]) for sp in specs],
          "t": [sp["tier"] for sp in specs],
          "p": [["%02x%02x%02x" % c for c in p] for p in pals],
          "s": [[pack(f).hex() for f in fr] for fr in frames]}
    lines.append('static const char WEB_DATA_JS[] PROGMEM = R"JS(window.DM=' + json.dumps(js, separators=(",", ":")) + ';)JS";')
    out_h = os.path.join(ROOT, "firmware", "dicemon", "creatures.h")
    os.makedirs(os.path.dirname(out_h), exist_ok=True)
    with open(out_h, "w") as f:
        f.write("\n".join(lines) + "\n")

    S, cols = 4, 8
    cell_w, cell_h = (N * 2 + 3) * S, (N + 3) * S
    rows = (len(specs) + cols - 1) // cols
    W, H = cols * cell_w, rows * cell_h
    px = [(28, 30, 40)] * (W * H)
    for i, fr in enumerate(frames):
        cx, cy = (i % cols) * cell_w, (i // cols) * cell_h
        for fi, f in enumerate(fr):
            ox = cx + S + fi * (N + 1) * S
            for y in range(N):
                for x in range(N):
                    v = f[y][x]
                    if v:
                        for yy in range(S):
                            for xx in range(S):
                                px[(cy + S + y * S + yy) * W + ox + x * S + xx] = pals[i][v]
    write_png(os.path.join(ROOT, "preview.png"), W, H, px)
    tiers = [sum(1 for c in CREATURES if c[2] == t) for t in range(3)]
    print(f"{len(specs)} creatures  common={tiers[0]} uncommon={tiers[1]} rare={tiers[2]}  unique looks={len(sigs)}")


if __name__ == "__main__":
    main()
