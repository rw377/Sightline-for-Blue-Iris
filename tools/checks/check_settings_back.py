"""Pages opened from Settings have a back arrow to where they came from. Start the fake server on port 8811 first."""
import asyncio
from playwright.async_api import async_playwright
PAGES = [("#legendBtn", "legendSheet"), ("#sensBtn", "sensSheet"), ("#groupsBtn", "groupsSheet"), ("#afBtn", "afSheet"), ("#amxBtn", "amxSheet"),
         ("#srvBtn", "srvSheet"), ("#logBtn", "logSheet"), ("#actBtn", "actSheet"), ("#aboutBtn", "aboutSheet")]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await (await b.new_context(viewport={"width": 1280, "height": 900})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("http://127.0.0.1:8811/sightline.htm"); await pg.evaluate("localStorage.clear(); localStorage.setItem('bis_tip_af','1')")
        await pg.reload(); await pg.fill("#user", "demo"); await pg.fill("#pass", "demo"); await pg.click("#loginBtn"); await pg.wait_for_selector(".tile")
        for btn, sheet in PAGES:
            await pg.click("#menuBtn"); await pg.wait_for_timeout(250)
            await pg.click(btn); await pg.wait_for_timeout(350)
            arrow = await pg.is_visible(f"#{sheet} .sheetback")
            if sheet == "amxSheet": await pg.screenshot(path="shots/back-amx.png")
            if sheet == "srvSheet": await pg.screenshot(path="shots/back-srv.png")
            await pg.click(f"#{sheet} .sheetback"); await pg.wait_for_timeout(350)
            print(f"{sheet:12} arrow {arrow} | back to Settings {await pg.is_visible('#sheet')} | {sheet} closed {await pg.is_hidden('#' + sheet)}")
            await pg.click("#setDone"); await pg.wait_for_timeout(200)
        # labels from Auto Maximize Options go back there; from the pop-up chips, back to Settings
        await pg.click("#menuBtn"); await pg.click("#amxBtn"); await pg.click('[data-amx="custom"]'); await pg.wait_for_timeout(300)
        await pg.click("#popSheet .sheetback"); await pg.wait_for_timeout(300)
        print("labels (auto maximize) -> options page", await pg.is_visible("#amxSheet"))
        await pg.click("#amxSheet .sheetback"); await pg.wait_for_timeout(300)
        print("options page -> Settings", await pg.is_visible("#sheet"))
        await pg.click('[data-pop="custom"]'); await pg.wait_for_timeout(300)
        await pg.click("#popSheet .sheetback"); await pg.wait_for_timeout(300)
        print("labels (pop-ups) -> Settings", await pg.is_visible("#sheet"), "| title was", await pg.text_content("#popLblTitle"))
        # opened some other way (not from another page): no arrow
        await pg.click("#setDone"); await pg.wait_for_timeout(200)
        await pg.evaluate("$('#legendSheet').hidden = false"); await pg.wait_for_timeout(200)
        print("legend opened on its own: arrow hidden", await pg.is_hidden("#legendSheet .sheetback"))
        await pg.keyboard.press("Escape"); await pg.evaluate("$('#legendSheet').hidden = true")
        print("errors:", errs); await b.close()
asyncio.run(main())
