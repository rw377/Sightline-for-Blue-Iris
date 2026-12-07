#!/usr/bin/env python3
"""Demo Blue Iris server for Sightline's README screenshots.

Usage: python3 demo_blueiris.py <www-dir> [port]      Sign in as demo / demo.
Drawn (cartoon) camera scenes with a camera-style date overlay; no real footage, no personal names.
Cameras: Front Door, Driveway, Backyard (32:9 panorama), Garage, Side Yard (offline), Porch (portrait).
"""
import hashlib, http.server, io, json, math, os, random, socketserver, sys, time, urllib.parse
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8812
USER, PASS = "demo", "demo"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# id, name, w, h, groups
CAMS = [("FrontDoor", "Front Door", 1920, 1080, "Outdoor"), ("Driveway", "Driveway", 2560, 1440, "Outdoor"),
        ("Backyard", "Backyard", 3840, 1080, "Outdoor"), ("Garage", "Garage", 1920, 1080, "Indoor"),
        ("SideYard", "Side Yard", 1920, 1080, "Outdoor"), ("Porch", "Porch", 1080, 1920, "Indoor")]
CMAP = {c[0]: c for c in CAMS}
OFFLINE = {"SideYard"}
GROUPS = {"index": [c[0] for c in CAMS], "Outdoor": [c[0] for c in CAMS if c[4] == "Outdoor"], "Indoor": [c[0] for c in CAMS if c[4] == "Indoor"]}

NOW = int(time.time())
P, V, A, DLV = 1 << 26, 1 << 27, 1 << 31, 0
# today's alerts, newest first (seconds ago, camera, memo, flags, length s, actors)
SCRIPT = [
    (95, "FrontDoor", "dog:88%", 0, 8, ["dog"]),
    (130, "Driveway", "person:90%", P, 8, ["person", "carparked"]),
    (1500, "Driveway", "person:87%,car:71%", P | V, 36, ["person", "redcar", "carparked"]),
    (4900, "FrontDoor", "dog:76%", 0, 22, ["dog"]),
    (9300, "Driveway", "ups:88%,truck:74%", V, 40, ["ups", "carparked"]),
    (15900, "Backyard", "bear:77%", A | 2 | 4, 15, ["bear"]),
    (19800, "Driveway", "car:79%", V, 12, ["redcar", "carparked"]),
    (23500, "Porch", "person:93%", P, 18, ["person", "package"]),
    (27300, "Backyard", "dog:84%", 0, 30, ["dog"]),
    (31000, "FrontDoor", "person:89%", P, 14, ["person"]),
    (36200, "Garage", "person:82%", P, 25, ["person", "carparked"]),
    (40100, "Backyard", "dog:81%", 0, 19, ["dog"]),
]
random.seed(4)
labels = [("person:%d%%", P, ["person"]), ("dog:%d%%", 0, ["dog"]), ("car:%d%%", V, ["redcar"]), ("", 0, [])]
for k in range(140):                                 # older days
    ago = 43000 + k * 2400 + random.randint(0, 1500)
    cam = ["FrontDoor", "Driveway", "Backyard", "Porch", "Garage"][k % 5]
    memo, fl, act = labels[k % 4]
    SCRIPT.append((ago, cam, memo % random.randint(70, 95) if memo else "", fl, random.randint(8, 40), act + (["carparked"] if cam in ("Driveway", "Garage") else [])))
ALERTS, CLIPS = [], []
for i, (ago, cam, memo, fl, ln, act) in enumerate(SCRIPT):
    t = NOW - ago
    clip = "@%d.bvr" % (700000 + i)
    CLIPS.append({"camera": cam, "path": clip, "date": t - 4, "msec": (ln + 8) * 1000, "filesize": "%d sec" % (ln + 8), "color": 0, "flags": 0})
    ALERTS.append({"camera": cam, "path": "@%d" % (40000 + i), "clip": clip, "offset": 4000, "date": t, "memo": memo, "flags": fl,
                   "filesize": "%d sec" % ln, "res": "", "color": 0, "_act": act, "_len": ln})
for k in range(12):                                  # motion-only recordings (no alert), for All clips
    t = NOW - 2100 - k * 3700
    CLIPS.append({"camera": ["Backyard", "FrontDoor", "Porch"][k % 3], "path": "@%d.bvr" % (800000 + k), "date": t, "msec": 26000, "filesize": "26 sec", "color": 0, "flags": 0})
EXPORTS = []


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


# ---------------------------------------------------------------- drawing
def sky(d, W, H, top=0.0, bottom=0.45):
    for y in range(int(H * top), int(H * bottom)):
        f = (y - H * top) / max(1, H * (bottom - top))
        d.line([(0, y), (W, y)], fill=(int(130 + 70 * f), int(170 + 50 * f), int(215 + 25 * f)))


def tree(d, x, y, s, dark=False):
    d.rectangle([x - s * 0.12, y, x + s * 0.12, y + s * 0.9], fill=(92, 64, 42))
    g = (52, 95, 58) if dark else (62, 112, 66)
    for dx, dy, r in ((0, -0.2, 0.62), (-0.4, 0.05, 0.45), (0.42, 0.02, 0.48), (0, 0.25, 0.4)):
        d.ellipse([x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s], fill=g)


def car(d, x, y, s, color):
    d.rounded_rectangle([x, y + s * 0.35, x + s * 2.2, y + s * 0.95], radius=s * 0.18, fill=color)
    d.polygon([(x + s * 0.45, y + s * 0.38), (x + s * 0.7, y), (x + s * 1.55, y), (x + s * 1.85, y + s * 0.38)], fill=color)
    d.polygon([(x + s * 0.6, y + s * 0.33), (x + s * 0.78, y + s * 0.07), (x + s * 1.1, y + s * 0.07), (x + s * 1.1, y + s * 0.33)], fill=(150, 175, 195))
    d.polygon([(x + s * 1.18, y + s * 0.33), (x + s * 1.18, y + s * 0.07), (x + s * 1.5, y + s * 0.07), (x + s * 1.7, y + s * 0.33)], fill=(150, 175, 195))
    for wx in (0.5, 1.7):
        d.ellipse([x + s * (wx - 0.25), y + s * 0.72, x + s * (wx + 0.25), y + s * 1.22], fill=(30, 30, 32))
        d.ellipse([x + s * (wx - 0.11), y + s * 0.86, x + s * (wx + 0.11), y + s * 1.08], fill=(170, 170, 175))


def truck(d, x, y, s):
    d.rectangle([x, y, x + s * 2.0, y + s * 1.1], fill=(110, 78, 44))
    d.rectangle([x + s * 2.0, y + s * 0.35, x + s * 2.6, y + s * 1.1], fill=(110, 78, 44))
    d.rectangle([x + s * 2.1, y + s * 0.45, x + s * 2.5, y + s * 0.7], fill=(150, 175, 195))
    d.text((x + s * 0.55, y + s * 0.35), "BOX", fill=(220, 180, 80), font=font(SANS, int(s * 0.35)))
    for wx in (0.5, 2.2):
        d.ellipse([x + s * (wx - 0.22), y + s * 0.92, x + s * (wx + 0.22), y + s * 1.36], fill=(30, 30, 32))


def person(d, x, y, s, shirt=(70, 92, 150)):
    d.rectangle([x - s * 0.16, y + s * 1.1, x - s * 0.02, y + s * 1.9], fill=(38, 42, 56))
    d.rectangle([x + s * 0.02, y + s * 1.1, x + s * 0.16, y + s * 1.9], fill=(38, 42, 56))
    d.rounded_rectangle([x - s * 0.26, y + s * 0.38, x + s * 0.26, y + s * 1.18], radius=s * 0.08, fill=shirt)
    d.ellipse([x - s * 0.17, y, x + s * 0.17, y + s * 0.36], fill=(222, 178, 140))
    d.chord([x - s * 0.18, y - s * 0.02, x + s * 0.18, y + s * 0.26], 180, 360, fill=(80, 52, 36))


def dog(d, x, y, s, col=(204, 152, 92), dark=False):
    c = (58, 42, 34) if dark else col
    d.ellipse([x, y + s * 0.2, x + s * 1.1, y + s * 0.62], fill=c)
    if not dark:
        d.ellipse([x + s * 0.25, y + s * 0.26, x + s * 0.65, y + s * 0.5], fill=(150, 98, 60))
    for lx in (0.15, 0.3, 0.75, 0.9):
        d.rectangle([x + s * lx, y + s * 0.5, x + s * (lx + 0.09), y + s * 0.9], fill=c)
    d.ellipse([x + s * 0.88, y, x + s * 1.3, y + s * 0.38], fill=c)
    d.polygon([(x + s * 0.95, y + s * 0.06), (x + s * 1.02, y - s * 0.2), (x + s * 1.1, y + s * 0.04)], fill=(150, 98, 60) if not dark else c)
    d.ellipse([x + s * 1.18, y + s * 0.14, x + s * 1.38, y + s * 0.3], fill=(150, 98, 60) if not dark else c)
    d.line([(x + s * 0.02, y + s * 0.35), (x - s * 0.3, y + s * 0.1)], fill=c, width=max(2, int(s * 0.08)))


def bear(d, x, y, s):
    c = (52, 38, 30)
    d.ellipse([x, y + s * 0.15, x + s * 1.4, y + s * 0.85], fill=c)
    for lx in (0.1, 0.35, 0.9, 1.15):
        d.rectangle([x + s * lx, y + s * 0.7, x + s * (lx + 0.16), y + s * 1.05], fill=c)
    d.ellipse([x + s * 1.15, y, x + s * 1.65, y + s * 0.48], fill=c)
    d.ellipse([x + s * 1.2, y - s * 0.06, x + s * 1.34, y + s * 0.1], fill=c)
    d.ellipse([x + s * 1.5, y + s * 0.2, x + s * 1.72, y + s * 0.38], fill=(96, 72, 56))


def scene(cam, actors, phase):
    """Draw one frame. phase 0..1 moves the actors across their path."""
    W, H = (1920, 540) if cam == "Backyard" else (540, 960) if cam == "Porch" else (960, 540)
    im = Image.new("RGB", (W, H), (60, 60, 60)); d = ImageDraw.Draw(im)
    if cam == "FrontDoor":
        d.rectangle([0, 0, W, H], fill=(214, 206, 186))
        for y in range(0, int(H * 0.72), 18):
            d.line([(0, y), (W, y)], fill=(198, 190, 170), width=2)
        d.rectangle([W * 0.44, H * 0.12, W * 0.56, H * 0.72], fill=(240, 240, 236))
        d.rectangle([W * 0.455, H * 0.14, W * 0.545, H * 0.72], fill=(30, 52, 92))
        d.ellipse([W * 0.53, H * 0.43, W * 0.54, H * 0.45], fill=(210, 180, 90))
        for wx in (0.16, 0.7):
            d.rectangle([W * wx, H * 0.18, W * (wx + 0.14), H * 0.44], fill=(240, 240, 236))
            d.rectangle([W * (wx + 0.01), H * 0.2, W * (wx + 0.13), H * 0.42], fill=(70, 100, 130))
            d.line([(W * (wx + 0.07), H * 0.2), (W * (wx + 0.07), H * 0.42)], fill=(240, 240, 236), width=4)
            d.line([(W * (wx + 0.01), H * 0.31), (W * (wx + 0.13), H * 0.31)], fill=(240, 240, 236), width=4)
        d.rectangle([0, H * 0.72, W, H], fill=(86, 130, 70))
        d.polygon([(W * 0.43, H * 0.72), (W * 0.57, H * 0.72), (W * 0.66, H), (W * 0.34, H)], fill=(170, 165, 155))
        for bx in (0.05, 0.14, 0.24, 0.7, 0.8, 0.9):
            d.ellipse([W * bx, H * 0.62, W * (bx + 0.11), H * 0.8], fill=(58, 104, 60))
    elif cam == "Driveway":
        sky(d, W, H, 0, 0.62)
        d.rectangle([W * 0.26, H * 0.2, W, H * 0.62], fill=(205, 198, 180))
        d.polygon([(W * 0.2, H * 0.21), (W * 0.32, H * 0.06), (W, H * 0.06), (W, H * 0.21)], fill=(72, 70, 76))
        d.rectangle([W * 0.42, H * 0.27, W * 0.78, H * 0.62], fill=(236, 234, 228))
        for k in range(1, 6):
            d.line([(W * 0.43, H * (0.27 + k * 0.06)), (W * 0.77, H * (0.27 + k * 0.06))], fill=(205, 203, 196), width=3)
        d.rectangle([0, H * 0.62, W, H], fill=(84, 128, 66))
        d.polygon([(W * 0.38, H * 0.62), (W * 0.82, H * 0.62), (W * 0.98, H), (W * 0.15, H)], fill=(88, 88, 92))
        tree(d, W * 0.1, H * 0.25, H * 0.34)
    elif cam == "Backyard":
        sky(d, W, H, 0, 0.42)
        for k in range(14):
            tree(d, W * (0.03 + k * 0.073), H * 0.16, H * (0.22 + 0.04 * (k % 3)), dark=k % 2 == 0)
        d.rectangle([0, H * 0.42, W, H * 0.62], fill=(150, 110, 74))
        for x in range(0, W, 22):
            d.line([(x, H * 0.42), (x, H * 0.62)], fill=(122, 88, 58), width=3)
        d.rectangle([0, H * 0.62, W, H], fill=(86, 134, 68))
        d.rectangle([W * 0.78, H * 0.36, W * 0.88, H * 0.66], fill=(150, 64, 52))
        d.polygon([(W * 0.77, H * 0.37), (W * 0.83, H * 0.24), (W * 0.89, H * 0.37)], fill=(110, 58, 50))
        d.rectangle([W * 0.815, H * 0.48, W * 0.845, H * 0.66], fill=(88, 40, 34))
        d.ellipse([W * 0.08, H * 0.74, W * 0.2, H * 0.88], fill=(112, 100, 80))
        for k in range(6):
            d.ellipse([W * (0.3 + k * 0.09), H * (0.7 + 0.05 * (k % 2)), W * (0.33 + k * 0.09), H * (0.73 + 0.05 * (k % 2))], fill=(96, 146, 74))
    elif cam == "Garage":
        d.rectangle([0, 0, W, H], fill=(150, 150, 152))
        d.rectangle([0, H * 0.72, W, H], fill=(118, 118, 122))
        for sx in (0.05, 0.24):
            for sy in (0.18, 0.36, 0.54):
                d.rectangle([W * sx, H * sy, W * (sx + 0.16), H * (sy + 0.02)], fill=(96, 96, 100))
            d.rectangle([W * sx, H * 0.16, W * (sx + 0.01), H * 0.72], fill=(96, 96, 100))
            d.rectangle([W * (sx + 0.15), H * 0.16, W * (sx + 0.16), H * 0.72], fill=(96, 96, 100))
            for k in range(3):
                d.rectangle([W * (sx + 0.02 + k * 0.045), H * 0.29, W * (sx + 0.055 + k * 0.045), H * 0.36], fill=[(160, 110, 70), (90, 110, 150), (170, 160, 120)][k])
        d.rectangle([W * 0.72, H * 0.1, W * 0.94, H * 0.62], fill=(70, 70, 74))
    elif cam == "SideYard":
        d.rectangle([0, 0, W, H], fill=(30, 30, 30))
    elif cam == "Porch":
        d.rectangle([0, 0, W, H], fill=(196, 188, 170))
        d.rectangle([W * 0.3, H * 0.12, W * 0.7, H * 0.62], fill=(236, 234, 228))
        d.rectangle([W * 0.33, H * 0.14, W * 0.67, H * 0.62], fill=(128, 34, 38))
        d.ellipse([W * 0.6, H * 0.38, W * 0.63, H * 0.4], fill=(210, 180, 90))
        d.rectangle([0, H * 0.62, W, H], fill=(150, 112, 80))
        for y in range(int(H * 0.62), H, 34):
            d.line([(0, y), (W, y)], fill=(128, 94, 66), width=3)
        d.rectangle([W * 0.3, H * 0.66, W * 0.7, H * 0.74], fill=(96, 76, 60))
        d.ellipse([W * 0.05, H * 0.5, W * 0.25, H * 0.64], fill=(60, 110, 62))
        d.rectangle([W * 0.1, H * 0.6, W * 0.2, H * 0.68], fill=(120, 72, 52))
    # actors
    for a in actors:
        if a == "carparked":
            if cam == "Driveway": car(d, W * 0.44, H * 0.58, H * 0.17, (30, 58, 110))
            if cam == "Garage": car(d, W * 0.44, H * 0.45, H * 0.2, (196, 198, 202))
        elif a == "redcar":
            car(d, W * (0.12 + 0.2 * phase), H * 0.8, H * 0.12, (150, 34, 36))
        elif a == "ups":
            truck(d, W * (0.5 - 0.15 * phase), H * 0.62, H * 0.17)
        elif a == "person":
            if cam == "Porch": person(d, W * (0.5 + 0.1 * phase), H * 0.38, H * 0.16, (70, 92, 150))
            elif cam == "Garage": person(d, W * (0.35 + 0.1 * phase), H * 0.36, H * 0.2, (150, 70, 60))
            elif cam == "FrontDoor": person(d, W * (0.62 - 0.08 * phase), H * 0.3, H * 0.3)
            else: person(d, W * (0.3 + 0.12 * phase), H * 0.52, H * 0.22)
        elif a == "dog":
            if cam == "Backyard": dog(d, W * (0.2 + 0.25 * phase), H * 0.62, H * 0.15)
            elif cam == "FrontDoor": dog(d, W * (0.62 - 0.25 * phase), H * 0.76, H * 0.15)
            else: dog(d, W * 0.3, H * 0.8, H * 0.1)
        elif a == "bear":
            bear(d, W * (0.45 + 0.1 * phase), H * 0.6, H * 0.18)
        elif a == "package" and cam == "Porch":
            d.rectangle([W * 0.18, H * 0.68, W * 0.36, H * 0.78], fill=(176, 134, 86))
            d.line([(W * 0.27, H * 0.68), (W * 0.27, H * 0.78)], fill=(140, 100, 60), width=4)
    return im.filter(ImageFilter.GaussianBlur(0.9))


def osd(im, cam, t):
    d = ImageDraw.Draw(im); W, H = im.size
    f = font(MONO, max(10, int((W if W >= H else W * 1.7) * 0.028)))
    lt = time.localtime(t)
    txt = time.strftime("%m-%d-%Y %a %H:%M:%S", lt)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        d.text((W * 0.03 + dx, H * 0.035 + dy), txt, fill=(20, 20, 20), font=f)
    d.text((W * 0.03, H * 0.035), txt, fill=(245, 245, 245), font=f)
    name = CMAP[cam][1]
    tw = d.textlength(name, font=f)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        d.text((W * 0.97 - tw + dx, H * 0.92 + dy), name, fill=(20, 20, 20), font=f)
    d.text((W * 0.97 - tw, H * 0.92), name, fill=(245, 245, 245), font=f)


def actors_at(cam, t):
    """Actors on camera at time t (alerts in progress), plus parked cars."""
    for a in ALERTS:
        if a["camera"] == cam and a["date"] - 4 <= t <= a["date"] + a["_len"] + 4 and a["_act"]:
            return tuple(a["_act"]), min(1.0, max(0.0, (t - a["date"] + 4) / (a["_len"] + 8)))
    return (("carparked",) if cam in ("Driveway", "Garage") else ()), 0.0


@lru_cache(maxsize=512)
def frame_cached(cam, acts, ph, t, w, h):
    im = scene(cam, acts, ph / 10).resize((max(16, int(w)), max(9, int(h))), Image.LANCZOS)
    osd(im, cam, t)
    b = io.BytesIO(); im.save(b, "JPEG", quality=86); return b.getvalue()


def frame(cam, t, w, h=None):
    c = CMAP[cam]
    if not h: h = w * c[3] / c[2]
    acts, ph = actors_at(cam, t)
    return frame_cached(cam, acts, round(ph * 10), int(t), int(w), int(h))


def group_frame(gid, t, out_w):
    mem = GROUPS[gid]; cols = 3 if len(mem) > 4 else 2; rows = (len(mem) + cols - 1) // cols
    W, H = cols * 640, rows * 360
    im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im); bf = font(SANS, 15)
    for i, cam in enumerate(mem):
        x1, y1 = (i % cols) * 640, (i // cols) * 360
        if cam in OFFLINE:
            d.rectangle([x1 + 4, y1 + 22, x1 + 636, y1 + 356], fill=(34, 34, 34)); d.text((x1 + 290, y1 + 40), "No video", fill=(200, 200, 200), font=bf)
        else:
            c = CMAP[cam]; cw, ch = 632, 334
            sub = Image.open(io.BytesIO(frame(cam, t, 640))).convert("RGB")
            sc = min(cw / sub.width, ch / sub.height); sub = sub.resize((int(sub.width * sc), int(sub.height * sc)))
            im.paste(sub, (x1 + 4 + (cw - sub.width) // 2, y1 + 22 + (ch - sub.height) // 2))
        for k in range(18): d.line([(x1 + 4, y1 + 4 + k), (x1 + 636, y1 + 4 + k)], fill=(40 + k, 64 + k, 96 + k))
        d.text((x1 + 10, y1 + 4), CMAP[cam][1], fill=(225, 230, 238), font=bf)
    ow = max(160, min(1920, int(out_w))); im = im.resize((ow, int(ow * H / W)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=84); return b.getvalue()


def glayout(gid):
    mem = GROUPS[gid]; cols = 3 if len(mem) > 4 else 2; rows = (len(mem) + cols - 1) // cols
    return cols * 640, rows * 360, [[(i % cols) * 640, (i // cols) * 360, (i % cols + 1) * 640, (i // cols + 1) * 360] for i in range(len(mem))]


class Srv(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def j(self, obj):
        return self.send(200, json.dumps(obj).encode(), "application/json")

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        a = json.loads(self.rfile.read(n) or b"{}"); cmd = a.get("cmd")
        if cmd == "login":
            if a.get("session") == "demosession" and not a.get("response"):
                return self.j({"result": "success", "session": "demosession", "data": {"system name": "Home", "version": "5.9.9.2", "admin": True}})
            if not a.get("response"):
                return self.j({"result": "fail", "session": "d123"})
            want = hashlib.md5(("%s:%s:%s" % (USER, a.get("session"), PASS)).encode()).hexdigest()
            if a.get("response") == want:
                return self.j({"result": "success", "session": "demosession", "data": {"system name": "Home", "version": "5.9.9.2", "admin": True, "user": USER}})
            return self.j({"result": "fail", "data": {"reason": "Invalid login"}})
        if a.get("session") != "demosession":
            return self.j({"result": "fail", "data": {"reason": "Invalid session"}})
        now = time.time()
        for k, ago in ((0, 6), (1, 14)):              # the two newest alerts are always happening "now" (tile labels, pop-ups)
            ALERTS[k]["date"] = int(now) - ago; CLIPS[k]["date"] = ALERTS[k]["date"] - 4
        if cmd == "camlist":
            data = []
            for gid, name in (("index", "+All cameras"), ("Outdoor", "+Outdoor"), ("Indoor", "+Indoor")):
                gw, gh, rects = glayout(gid)
                data.append({"optionValue": gid, "optionDisplay": name, "group": GROUPS[gid], "isEnabled": True, "width": gw, "height": gh, "rects": rects})
            for c in CAMS:
                trig = c[0] in ("FrontDoor", "Driveway")
                data.append({"optionValue": c[0], "optionDisplay": c[1], "isEnabled": True, "isOnline": c[0] not in OFFLINE, "webcast": True,
                             "width": c[2], "height": c[3], "FPS": 15, "BPS": 350000, "hidden": False, "audio": True, "ptz": False,
                             "isTriggered": trig, "isAlerting": trig, "isMotion": trig})
            return self.j({"result": "success", "data": data})
        if cmd == "alertlist":
            cam = a.get("camera", "index"); s0, s1 = a.get("startdate", 0), a.get("enddate", 1e12)
            mem = set(GROUPS.get(cam, [cam]))
            out = [{k: v for k, v in x.items() if not k.startswith("_")} for x in ALERTS if x["camera"] in mem and s0 <= x["date"] <= s1]
            return self.j({"result": "success", "data": sorted(out, key=lambda x: -x["date"])[:100]})
        if cmd == "cliplist":
            cam = a.get("camera", "index"); s0, s1 = a.get("startdate", 0), a.get("enddate", 1e12); mem = set(GROUPS.get(cam, [cam]))
            out = [x for x in CLIPS if x["camera"] in mem and x["date"] <= s1 and x["date"] + x["msec"] / 1000 >= s0]
            return self.j({"result": "success", "data": sorted(out, key=lambda x: -x["date"])})
        if cmd == "timeline":
            cam = a.get("camera"); s0, s1, mpp = a.get("startdate", 0), a.get("enddate", 0), a.get("msecpp", 1000)
            mem = set(GROUPS.get(cam, [cam]))
            clips = [{"x1": 0, "x2": int((s1 - s0) * 1000 / mpp)}]
            als = [{"x1": int((x["date"] - s0) * 1000 / mpp), "x2": int((x["date"] + x["_len"] - s0) * 1000 / mpp), "type": x["flags"]}
                   for x in ALERTS if x["camera"] in mem and s0 <= x["date"] <= s1]
            return self.j({"result": "success", "data": {"clips": clips, "alerts": als}})
        if cmd == "export":
            if a.get("path"): return self.j({"result": "success", "data": {"path": "@ex1", "uri": "x.mp4"}})
            return self.j({"result": "success", "data": [{"path": "@ex1", "status": "done", "uri": "x.mp4", "progress": 100}]})
        if cmd in ("status", "update", "ptz", "logout"):
            return self.j({"result": "success", "data": {"profile": 1, "signal": 1}})
        if cmd == "log":
            return self.j({"result": "success", "data": []})
        return self.j({"result": "fail", "data": {"reason": "unknown"}})

    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = urllib.parse.parse_qs(u.query)
        p = urllib.parse.unquote(u.path).lstrip("/"); parts = p.split("/")
        w = float((q.get("w") or ["960"])[0]); h = q.get("h"); h = float(h[0]) if h else None
        if parts[0] in ("image", "time") and len(parts) > 1:
            t = int((q.get("pos") or ["0"])[0]) / 1000 if parts[0] == "time" else time.time()
            if parts[1] in GROUPS: return self.send(200, group_frame(parts[1], t, w), "image/jpeg")
            if parts[1] in OFFLINE or parts[1] not in CMAP: return self.send(503, b"offline", "text/plain")
            return self.send(200, frame(parts[1], t, w, h), "image/jpeg")
        if parts[0] == "thumbs":
            rid = parts[1].lstrip("@").split(".")[0]
            it = next((x for x in ALERTS if x["path"] == "@" + rid), None) or next((x for x in CLIPS if x["path"].startswith("@" + rid + ".")), None)
            if not it: return self.send(404, b"", "text/plain")
            t = it["date"] + (it.get("_len", 10) * 0.5 if "_len" in it else 6)
            return self.send(200, frame(it["camera"], t, 320), "image/jpeg")
        if parts[0] == "file" and len(parts) > 2:
            clip = parts[2]
            if "speed" in q: return self.send(415, b"", "text/plain")
            c = next((x for x in CLIPS if x["path"] == clip), None)
            if not c: return self.send(404, b"", "text/plain")
            t = c["date"] + int((q.get("time") or ["0"])[0]) / 1000
            return self.send(200, frame(c["camera"], t, w, h), "image/jpeg")
        if parts[0] in ("video", "clips", "alerts"):
            return self.send(415, b"", "text/plain")
        fp = os.path.join(ROOT, p or "sightline.htm")
        if os.path.isfile(fp):
            body = open(fp, "rb").read()
            if fp.endswith(".htm"): body = body.replace(b"%%SYSNAME%%", b"Home")
            ct = "text/html" if fp.endswith(".htm") else "application/javascript" if fp.endswith(".js") else "application/json" if fp.endswith(".json") else "image/png"
            return self.send(200, body, ct)
        return self.send(404, b"not found", "text/plain")


if __name__ == "__main__":
    Srv(("127.0.0.1", PORT), H).serve_forever()
