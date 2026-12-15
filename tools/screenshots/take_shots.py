import asyncio, sys, time
from playwright.async_api import async_playwright
URL = "http://127.0.0.1:8812/sightline.htm"; OUT = "raw"
PREP = """() => { localStorage.clear(); localStorage.setItem('bis_tab','live'); localStorage.setItem('bis_tip_af','1');
  localStorage.setItem('bis_afilters', JSON.stringify(['all','people','vehicles','animals','label:dog','label:ups','clips'])); }"""
async def phone(b, extra=None):
    ctx = await b.new_context(viewport={"width":390,"height":844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, accept_downloads=True)
    pg = await ctx.new_page(); pg.on("pageerror", lambda e: print('ERR', e))
    await pg.goto(URL); await pg.evaluate(PREP)
    if extra: await pg.evaluate(extra)
    await pg.reload(); await pg.fill("#user","demo"); await pg.fill("#pass","demo"); await pg.click("#loginBtn"); await pg.wait_for_selector(".tile", state="attached")
    await pg.wait_for_timeout(5000)
    return ctx, pg
async def desk(b, extra=None):
    ctx = await b.new_context(viewport={"width":1280,"height":800}, device_scale_factor=1.25, accept_downloads=True)
    pg = await ctx.new_page(); pg.on("pageerror", lambda e: print('ERR', e))
    await pg.goto(URL); await pg.evaluate(PREP)
    if extra: await pg.evaluate(extra)
    await pg.reload(); await pg.fill("#user","demo"); await pg.fill("#pass","demo"); await pg.click("#loginBtn"); await pg.wait_for_selector(".tile", state="attached")
    await pg.wait_for_timeout(5000)
    return ctx, pg
async def open_alert(pg, cam, nth=0):
    await pg.click(".tabs button[data-tab=alerts]"); await pg.wait_for_selector('.alert'); await pg.wait_for_timeout(1500)
    i = await pg.evaluate(f"[...document.querySelectorAll('#alertList .alert')].findIndex(b => b._it.camera === '{cam}')")
    await pg.click(f'#alertList .alert >> nth={i + nth}'); await pg.wait_for_timeout(2500)
async def main():
    which = sys.argv[1:] or ['phone', 'desk']
    async with async_playwright() as p:
        b = await p.chromium.launch()
        if 'phone' in which:
            ctx, pg = await phone(b)
            await pg.screenshot(path=f"{OUT}/p-live.png")
            await pg.click(".tabs button[data-tab=alerts]"); await pg.wait_for_selector('.alert'); await pg.wait_for_timeout(3000)
            await pg.screenshot(path=f"{OUT}/p-alerts.png")
            await open_alert(pg, "Driveway", 1)
            await pg.click('#playBtn'); await pg.wait_for_timeout(300)
            await pg.evaluate("() => { const f = document.querySelector('#stage'); }"); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f"{OUT}/p-player.png")
            # the ... sheet
            await pg.click('#vMark'); await pg.wait_for_timeout(800)
            await pg.screenshot(path=f"{OUT}/p-more.png")
            await pg.click('#mkDone'); await pg.click('#vBack'); await pg.wait_for_timeout(600)
            # All clips
            await pg.click('#afChips [data-f="clips"]'); await pg.wait_for_timeout(3000)
            await pg.screenshot(path=f"{OUT}/p-clips.png")
            await pg.click('#afChips [data-f="all"]'); await pg.wait_for_timeout(1000)
            # settings
            await pg.click('#menuBtn'); await pg.wait_for_timeout(600)
            await pg.screenshot(path=f"{OUT}/p-settings.png")
            await pg.evaluate("() => { const r = $('#aszRow'); r.scrollIntoView({block: 'center'}); }"); await pg.wait_for_timeout(600)
            await pg.screenshot(path=f"{OUT}/p-settings2.png")
            await pg.click('#aboutBtn'); await pg.wait_for_timeout(800)
            await pg.screenshot(path=f"{OUT}/p-about.png")
            await ctx.close()
            ctx, pg = await phone(b, "() => { localStorage.setItem('bis_asize','xl'); localStorage.setItem('bis_tab','alerts'); }")
            await pg.wait_for_timeout(3000)
            await pg.screenshot(path=f"{OUT}/p-alerts-xl.png")
            await ctx.close()
        if 'desk' in which:
            ctx, pg = await desk(b)
            await pg.screenshot(path=f"{OUT}/d-live.png")
            await open_alert(pg, "Driveway", 1)
            await pg.click('#playBtn'); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f"{OUT}/d-player.png")
            await pg.click('#vGroup'); await pg.wait_for_timeout(4000)
            await pg.screenshot(path=f"{OUT}/d-group.png")
            await pg.click('#vBack'); await pg.wait_for_timeout(800)
            if not await pg.is_visible('#alertList'): await pg.click(".tabs button[data-tab=alerts]")
            await pg.wait_for_timeout(1000)
            await pg.hover('#alertList .alert >> nth=1'); await pg.wait_for_timeout(2500)
            await pg.screenshot(path=f"{OUT}/d-alerts.png")
            await ctx.close()
            ctx, pg = await desk(b, "() => { localStorage.setItem('bis_popup','person,animal'); }")
            await pg.wait_for_selector('#popBox:not([hidden])', timeout=20000); await pg.wait_for_timeout(4000)
            await pg.screenshot(path=f"{OUT}/d-popup.png")
            await ctx.close()
            # auto maximize: the newest alert (a dog, always "now") opens large over the grid
            ctx, pg = await desk(b, "() => { localStorage.setItem('bis_amx','1'); }")
            await pg.wait_for_selector('#popBox.big:not([hidden])', timeout=20000); await pg.wait_for_timeout(4000)
            await pg.screenshot(path=f"{OUT}/d-automax.png")
            await ctx.close()
        await b.close()
asyncio.run(main())
