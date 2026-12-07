import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        for W, H in ((1280, 800), (390, 844)):
            pg = await (await b.new_context(viewport={"width":W,"height":H})).new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto("http://127.0.0.1:8811/sightline.htm"); await pg.fill("#user","demo"); await pg.fill("#pass","demo"); await pg.click("#loginBtn"); await pg.wait_for_selector(".tile")
            await pg.click(".tabs button[data-tab=alerts]"); await pg.wait_for_selector('.alert'); await pg.wait_for_timeout(800)
            await pg.click('#afChips [data-f="people"]'); await pg.wait_for_timeout(1200)
            ppl = await pg.evaluate("[...document.querySelectorAll('.alert .tags')].slice(0,4).map(t => t.textContent).join(' | ')")
            await pg.click('#afChips [data-f="all"]'); await pg.wait_for_timeout(1000)
            await pg.click('.alert >> nth=0'); await pg.wait_for_timeout(1500)
            mark = await pg.evaluate("!$('#vMark').hidden || !$('#vDl').hidden")
            print(W, 'people filter:', ppl, '| alert player: mark/dl available', mark, '| mode', await pg.evaluate("V.mode"))
            await pg.click('#vBack'); await pg.wait_for_timeout(500)
            await pg.click(".tabs button[data-tab=live]"); await pg.wait_for_timeout(800)
            await pg.click('.tile[data-cam="BackPano"]'); await pg.wait_for_timeout(1500)
            print(W, 'pano player opened:', await pg.evaluate("V.open && V.cam"), '| group button', await pg.is_visible('#vGroup'))
            await pg.click('#vBack'); await pg.wait_for_timeout(400)
            await pg.click('#menuBtn'); await pg.wait_for_timeout(300); await pg.click('#actBtn'); await pg.wait_for_timeout(2500)
            print(W, 'activity:', (await pg.text_content('#actSum'))[:80])
        print('errors:', errs); await b.close()
asyncio.run(main())
