# Sightline for Blue Iris

**A simple, phone-first viewer for [Blue Iris](https://blueirissoftware.com/) live cameras, alerts and playback.**

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE) [![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/rw377)

Sightline is a single web page you drop into Blue Iris's own `www` folder. There is nothing to install and no extra server, container or cloud account: Blue Iris serves the page and handles sign-in, so it works anywhere you can already reach Blue Iris, whether on your home network, over a VPN or through Tailscale.

It's built for the two things you do most: **glancing at your cameras** and **finding out what happened**.

![Live view, alerts and playback on a phone](docs/screenshots/hero.png)

> **Unofficial.** Sightline is an independent project. It is not affiliated with, endorsed by or supported by Perspective Software, the maker of Blue Iris. Blue Iris is a trademark of its owner. Please don't contact Blue Iris support about problems with Sightline.

---

## Contents

- [Features](#features)
- [Screenshots](#screenshots)
- [Requirements](#requirements)
- [Install](#install)
- [Updating and uninstalling](#updating-and-uninstalling)
- [Remote access](#remote-access)
- [Security and privacy](#security-and-privacy)
- [How it works](#how-it-works)
- [Limitations](#limitations)
- [Troubleshooting](#troubleshooting)
- [Development](#development)
- [Support the project](#support-the-project)
- [Credits and license](#credits-and-license)

---

## Features

### Live view
- **Live video in every tile.** The grid plays one stream of the whole Blue Iris group and each tile shows its own camera's part of it: real motion, using one connection however many cameras there are. Prefer lighter snapshots? Turn it off in Settings.
- **A camera grid that fits your screen.** Tiles size themselves so the whole group fits (2 + 2, not 3 + 1), or pick Large / Medium / Small. The choice is remembered for each group.
- **Your Blue Iris groups as buttons** (Outdoor, Indoor and so on). Choose which ones appear.
- **Drag to reorder** cameras, with a separate order for each group.
- **Make some cameras bigger:** right-click a tile (press and hold on a phone) to make it **Large** (2×2), **Wide** (2×1), **Extra wide** (3×1) or **Tall** (1×2, for portrait cameras). Panoramic cameras start out Wide (or Extra wide) automatically. The grid fills in around them, and sizes are kept per group. With live video, up to 3 big tiles get their camera's own stream so they stay sharp.
- **Show the whole picture** of a camera whose shape doesn't fit the grid, such as a 4:3 doorbell: one switch in the same menu fits all of it in the tile instead of cutting off the edges.
- **Hidden and disabled cameras stay out of the way.** Cameras marked Hidden in Blue Iris, and disabled cameras, don't appear in the grid or the alerts. A setting lets you show hidden cameras if you want them.
- **Activity at a glance.** A tile's border lights up when Blue Iris sees motion (white) or a trigger, colored by what the AI found (person, vehicle, animal, delivery), with a label such as **"Dog 88%"**.
- **A heads-up when a camera is offline** or has lost its signal, right above the tiles.
- **Optional motion boxes on the tiles** show *where* something is moving, so you can follow the dog around the house without opening each camera.
- **Pop up cameras on detection** (optional): pick People, Vehicles, Animals and/or your own labels (choose from what your cameras have detected lately, such as Dogs or UPS, or type one), and while the grid is on screen a camera that detects one pops up large with live video for 20 seconds. Click it to open the camera.
- **Auto maximize** (optional, on a computer), like UI3's: with the **Auto maximize** button on the Live screen, a camera that detects people, vehicles, animals, your own labels or any motion opens large over the grid (or in the full player), and the grid comes back once it's over. It stays on a busy camera and waits a minimum time you choose before switching, so it doesn't jump around when several cameras are busy at once. Options are in **Settings → Live view → Auto maximize options**.

### Alerts
- **AI-aware filter buttons:** you start with All, People, Vehicles and Animals, and can add any label your AI model reports, such as Dogs, UPS or Amazon.
- **Camera (ONVIF) detections count too.** If a camera's own detection triggers Blue Iris instead of the AI, the label Blue Iris saves (for example "PeopleDet") reads as **Person** and counts under People; likewise Vehicle, Animal (DogCatDetect), Visitor (doorbell), Intrusion and Line crossed. Tip: in Blue Iris's ONVIF event settings, the Memo/label field can set your own label (for example `dog`) instead of the event name.
- **Combine filters:** a click or tap shows one filter. To see alerts matching several, for example Dogs + People, Shift- or Ctrl-click the extra ones (long-press on a phone). Tap All to clear.
- **Auto filter buttons** (switch on in Settings → Alert filters): All, the filters you always want (for example People and Vehicles), then the detections your cameras have seen most in the last 3 weeks: as many as fit on the screen, or a number you choose. Or keep **Choose** (the default) and pick the buttons yourself.
- **Labels picked from real data.** Sightline scans the last 3 weeks of alerts and lists every label your cameras have actually reported, with counts. You can also type your own. Capitalization and plurals don't matter.
- **Date and time ranges:** last hour, today, yesterday, last night (8 PM–6 AM), or any custom day and time window.
- **Filter by camera or group.**
- **All clips** (optional filter button): every recording Blue Iris keeps, with or without an alert, in the same list.
- **Bigger alerts on phones** (Settings → Interface → Alert size): Standard, Large or a full-width Extra large card.
- **Activity overview** (Settings → Activity): alerts per day for the last 7, 14 or 30 days, and a camera × hour-of-day heat map of when each camera is busiest. Tap a camera to see its alerts.
- **Preview alerts on a computer.** Point at an alert and a large panel beside the list plays it as a quick flip-book of 8 frames, like UI3's mouse-over preview but bigger. Click the picture to open it. **Smooth** mode plays real sped-up video instead (more work for Blue Iris, so best on a capable server); or turn it off. Phones are unchanged.
- **Flag or protect alerts, like UI3.** Flag one to come back to (the Flagged filter shows just those), or protect it so Blue Iris keeps it when clearing out old alerts and recordings. Use the flag button in the player (the "⋯" button on a phone, which also holds the download), or right-click an alert in the list (long-press on Android). It's saved in Blue Iris, so UI3 shows it too, and flagged and protected alerts are marked in the list.
- **Tap an alert to play it** from the moment it happened. Alerts play straight from their recording file, as in UI3's Clips list.
- **Save a picture** of any moment as a full-size JPEG, and keep watching in a small **picture-in-picture** window while you use other apps.
- **Download an alert as an MP4** with the download button in the player. Blue Iris prepares the clip (the same export UI3 uses) and your browser saves it with a readable name such as `Driveway 2026-10-18 4-39-56 PM.mp4`. By default it's re-encoded to H.264, which plays smoothly in any player, with the camera's overlay and audio; you can choose the Blue Iris encoder profile, or the original recording instead (fastest, nothing lost, but some players show it choppy). Download the whole alert, or choose the start and end: drag the blue handles on the timeline or set them at the playhead, anywhere on the timeline, up to 2 hours (from one recording file). Cancel while Blue Iris prepares it if you change your mind.

### Player
- **Smooth video with audio**, both live and recorded. It falls back to still frames on browsers that can't play the stream.
- **A scrubbable timeline** with colored alert markers. Zoom it in and out of time like UI3: scroll the mouse wheel (or pinch a trackpad) over it, or pinch with two fingers on a phone, from 30 seconds to 7 days; Shift + wheel moves along. Buttons jump to 2 minutes through 48 hours. Longer views mark each midnight with the day's name.
- **Go to any date and time:** the calendar button next to 48h opens quick choices (last night, this time yesterday, this time last week…) or a calendar with from / to times. Days with no recordings for that camera are greyed out and days with alerts are marked. The timeline shows exactly that window and plays from its start.
- **Quick controls:** previous / next alert, ±10 seconds, playback up to 16× speed, and a one-tap jump to live. On a computer they fit in one row under a slim timeline, leaving more room for the video.
- **Swipe between cameras.**
- **Watch all cameras at once,** live or while scrubbing back through recordings: the group button shows the whole group at the same moment, and tapping a camera jumps to it at that moment.
- **Download a clip from any camera** without finding an alert first: the download button in the player lets you mark a start and end anywhere on the timeline.
- **Click or tap the video, like UI3:** it pauses or resumes a recording, and closes a live camera back to the camera grid. Double-click to switch between fit and fill. When the controls float over the video (phone sideways, or full screen on a touch screen), a tap shows or hides them instead.
- **Full screen** for the player or the whole camera grid (handy on a wall display). The player's controls float over the picture and fade out while you watch. Not available on iPhone, where Safari doesn't support it.
- **Digital zoom up to 8×:** pinch or use the mouse wheel, then drag to pan. In Auto quality, Sightline asks Blue Iris for a sharper picture while you're zoomed in.
- **PTZ controls** for cameras Blue Iris marks as PTZ: hold an arrow or + / − to move or zoom, let go to stop; Home; and a list of your saved presets. Live view only.
- **Quality picker** (Auto, 480p to 4K) and a **volume slider**. Video is requested with the same quality and bitrate settings as UI3's built-in profiles, so the picture matches UI3. Auto gives a computer the full camera picture and a phone a lighter 720p stream.
- **Motion boxes** with a **1–10 sensitivity** setting.
- Keyboard shortcuts on desktop: space to play / pause, `,` `.` to step one frame back / forward (like UI3), ← → to skip 10 s, ↑ ↓ to switch camera, `+` `−` `0` to zoom, `F` for full screen, Esc to close.

### Server info
- **Server status** (Settings → Server), like UI3's: CPU, memory, recordings against their allowed space, total frame rate and bitrate, uptime, connections, warnings and profile, refreshed every 2 seconds while open. **Disk usage** for each disk (recordings, allocated free space, other files, free space), with a note if Blue Iris is over its allocation. Each camera's frame rate, bitrate and **how many days of footage it keeps**.
- **System log:** Blue Iris's own log, newest first, with colored icons for info, warnings, errors and alerts. **Filter** it to warnings & errors and **search** it by camera or message. Blue Iris may show it only to admin users.

### Everyday comfort
- **Handles dropped connections:** a network blip shows a banner instead of a login screen.
- **Optional "Stay signed in"** keeps you signed in through Blue Iris session timeouts. It's off by default; tick it when signing in or turn it on in Settings.
- **Settings for each device and browser,** so everyone who uses it can set it up their own way.
- **Add to your home screen** and it opens full-screen like an app. On phones, Back closes popups and the player before it leaves Sightline.
- A built-in **color legend** and an **About** screen showing the Sightline and Blue Iris versions, with links to this project, its releases and its issue tracker, and a **Copy diagnostics** button for bug reports.

## Screenshots

**Extra large alerts, the player's ⋯ menu and All clips** (phones): bigger alert pictures (Settings → Interface → Alert size), the ⋯ menu with Save picture, Motion boxes and Flagged / Protected, and every recording Blue Iris keeps with the optional All clips button.

![Extra large alerts, the player's more menu with save picture, motion boxes, flag and protect, and the All clips list](docs/screenshots/features.png)

**Settings and About**

![Settings: live view options, interface options including alert size, and About](docs/screenshots/settings.png)

**Server status and system log** (Settings → Server): CPU, memory, disks and how many days of footage each camera keeps. The system log can be **filtered** (here: warnings & errors) and **searched**.

![Server status, disk usage and cameras, and the system log filtered to warnings and errors](docs/screenshots/server.png)

**Desktop**

A panoramic camera gets a Wide tile automatically, and a note says when a camera is offline:

![Live view on desktop with a panoramic camera on a wide tile and an offline-camera note](docs/screenshots/desktop-live.png)

Optional pop-ups bring a camera up large when it detects what you pick (here a dog):

![A camera popping up on a dog detection on desktop](docs/screenshots/desktop-popup.png)

**Auto maximize** (the button on the Live screen) opens a busy camera large over the grid and stays on it while it's busy, here while another camera is busy too:

![Auto maximize on desktop: a camera with a dog opened large over the grid, with Keep open](docs/screenshots/desktop-automax.png)

![Playback on desktop](docs/screenshots/desktop-player.png)

Watch every camera in the group at the same moment, live or while scrubbing back through recordings; tap one to jump to it:

![All cameras at the same moment in playback on desktop](docs/screenshots/desktop-group.png)

Go to any date and time: days with no recordings for the camera are greyed out, and days with alerts are marked:

![Go to a time, with a calendar of the days that have recordings](docs/screenshots/desktop-goto.png)

Point at an alert to preview it beside the list:

![Alert preview panel on desktop](docs/screenshots/desktop-alerts.png)

The Activity overview shows when and where your cameras are busiest:

![Activity overview: alerts per day and a camera-by-hour heat map](docs/screenshots/desktop-activity.png)

Search the system log, for example for "signal":

![System log searched for "signal" on desktop](docs/screenshots/desktop-log.png)

![Server status on desktop](docs/screenshots/desktop-server.png)

<sub>Screenshots use a simulated Blue Iris server with drawn placeholder scenes, not real camera footage.</sub>

## Requirements

- **Blue Iris 5 or 6** with its **web server** turned on (Blue Iris Settings → *Web server*). Developed and tested on Blue Iris **5.8.1.5**; users report it working on **Blue Iris 4 and 6** as well. Other versions may also work.
- A **Blue Iris user account** to sign in with (Settings → *Users*). A dedicated, non-admin account is recommended; see [Security](#security-and-privacy).
- A **modern browser.** Tested on Chrome for Android and desktop Chrome. Other Chromium browsers (Edge, Brave) should behave the same. Safari (iPhone / iPad) and Firefox should work but haven't been tested yet.
- **For AI labels and filters:** Blue Iris AI detection set up on your cameras (for example CodeProject.AI). Without AI, everything else still works; alerts just won't have labels.
- **For downloading alerts:** a Blue Iris user that's allowed to export clips. Without permission, Sightline says so. Blue Iris keeps a copy of each download in its export folder (also listed in UI3's Convert/Export list).
- **For PTZ controls:** a Blue Iris user that's allowed to control PTZ. Without permission, Sightline shows "Access denied" and sends nothing else.
- **For smooth video:** Blue Iris's web streams in **H.264**, which is Blue Iris's usual setting for web viewing. If the browser can't play the stream, Sightline shows still frames instead.

## Install

1. **Download the latest release:** go to [**Releases → Latest**](https://github.com/rw377/Sightline-for-Blue-Iris/releases/latest), download `sightline-x.y.z.zip` and unzip it. It contains these five files:

   | File | What it is |
   |---|---|
   | `sightline.htm` | The app |
   | `sightline-jmuxer.min.js` | Video playback library |
   | `sightline.json` | Home-screen app settings |
   | `sightline-icon-192.png`, `sightline-icon-512.png` | App icons |

   The `www` folder on the `main` branch holds work in progress between releases. Use a release unless you want to test the newest changes.

2. **Copy all five files** into Blue Iris's `www` folder, usually:

   ```
   C:\Program Files\Blue Iris 5\www
   ```

   On Blue Iris 6, use the `www` folder inside its install folder. Windows will ask for administrator permission because the folder is under Program Files. Put the files directly in `www`, not in a subfolder.

3. **Open Sightline** in a browser, using the same address and port you use for Blue Iris's web interface (UI3):

   ```
   http://<blue-iris-address>:<port>/sightline.htm
   ```

   For example `http://192.168.1.50:81/sightline.htm` on your home network.

4. **Sign in** with your Blue Iris username and password.

5. **Optional: add it to your home screen.**
   - Android (Chrome): ⋮ menu → *Add to Home screen*.
   - iPhone / iPad (Safari): Share → *Add to Home Screen*.

   Over plain `http://`, some browsers add a regular shortcut rather than a full-screen app.

No Blue Iris restart is needed. Blue Iris serves any file placed in its `www` folder.

## Updating and uninstalling

- **To update:** download the latest release, copy its files over the old ones, then reload the page. Check **Settings → About** to confirm the version. If the old version still shows, do a hard refresh, or clear the site's cached files in your browser. To hear about new versions, use **Watch → Custom → Releases** on this repository.
- **Your settings survive updates.** They're saved in each browser and don't live in these files.
- **After upgrading Blue Iris,** check that the Sightline files are still in the `www` folder.
- **To uninstall:** delete the five `sightline*` files from the `www` folder.

## Remote access

Sightline goes wherever Blue Iris goes. If you can open Blue Iris's UI3 remotely, you can open `/sightline.htm` the same way.

The safest options are a **VPN** or **[Tailscale](https://tailscale.com/)**. Avoid forwarding Blue Iris's web port straight to the internet. If you must expose it, put it behind a reverse proxy with HTTPS.

## Security and privacy

- **Sightline talks only to your Blue Iris server.** There are no accounts, cloud services, analytics, tracking or third-party requests. The video library is served from your own `www` folder.
- **Sign-in uses Blue Iris's own login.** The password is never sent in plain text; Blue Iris's challenge / response login is used.
- **"Stay signed in" is off by default.** When you turn it on, it stores your Blue Iris username and password in the browser's local storage so the page can sign back in by itself. The password is **obfuscated, not encrypted**: anyone with access to that browser profile could recover it. Only turn it on for devices you trust, never on shared ones. Use a **dedicated, non-admin Blue Iris user** for Sightline either way.
- **Settings are stored per browser** (in local storage, under keys that start with `bis_`). Clearing the site's data resets them.

## How it works

Sightline is a viewer. **Blue Iris does all the heavy lifting:**

- **Blue Iris:** recording and storage; motion detection and triggers; AI detection (through your AI server) and the alert labels; encoding the video streams; still images and thumbnails; sign-in and sessions.
- **Your browser:**
  - Plays the stream. Blue Iris's stream format is repackaged on the fly for the browser's video player, without re-encoding.
  - Draws the motion boxes, by comparing frames.
  - Handles digital zoom.
  - Filters alerts by label.
  - Handles layout and settings.

While the Live screen is open, Sightline checks Blue Iris for motion / trigger status every 2 seconds and for new alerts every 4 seconds. Each check is very small.

**Live tiles** play one video stream of the current Blue Iris group: the same combined picture UI3 shows for a group, which Blue Iris encodes. Sightline decodes it once and cuts each camera's area out for its tile, using the layout Blue Iris reports for the group. That keeps it to one connection (browsers only allow about six to the same server) and lets the grid keep its own order and sizes. The stream size follows the grid's width, from UI3's 720p to 1440p settings (up to 4 Mbps). It stops while the player is open or the page is in the background. With the setting off, tiles are snapshots refreshed every 1.5 s (0.6 s with motion boxes on).

## Limitations

- **View-only.** Recording, motion zones, AI settings and camera configuration stay in Blue Iris / UI3.
- **Not yet supported:** push notifications, two-way audio. PTZ covers moving, zooming, Home and going to presets; saving presets and focus / IR controls stay in Blue Iris / UI3.
- **Motion boxes are drawn by the browser.** They are an approximation and don't use Blue Iris's motion zones.
- **Smooth video needs an H.264 web stream.** Otherwise you get still frames.

## Troubleshooting

| Problem | What to check |
|---|---|
| **Sent back to the login screen on every refresh** | Open the page through Blue Iris (`http://…:port/sightline.htm`), not as a local file. If you edited `sightline.htm`, see [Development](#development): the file must stay ASCII-only and must never contain two percent signs in a row. |
| **"Invalid login"** | Check the username and password, and that the Blue Iris user is allowed to use the web server. |
| **"Smooth video unavailable — showing still frames"** | Your browser can't play the stream. Check that Blue Iris's web streaming uses H.264, or try another browser. |
| **No AI labels, or alert filters show no labels** | Blue Iris AI isn't set up on those cameras, or no alerts have labels yet. Labels must match what your AI model reports (for example `dog`, `person`, `car`). |
| **Changes don't appear after updating** | Check Settings → About for the version, then hard-refresh or clear the site's cached files. |
| **Odd characters such as `Ã—` in the page** | The file was saved with non-ASCII characters. Re-download it from this repository. |
| **A camera tile stays dark with a grey dot** | Blue Iris reports that camera as offline or with no signal. |
| **Camera tiles show snapshots instead of live video** | Check Settings → Live view → Live video in camera tiles. Tiles use snapshots for a group Blue Iris has no layout for, a camera that isn't in the group's picture in Blue Iris, or if the browser can't play the stream; Copy diagnostics shows which. |
| **Reporting a problem** | First check whether it also happens in UI3; if it does, it's on the Blue Iris side. Then [open an issue](https://github.com/rw377/Sightline-for-Blue-Iris/issues/new/choose) and paste the text from **Settings → About → Copy diagnostics**. It contains no camera names, user name, password or server address, but does include your browser's version string; look it over before posting. |

## Development

Sightline is deliberately simple: **one HTML file with inline CSS and JavaScript, no build step and no dependencies** apart from the bundled jmuxer library. Edit `www/sightline.htm`, copy it to Blue Iris's `www` folder and reload.

**Testing without Blue Iris:** the [`tools`](tools) folder has a pretend Blue Iris server (drawn camera pictures, sign in as demo / demo), scripts that click through Sightline in a hidden Chrome window and report what they see, and the scripts that make the README screenshots. See [tools/README.md](tools/README.md). None of it is needed to run Sightline.

**Two rules that Blue Iris imposes on `.htm` files:**

1. **Keep the file ASCII-only.** Blue Iris serves `.htm` files as Latin-1, so any non-ASCII character is garbled. Use `\uXXXX` escapes in JavaScript and `&#NNNN;` entities in HTML.
2. **Never put two percent signs next to each other** anywhere in the file, including comments and strings. Blue Iris treats `%%NAME%%` as a template placeholder: it fills in the ones it knows and blanks out everything between unknown pairs. Sightline uses exactly two, `%%SESSION%%` and `%%SYSNAME%%`, near the top of the script. The file should contain exactly four `%%` sequences.

**Versioning:** add every change to the **Unreleased** section at the top of [CHANGELOG.md](CHANGELOG.md). Between releases, `APP.version` ends in `-dev` (for example `0.13.0-dev`), so a test copy shows as such in Settings → About. To release:

1. Rename "Unreleased" to the new version and date.
2. Set `APP.version` to that version (no `-dev`).
3. Publish a GitHub Release tagged `vX.Y.Z` with a zip of the five `www` files.
4. Set `APP.version` to the next `-dev` version.

Small fixes bump the last number (0.12.1), new features the middle one (0.13.0).

**Blue Iris API used:** the JSON API (`login`, `camlist`, `alertlist`, `timeline`, `status`, `ptz`, `export`, `update` for flag / protect, `log` for the system log, `logout`), plus `/image/`, `/thumbs/`, `/file/clips/`, `/time/` and `/video/` for pictures and streams, and `/clips/` for downloads.

## Support the project

Sightline is free and always will be. If it's useful to you and you'd like to say thanks, you can [buy me a coffee](https://buymeacoffee.com/rw377). Bug reports and ideas in [Issues](https://github.com/rw377/Sightline-for-Blue-Iris/issues) help just as much.

## Credits and license

- Video playback uses [jmuxer](https://github.com/samirkumardas/jmuxer) by Samir Das (MIT License). Its license header is kept in `sightline-jmuxer.min.js`.
- Sightline is free software, licensed under the **[GNU General Public License v3.0 or later](LICENSE)**. You're free to use it, study it, change it and share it, including at a business. If you distribute Sightline or a modified version, it must stay under the GPL with its source code included, and the copyright and license notices must be kept. It comes with no warranty.
