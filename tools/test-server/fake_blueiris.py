#!/usr/bin/env python3
"""A small simulated Blue Iris server for testing Sightline.

Usage: python3 fake_blueiris.py <www-dir> [port]
Sign in as demo / demo. Cameras include a 32:9 panoramic camera, a 4:3 doorbell and a portrait camera.
Pictures are drawn on the fly (camera name, shape, time), so the layout of tiles and thumbnails can be checked.
"""
import hashlib, http.server, io, json, os, random, socketserver, sys, time, urllib.parse
from PIL import Image, ImageDraw, ImageFont

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8811
USER, PASS = "demo", "demo"

# id, name, width, height, colour
CAMS = [("FrontDoor", "Front Door", 1920, 1080, (60, 110, 170)),
        ("Driveway", "Driveway", 2560, 1440, (70, 140, 90)),
        ("BackPano", "Backyard Pano", 3840, 1080, (150, 100, 60)),
        ("Doorbell", "Doorbell", 1600, 1200, (130, 70, 140)),
        ("Garage", "Garage", 1920, 1080, (90, 90, 100)),
        ("Porch", "Porch", 1080, 1920, (40, 120, 130))]
CMAP = {c[0]: c for c in CAMS}
try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
except Exception:
    FONT = ImageFont.load_default()

NOW = int(time.time())
random.seed(7)
MEMOS = ["person:91%", "dog:84%", "car:77%", "person:88%,car:60%", "", "ups:71%"]
ALERTS, CLIPS = [], []
aid = 10000
# triggered recordings: one clip per event, most of them alerts; Garage records continuously (2-hour files)
for k in range(220):
    cam = CAMS[k % 5][0] if k % 7 else "Porch"
    t = NOW - 300 - k * 1150 - random.randint(0, 300)
    clip = "@%d.bvr" % (500000 + k)
    length = random.randint(40, 180)
    if cam != "Garage":
        CLIPS.append({"camera": cam, "path": clip, "date": t - 5, "msec": length * 1000,
                      "filesize": "%d:%02d (%.1f MB)" % (length // 60, length % 60, length * 0.4), "color": 0, "flags": 0, "res": ""})
    if k % 4 != 3:                                   # every 4th recording never became an alert (motion only / cancelled)
        aid += 1
        ALERTS.append({"camera": cam, "path": "@%d" % aid, "clip": clip if cam != "Garage" else "@600001.bvr", "offset": 5000,
                       "date": t, "memo": MEMOS[k % len(MEMOS)], "flags": (1 << 26) if "person" in MEMOS[k % len(MEMOS)] else 0,
                       "filesize": "%d sec" % min(length, 40), "res": "", "color": 0})
for n in range(40):
    st = NOW - NOW % 7200 - n * 7200
    ln = (NOW - st) if n == 0 else 7200
    CLIPS.append({"camera": "Garage", "path": "@%d.bvr" % (600000 + n), "date": st, "msec": ln * 1000,
                  "filesize": "%d:%02d:00 (%.1f GB)" % (ln // 3600, ln % 3600 // 60, ln / 3600 * 1.6), "color": 0, "flags": 0, "res": ""})
# some Blue Iris versions also list alerts in the clip list: those carry a clip field and must be skipped
CLIPS.append({"camera": "FrontDoor", "path": "@%d" % (aid + 1), "clip": "@500000.bvr", "date": NOW - 200, "msec": 9000, "filesize": "9 sec"})
LOG = {"cliplist": [], "export": []}
TRIG, MOVE = {}, {}          # camera -> time its trigger / movement ends (set with /__trigger and /__motion)


def picture(cam, w, h, label=""):
    c = CMAP.get(cam, CAMS[0])
    w = max(32, min(2560, int(w))); h = max(18, min(1920, int(h)))
    im = Image.new("RGB", (w, h), c[4]); d = ImageDraw.Draw(im)
    # a frame and a cross so cropping is easy to spot: every edge is drawn
    d.rectangle([0, 0, w - 1, h - 1], outline=(255, 230, 80), width=max(2, w // 120))
    d.line([0, 0, w, h], fill=(255, 255, 255), width=2); d.line([0, h, w, 0], fill=(255, 255, 255), width=2)
    for x in (0.02, 0.98):
        d.ellipse([w * x - h * 0.06, h * 0.44, w * x + h * 0.06, h * 0.56], fill=(255, 60, 60))
    d.text((w * 0.05, h * 0.06), c[1] + (" " + label if label else ""), fill=(255, 255, 255), font=FONT)
    if MOVE.get(cam, 0) > time.time():           # something moving: a block that crosses the picture every 4 s
        f = (time.time() % 4) / 4; bw = w * 0.16
        d.rectangle([f * (w - bw), h * 0.45, f * (w - bw) + bw, h * 0.8], fill=(240, 240, 240))
    b = io.BytesIO(); im.save(b, "JPEG", quality=80); return b.getvalue()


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
        a = json.loads(self.rfile.read(n) or b"{}")
        cmd = a.get("cmd")
        if cmd == "login":
            if a.get("session") == "goodsession" and not a.get("response"):
                return self.j({"result": "success", "session": "goodsession", "data": {"system name": "Home", "version": "5.8.1.5", "admin": True}})
            if not a.get("response"):
                return self.j({"result": "fail", "session": "s123"})
            want = hashlib.md5(("%s:%s:%s" % (USER, a.get("session"), PASS)).encode()).hexdigest()
            if a.get("response") == want:
                return self.j({"result": "success", "session": "goodsession", "data": {"system name": "Home", "version": "5.8.1.5", "admin": True, "user": USER}})
            return self.j({"result": "fail", "data": {"reason": "Invalid login"}})
        if a.get("session") != "goodsession":
            return self.j({"result": "fail", "data": {"reason": "Invalid session"}})
        if cmd == "camlist":
            ids = [c[0] for c in CAMS]
            rects = [[(i % 3) * 640, (i // 3) * 360, (i % 3 + 1) * 640, (i // 3 + 1) * 360] for i in range(len(ids))]
            data = [{"optionValue": "index", "optionDisplay": "+All cameras", "group": ids, "isEnabled": True, "width": 1920, "height": 720, "rects": rects}]
            for c in CAMS:
                bad = os.environ.get("MOCK_OFF", "")
                data.append({"optionValue": c[0], "optionDisplay": c[1], "isEnabled": True, "isOnline": c[0] not in bad.split(","), "isNoSignal": c[0] + ":ns" in bad.split(","), "webcast": True,
                             "isTriggered": TRIG.get(c[0], 0) > time.time(), "isMotion": max(TRIG.get(c[0], 0), MOVE.get(c[0], 0)) > time.time(),
                             "width": c[2], "height": c[3], "FPS": 15, "BPS": 400000, "hidden": False, "audio": False, "ptz": False})
            return self.j({"result": "success", "data": data})
        if cmd == "alertlist":
            cam = a.get("camera", "index"); s0, s1 = a.get("startdate", 0), a.get("enddate", 1e12)
            out = [x for x in ALERTS if (cam == "index" or x["camera"] == cam) and s0 <= x["date"] <= s1]
            return self.j({"result": "success", "data": sorted(out, key=lambda x: -x["date"])[:100]})
        if cmd == "cliplist":
            LOG["cliplist"].append(a)
            cam = a.get("camera", "index"); s0, s1 = a.get("startdate", 0), a.get("enddate", 1e12)
            out = [x for x in CLIPS if (cam == "index" or x["camera"] == cam) and x["date"] <= s1 and x["date"] + x["msec"] / 1000 >= s0]
            return self.j({"result": "success", "data": sorted(out, key=lambda x: -x["date"])})
        if cmd == "timeline":
            return self.j({"result": "success", "data": {"clips": [], "alerts": []}})
        if cmd == "export":
            LOG["export"].append(a)
            if a.get("path"):
                return self.j({"result": "success", "data": {"path": "@ex1", "uri": "x.mp4"}})
            return self.j({"result": "success", "data": [{"path": "@ex1", "status": "done", "uri": "x.mp4", "progress": 100}]})
        if cmd in ("status", "log", "update", "ptz", "logout"):
            return self.j({"result": "success", "data": {} if cmd != "log" else []})
        return self.j({"result": "fail", "data": {"reason": "unknown command " + str(cmd)}})

    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = urllib.parse.parse_qs(u.query)
        p = urllib.parse.unquote(u.path).lstrip("/")
        if p == "__log":
            return self.j(LOG)
        if p in ("__trigger", "__motion"):
            # /__trigger?cam=Driveway&memo=dog:84%25&secs=15  a new alert now, camera triggered for secs
            # /__motion?cam=Garage&secs=10                     the camera's pictures show movement for secs
            global aid
            cam = (q.get("cam") or ["FrontDoor"])[0]; secs = float((q.get("secs") or ["15"])[0])
            if p == "__motion":
                MOVE[cam] = time.time() + secs
                return self.j({"motion": cam, "until": MOVE[cam]})
            memo = (q.get("memo") or ["person:90%"])[0]; aid += 1
            ALERTS.append({"camera": cam, "path": "@%d" % aid, "clip": "@500000.bvr", "offset": 0, "date": int(time.time()), "memo": memo,
                           "flags": (1 << 26 if "person" in memo else 0) | (1 << 27 if "car" in memo else 0), "filesize": "20 sec", "res": "", "color": 0})
            TRIG[cam] = time.time() + secs
            return self.j({"trigger": cam, "alert": "@%d" % aid})
        parts = p.split("/")
        if parts[0] in ("image", "time") and len(parts) > 1:
            c = CMAP.get(parts[1])
            if not c:
                return self.send(404, b"no", "text/plain")
            w = float((q.get("w") or ["640"])[0]); h = float((q.get("h") or [str(w * c[3] / c[2])])[0])
            return self.send(200, picture(c[0], w, h, "live"), "image/jpeg")
        if parts[0] == "thumbs":
            rid = parts[1].lstrip("@")
            item = next((x for x in ALERTS if x["path"] == "@" + rid), None) or next((x for x in CLIPS if x["path"].startswith("@" + rid)), None)
            cam = item["camera"] if item else "FrontDoor"; c = CMAP[cam]
            return self.send(200, picture(cam, 160, 160 * c[3] / c[2], "thumb"), "image/jpeg")
        if parts[0] == "file" and len(parts) > 2:
            clip = parts[2]
            item = next((x for x in CLIPS if x["path"] == clip), None) or next((x for x in ALERTS if x.get("clip") == clip), None)
            cam = item["camera"] if item else "FrontDoor"
            w = float((q.get("w") or ["640"])[0]); h = float((q.get("h") or ["360"])[0])
            if "speed" in q:                         # a video stream: not simulated, the player shows stills
                return self.send(415, b"", "text/plain")
            return self.send(200, picture(cam, w, h, "HI"), "image/jpeg")
        if parts[0] in ("video", "clips", "alerts"):
            return self.send(415, b"", "text/plain")
        fp = os.path.join(ROOT, p or "sightline.htm")
        if os.path.isfile(fp):
            body = open(fp, "rb").read()
            if fp.endswith(".htm"):
                body = body.replace(b"%%SYSNAME%%", b"Home")
            ct = "text/html" if fp.endswith(".htm") else "application/javascript" if fp.endswith(".js") else "application/json" if fp.endswith(".json") else "image/png"
            return self.send(200, body, ct)
        return self.send(404, b"not found", "text/plain")


if __name__ == "__main__":
    Srv(("127.0.0.1", PORT), H).serve_forever()
