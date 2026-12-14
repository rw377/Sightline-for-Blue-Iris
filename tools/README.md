# Sightline developer tools

Tools for testing Sightline and making the README screenshots without a real Blue Iris server.
None of this is part of the app. Blue Iris only needs the files in `www/`.

Everything is Python 3. Install once:

```
pip install pillow playwright
playwright install chromium
```

## test-server/fake_blueiris.py: a pretend Blue Iris

A small web server that answers Sightline like Blue Iris does: login, camera list, alerts,
recordings, timeline, downloads, status and log. The camera pictures are drawn on the fly
(camera name, shape and time), so there is no real footage in it.

```
python3 test-server/fake_blueiris.py path/to/www 8811
```

Then open http://127.0.0.1:8811/sightline.htm and sign in as **demo / demo**.

The cameras are chosen to cover awkward cases: a 32:9 panoramic camera (BackPano), a 4:3 doorbell,
a portrait camera (Porch) and a continuously recorded camera (Garage).
To pretend a camera is offline, set `MOCK_OFF` first, for example `MOCK_OFF=Garage`.

To make something happen while Sightline is open (for pop-ups and auto maximize):

- `http://127.0.0.1:8811/__trigger?cam=Driveway&memo=dog:84%25&secs=15` adds an alert from now with that AI label
  and keeps the camera triggered for `secs`.
- `http://127.0.0.1:8811/__motion?cam=Garage&secs=10` makes the camera's pictures show something moving for `secs`.

## checks/: automatic checks

Each script opens Sightline in a hidden Chrome window against the fake server, clicks through
part of the app, and prints what it found plus any page errors. Start the fake server on port 8811 first.

| Script | What it looks at |
|---|---|
| `check_live_grid.py [width]` | Live grid tile sizes (panoramic = wide, portrait = whole picture) |
| `check_basics.py` | Alert filters, opening an alert, panoramic player, Activity page |
| `check_tiles_alerts.py` | Tile size sheet, "Show the whole picture", All clips, alert sizes |
| `check_topbar_camwarn.py` | Player top bar buttons, offline-camera note (run with `MOCK_OFF=Garage`) |
| `check_more_menu.py` | Phone ⋯ menu: Save picture, Motion boxes, picture in picture |
| `check_phone_bar.py` | Phone top bar fits at 390 and 412 px wide |
| `check_about.py` | Version and build shown in About and diagnostics |
| `check_auto_maximize.py [objects close keep motion phone settings]` | Auto maximize: opening, holding, switching, closing, Keep open, Any motion, settings (`AMX_STYLE=player` for the full player) |
| `check_settings_back.py` | The back arrow on pages opened from Settings |

These print results for a person to read. They are not pass/fail tests. A line like
`errors: []` means the page had no script errors. Most also save screenshots into a `shots/`
folder (create it first) so you can see what they saw.

## screenshots/: README pictures

`demo_blueiris.py` is a fancier fake server with drawn scenes (yard, driveway, a dog, a car)
and a server called "Home". It is what the README screenshots come from.

```
python3 screenshots/demo_blueiris.py path/to/www 8812
cd screenshots
python3 take_shots.py        # raw screenshots into raw/
python3 compose.py out       # phone frames and desktop shots into out/
```

Sign in as **demo / demo** if you open it yourself.
