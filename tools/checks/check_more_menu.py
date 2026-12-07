import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs=[]
        pg = await (await b.new_context(viewport={"width":390,"height":844}, device_scale_factor=2, accept_downloads=True)).new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("http://127.0.0.1:8811/sightline.htm"); await pg.fill("#user","demo"); await pg.fill("#pass","demo"); await pg.click("#loginBtn"); await pg.wait_for_selector(".tile")
        await pg.click(".tabs button[data-tab=alerts]"); await pg.wait_for_selector('.alert'); await pg.click('.alert >> nth=1'); await pg.wait_for_timeout(1200)
        await pg.click('#playBtn'); await pg.wait_for_timeout(500)
        print('subtitle when paused:', await pg.text_content('#vTime'))
        await pg.click('#vMark'); await pg.wait_for_timeout(300)
        print('sheet buttons:', await pg.evaluate("[...document.querySelectorAll('.mkacts button')].filter(b => !b.hidden).map(b => b.textContent).join(' / ')"), '| flag rows', await pg.is_visible('#mkFlag'))
        await pg.click('#markMotion'); await pg.wait_for_timeout(200)
        print('after tap:', await pg.text_content('#markMotionTxt'), '| MB.on', await pg.evaluate("MB.on"), '| stored', await pg.evaluate("localStorage.getItem('bis_motion')"))
        await pg.screenshot(path='shots/more2-390.png')
        await pg.click('#mkDone'); await pg.wait_for_timeout(200)
        await pg.screenshot(path='shots/bar2-alert-390.png', clip={'x':0,'y':0,'width':390,'height':64})
        print('pip click (no video here):'); await pg.click('#vPip'); await pg.wait_for_timeout(300); print('  toast:', await pg.evaluate("[...document.querySelectorAll('.toast')].pop().textContent"))
        await pg.click('#vDl'); await pg.wait_for_timeout(300); print('download sheet:', await pg.text_content('#dlTitle'))
        print(errs); await b.close()
asyncio.run(main())
