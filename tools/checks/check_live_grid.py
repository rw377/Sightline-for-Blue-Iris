import asyncio, sys
from playwright.async_api import async_playwright
W = int(sys.argv[1]) if len(sys.argv) > 1 else 1280
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        pg = await (await b.new_context(viewport={"width":W,"height":800 if W > 500 else 860}, device_scale_factor=2)).new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("http://127.0.0.1:8811/sightline.htm"); await pg.wait_for_selector('#login:not([hidden])')
        await pg.fill("#user","demo"); await pg.fill("#pass","demo"); await pg.click("#loginBtn"); await pg.wait_for_selector(".tile")
        await pg.wait_for_timeout(2500)
        print(W, 'tiles:', await pg.evaluate("[...document.querySelectorAll('.tile')].map(t => t.dataset.cam + (t.classList.contains('fit') ? '[fit]' : '') + ':' + (t.style.gridColumn || '1')).join(' ')"))
        await pg.screenshot(path=f'shots/live-{W}.png')
        print('errors:', errs); await b.close()
asyncio.run(main())
