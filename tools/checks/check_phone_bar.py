import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for W in (360, 390, 412):
            pg = await (await b.new_context(viewport={"width":W,"height":844}, device_scale_factor=2)).new_page()
            await pg.goto("http://127.0.0.1:8811/sightline.htm"); await pg.fill("#user","demo"); await pg.fill("#pass","demo"); await pg.click("#loginBtn"); await pg.wait_for_selector(".tile")
            await pg.click('.tile[data-cam="FrontDoor"]'); await pg.wait_for_timeout(1200)
            m = await pg.evaluate("""[...document.querySelectorAll('.vtop > *')].filter(e => e.offsetWidth).map(e => (e.id || e.className) + ':' + Math.round(e.getBoundingClientRect().width)).join(' ')""")
            print(W, 'live:', m)
            await pg.screenshot(path=f'shots/bar-live-{W}.png', clip={'x':0,'y':0,'width':W,'height':64})
            await pg.click('#vBack'); await pg.click(".tabs button[data-tab=alerts]"); await pg.wait_for_selector('.alert'); await pg.click('.alert >> nth=1'); await pg.wait_for_timeout(1200)
            m = await pg.evaluate("""[...document.querySelectorAll('.vtop > *')].filter(e => e.offsetWidth).map(e => (e.id || e.className) + ':' + Math.round(e.getBoundingClientRect().width)).join(' ')""")
            print(W, 'alert:', m)
            await pg.screenshot(path=f'shots/bar-alert-{W}.png', clip={'x':0,'y':0,'width':W,'height':64})
        await b.close()
asyncio.run(main())
