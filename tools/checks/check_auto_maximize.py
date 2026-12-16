"""Auto maximize (computers only). Start the fake server on port 8811 first.

Shown as the big pop-up (default) or, with AMX_STYLE=player, in the full player.
Checks, with a 10 s minimum per camera:
  objects  - a dog alert opens that camera; a second camera's alert waits until the first is quiet, then takes over;
             the grid comes back once both are quiet
  close    - closing an auto-opened camera yourself (Esc) doesn't reopen it while it's still triggered
  keep     - using the player's controls keeps it open after the trigger ends
  newest   - "Switch to the newest": a newer detection takes over while the first camera is still busy
  newmotion - "Switch to the newest" with Any motion (also with AMX_STYLE=player: other cameras watched by snapshots)
             Run it on a freshly started fake server: movement from an earlier run confuses which camera is newest.
  motion   - "Any motion": movement in a camera's pictures opens it; it closes after the movement stops
  phone    - on a phone: full-width pop-up, no Live bar button, swipe to close; old pop-up settings move over
"""
import asyncio, json, os, sys, time, urllib.request
from playwright.async_api import async_playwright
BASE = "http://127.0.0.1:8811"
STYLE = os.environ.get("AMX_STYLE", "pop")
def fake(path): return json.loads(urllib.request.urlopen(BASE + path).read())
T0 = time.time()
def log(*a): print("%5.1f" % (time.time() - T0), *a, flush=True)

async def state(pg):
    return await pg.evaluate("""() => { const pop = !$('#popBox').hidden;
      return { open: V.open || pop, cam: V.open ? V.cam : pop ? POP.cam : '', own: AMX.own, big: $('#popBox').classList.contains('big'),
        bar: !$('#amxBar').hidden ? $('#amxBar').textContent.trim() : pop && !$('#popAmx').hidden ? $('#popTag').textContent + ' / ' + $('#popAmx').textContent : '' }; }""")

async def wait_for(pg, cond, secs, what):
    end = time.time() + secs
    while time.time() < end:
        st = await state(pg)
        if cond(st): log("ok  ", what, st); return st
        await pg.wait_for_timeout(250)
    st = await state(pg); log("FAIL", what, st); return None

async def login(b, w, h, prefs):
    ctx = await b.new_context(viewport={"width": w, "height": h})
    pg = await ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto(BASE + "/sightline.htm")
    await pg.evaluate("p => { localStorage.clear(); localStorage.setItem('bis_tip_af','1'); localStorage.setItem('bis_tab','live'); for(const k in p) localStorage.setItem(k, p[k]); }", prefs)
    await pg.reload(); await pg.fill("#user", "demo"); await pg.fill("#pass", "demo"); await pg.click("#loginBtn")
    await pg.wait_for_selector(".tile"); await pg.wait_for_timeout(1500)
    return pg, errs

async def main():
    which = sys.argv[1:] or ["objects", "newest", "close", "keep", "motion", "phone", "settings"]
    async with async_playwright() as p:
        b = await p.chromium.launch()
        if "objects" in which or "close" in which or "keep" in which:
            pg, errs = await login(b, 1280, 800, {"bis_amx": "1", "bis_amxhold": "10", "bis_amxstyle": STYLE})
            if "objects" in which:
                log("trigger Driveway (dog) for 8 s")
                fake("/__trigger?cam=Driveway&memo=dog:84%25&secs=8")
                await wait_for(pg, lambda s: s["cam"] == "Driveway" and s["own"], 8, "Driveway opened")
                await pg.screenshot(path="shots/amx-open.png")
                await pg.wait_for_timeout(1500)
                log("trigger FrontDoor (person) for 22 s while Driveway is open")
                fake("/__trigger?cam=FrontDoor&memo=person:91%25&secs=22")
                await wait_for(pg, lambda s: "busy too" in s["bar"], 8, "bar says Front Door is busy too")
                st = await wait_for(pg, lambda s: s["cam"] == "FrontDoor", 25, "switched to Front Door")
                await wait_for(pg, lambda s: not s["open"], 30, "back to the grid")
            if "close" in which:
                await pg.wait_for_timeout(4000)
                log("trigger Garage (person) for 25 s, then close it with Esc")
                fake("/__trigger?cam=Garage&memo=person:88%25&secs=25")
                await wait_for(pg, lambda s: s["cam"] == "Garage" and s["own"], 8, "Garage opened")
                await pg.keyboard.press("Escape"); await pg.wait_for_timeout(500)
                st = await state(pg); log("after Esc", st)
                await pg.wait_for_timeout(9000)
                st = await state(pg); log("PASS" if not st["open"] else "FAIL", "not reopened while still triggered", st)
                await pg.wait_for_timeout(18000)
            if "keep" in which:
                log("trigger Porch (car) for 5 s, then click the timeline")
                fake("/__trigger?cam=Porch&memo=car:77%25&secs=5")
                await wait_for(pg, lambda s: s["cam"] == "Porch" and s["own"], 8, "Porch opened")
                await pg.click("#amxKeep" if STYLE == "player" else "#popKeep"); await pg.wait_for_timeout(16000)
                st = await state(pg); log("PASS" if st["open"] and st["cam"] == "Porch" and not st["own"] else "FAIL", "kept open after it ended", st)
                await pg.keyboard.press("Escape")
            log("errors:", errs); await pg.context.close()
        if "newest" in which:
            pg, errs = await login(b, 1280, 800, {"bis_amx": "1", "bis_amxhold": "10", "bis_amxswitch": "new", "bis_amxstyle": STYLE})
            log("newest: trigger Driveway (dog) for 25 s")
            fake("/__trigger?cam=Driveway&memo=dog:84%25&secs=25")
            await wait_for(pg, lambda s: s["cam"] == "Driveway" and s["own"], 8, "newest: Driveway opened")
            await pg.wait_for_timeout(2000)
            log("newest: trigger FrontDoor (person) for 12 s while Driveway is still busy")
            fake("/__trigger?cam=FrontDoor&memo=person:91%25&secs=12")
            t = time.time()
            await wait_for(pg, lambda s: s["cam"] == "FrontDoor", 8, "newest: switched to Front Door while Driveway was still busy")
            log("     took %.1f s" % (time.time() - t))
            await wait_for(pg, lambda s: s["cam"] == "Driveway", 25, "newest: back to Driveway (still busy) once Front Door is quiet")
            await wait_for(pg, lambda s: not s["open"], 40, "newest: back to the grid")
            log("errors:", errs); await pg.context.close()
        if "newmotion" in which:
            pg, errs = await login(b, 1280, 800, {"bis_amx": "1", "bis_amxhold": "10", "bis_amxkinds": "motion", "bis_amxswitch": "new", "bis_amxstyle": STYLE})
            await pg.wait_for_timeout(2500)
            log("newmotion: movement on Doorbell for 30 s")
            fake("/__motion?cam=Doorbell&secs=30")
            await wait_for(pg, lambda s: s["cam"] == "Doorbell" and s["own"], 10, "newmotion: Doorbell opened")
            await pg.wait_for_timeout(2000)
            log("newmotion: movement on Garage for 20 s")
            fake("/__motion?cam=Garage&secs=20")
            await wait_for(pg, lambda s: s["cam"] == "Garage", 12, "newmotion: switched to the newer Garage while Doorbell still moves")
            log("errors:", errs); await pg.context.close()
        if "motion" in which:
            pg, errs = await login(b, 1280, 800, {"bis_amx": "1", "bis_amxhold": "10", "bis_amxkinds": "motion", "bis_amxstyle": STYLE})
            await pg.wait_for_timeout(2500)
            st = await state(pg); log("PASS" if not st["open"] else "FAIL", "nothing opens without movement", st)
            log("movement on Doorbell for 14 s")
            fake("/__motion?cam=Doorbell&secs=14")
            await wait_for(pg, lambda s: s["cam"] == "Doorbell" and s["own"], 10, "Doorbell opened")
            await pg.screenshot(path="shots/amx-motion.png")
            await wait_for(pg, lambda s: not s["open"], 30, "back to the grid after the movement stopped")
            log("errors:", errs); await pg.context.close()
        if "phone" in which:
            pg, errs = await login(b, 412, 900, {"bis_amx": "1"})
            log("phone: Live bar button hidden", await pg.is_hidden("#tileAmxBtn"))
            fake("/__trigger?cam=Driveway&memo=dog:84%25&secs=30")
            st = await wait_for(pg, lambda s: s["cam"] == "Driveway" and s["own"], 8, "phone: Driveway opens")
            box = await pg.evaluate("(() => { const r = $('#popBox').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.width), getComputedStyle($('#popKeep')).display, getComputedStyle($('#popOpen')).display, getComputedStyle($('#popAmx')).display]; })()")
            log("phone: pop-up left, width, Keep open, Open, status:", box)
            await pg.screenshot(path="shots/amx-phone.png")
            # swipe it away with a finger
            await pg.evaluate("""() => { const b = $('#popFrame'), r = b.getBoundingClientRect(), y = r.top + r.height / 2;
              const ev = (t, x) => b.dispatchEvent(new PointerEvent(t, { pointerType: 'touch', pointerId: 7, clientX: x, clientY: y, bubbles: true }));
              ev('pointerdown', 100); for(let x = 110; x <= 260; x += 30) ev('pointermove', x); ev('pointerup', 260); }""")
            await pg.wait_for_timeout(600)
            st = await state(pg); log("PASS" if not st["open"] else "FAIL", "phone: swiped away", st)
            await pg.wait_for_timeout(6000)
            st = await state(pg); log("PASS" if not st["open"] else "FAIL", "phone: not back while still triggered", st)
            await pg.click("#menuBtn"); await pg.wait_for_timeout(300)
            log("phone: settings link shown", await pg.is_visible("#amxBtn"), await pg.text_content("#amxBtn"))
            log("errors:", errs); await pg.context.close()
            # old pop-up settings move over once
            pg, errs = await login(b, 412, 900, {"bis_popup": "person,animal", "bis_poplabels": '["ups"]'})
            log("moved from pop-ups:", await pg.evaluate("[AMX.on, [...AMX.kinds].join(','), AMX.labels.join(','), localStorage.getItem('bis_amx'), localStorage.getItem('bis_amxkinds'), localStorage.getItem('bis_amxlabels'), localStorage.getItem('bis_popup'), localStorage.getItem('bis_poplabels')]"))
            await pg.click("#menuBtn"); await pg.wait_for_timeout(300)
            log("settings: pop-up row gone", await pg.evaluate("!document.getElementById('popRow')"), "| link:", await pg.text_content("#amxBtn"))
            log("errors:", errs); await pg.context.close()
        if "settings" in which:
            pg, errs = await login(b, 1280, 900, {})
            await pg.click("#menuBtn"); await pg.wait_for_timeout(300)
            log("settings link:", await pg.text_content("#amxBtn"), "| PiP setting gone:", await pg.evaluate("!document.getElementById('pipTgl')"))
            await pg.screenshot(path="shots/amx-settings-link.png")
            await pg.click("#amxBtn"); await pg.wait_for_timeout(300)
            log("options page open:", await pg.is_visible("#amxSheet"), "| off by default:", await pg.get_attribute("#amxTgl", "aria-checked"))
            await pg.click("#amxTgl"); await pg.wait_for_timeout(200)
            log("chips:", await pg.evaluate("[...document.querySelectorAll('#amxModes .chip')].map(c => c.textContent + (c.getAttribute('aria-pressed') === 'true' ? '*' : '')).join(' ')"),
                "| hold:", await pg.evaluate("[...document.querySelectorAll('#amxHold .chip')].map(c => c.textContent + (c.getAttribute('aria-pressed') === 'true' ? '*' : '')).join(' ')"))
            log("sub:", await pg.text_content("#amxSub"))
            await pg.screenshot(path="shots/amx-settings.png")
            await pg.click('[data-amx="motion"]'); await pg.wait_for_timeout(200)
            log("motion sub:", await pg.text_content("#amxSub"))
            await pg.click('[data-amx="custom"]'); await pg.wait_for_timeout(500)
            log("label sheet:", await pg.text_content("#popLblTitle"))
            await pg.fill("#popInput", "ups"); await pg.click("#popAdd button"); await pg.wait_for_timeout(300)
            await pg.click("#popDone"); await pg.wait_for_timeout(300)
            log("back on the options page:", await pg.is_visible("#amxSheet"), "| chips:", await pg.evaluate("[...document.querySelectorAll('#amxModes .chip')].map(c => c.textContent + (c.getAttribute('aria-pressed') === 'true' ? '*' : '')).join(' ')"))
            await pg.click("#amxDone"); await pg.click("#menuBtn"); await pg.wait_for_timeout(300)
            log("settings link now:", await pg.text_content("#amxBtn"))
            log("stored:", await pg.evaluate("[localStorage.getItem('bis_amx'), localStorage.getItem('bis_amxkinds'), localStorage.getItem('bis_amxlabels'), localStorage.getItem('bis_poplabels')]"))
            log("diag:", await pg.evaluate("diagText().split('\\n').find(l => l.startsWith('Settings'))"))
            log("errors:", errs); await pg.context.close()
        await b.close()
asyncio.run(main())
