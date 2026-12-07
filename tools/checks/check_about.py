import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("http://127.0.0.1:8811/sightline.htm"); await pg.fill("#user","demo"); await pg.fill("#pass","demo"); await pg.click("#loginBtn"); await pg.wait_for_selector(".tile")
        await pg.click('#menuBtn'); await pg.wait_for_timeout(300); await pg.click('#aboutBtn'); await pg.wait_for_timeout(400)
        print('about:', await pg.text_content('#aboutVer'))
        await pg.evaluate("navigator.clipboard && 0")
        print('diag first line:', await pg.evaluate("typeof diagText === 'function' ? diagText().split('\\n')[0] : 'n/a'"))
        print(errs); await b.close()
asyncio.run(main())
