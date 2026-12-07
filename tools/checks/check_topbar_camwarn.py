import asyncio
from playwright.async_api import async_playwright
async def login(pg):
    await pg.goto("http://127.0.0.1:8811/sightline.htm"); await pg.wait_for_selector('#login:not([hidden])')
    await pg.fill("#user","demo"); await pg.fill("#pass","demo"); await pg.click("#loginBtn"); await pg.wait_for_selector(".tile")
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        for W, H in ((390, 844), (1280, 800)):
            ctx = await b.new_context(viewport={"width":W,"height":H}, accept_downloads=True, device_scale_factor=2)
            pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
            reqs = []; pg.on("request", lambda r: reqs.append(r.url) if '/image/' in r.url or '/time/' in r.url or 'file/clips' in r.url else None)
            await login(pg); await pg.wait_for_timeout(1500)
            print(W, 'banner:', await pg.is_visible('#camWarn'), '|', await pg.text_content('#camWarnTxt'), '| garage tile off', await pg.evaluate("$('.tile[data-cam=Garage]').classList.contains('off')"))
            await pg.screenshot(path=f'shots/banner-{W}.png', clip={'x':0,'y':0,'width':W,'height':420})
            if W == 390:
                await pg.click('#camWarnX'); await pg.wait_for_timeout(200); print('  dismissed:', await pg.is_hidden('#camWarn'))
            # open a camera live
            await pg.click('.tile[data-cam="FrontDoor"]'); await pg.wait_for_timeout(1500)
            vis = await pg.evaluate("['vSnap','vPip','vDl','vMark'].map(id => id + ':' + (getComputedStyle($('#' + id)).display !== 'none' && !$('#' + id).hidden)).join(' ')")
            print(W, 'top bar buttons:', vis, '| pip supported:', await pg.evaluate("!!document.pictureInPictureEnabled"))
            await pg.screenshot(path=f'shots/vtop-{W}.png', clip={'x':0,'y':0,'width':W,'height':70})
            if W == 390:
                await pg.click('#vMark'); await pg.wait_for_timeout(300)
                print('  more sheet:', await pg.text_content('#markTitle'), '|', await pg.evaluate("[...document.querySelectorAll('.mkacts button')].filter(b => !b.hidden).map(b => b.textContent).join(' / ')"), '| flag rows hidden', await pg.is_hidden('#mkFlag'))
                await pg.screenshot(path='shots/more-390.png')
                async with pg.expect_download() as d: await pg.click('#markSnap')
                dd = await d.value; print('  saved:', dd.suggested_filename, '| request', [u.split('?')[0].split('/',3)[-1] + '?' + u.split('?')[1][:40] for u in reqs if 'q=95' in u][-1:])
            else:
                async with pg.expect_download() as d: await pg.click('#vSnap')
                dd = await d.value; print('  saved:', dd.suggested_filename, '| request', [u.split('?')[0].split('/',3)[-1] + '?' + u.split('?')[1][:40] for u in reqs if 'q=95' in u][-1:])
            # recording moment: go back 10 minutes
            await pg.evaluate("seek(Date.now() - 600000)"); await pg.wait_for_timeout(1200)
            if W == 390:
                await pg.click('#vMark'); await pg.wait_for_timeout(300)
                async with pg.expect_download() as d: await pg.click('#markSnap')
            else:
                async with pg.expect_download() as d: await pg.click('#vSnap')
            dd = await d.value; print('  rec saved:', dd.suggested_filename, '| request', [u.split('?')[0].split('/',3)[-1] + '?' + u.split('?')[1][:70] for u in reqs if 'q=95' in u][-1:])
            await pg.click('#vBack'); await pg.wait_for_timeout(400)
            # alert on phone: ... has flag rows too
            if W == 390:
                await pg.click(".tabs button[data-tab=alerts]"); await pg.wait_for_selector('.alert'); await pg.click('.alert >> nth=0'); await pg.wait_for_timeout(1200)
                await pg.click('#vMark'); await pg.wait_for_timeout(300)
                print('  alert more sheet:', await pg.text_content('#markTitle'), '|', await pg.evaluate("[...document.querySelectorAll('.mkacts button')].filter(b => !b.hidden).map(b => b.textContent).join(' / ')"), '| flag rows', await pg.is_visible('#mkFlag'))
                await pg.screenshot(path='shots/more-alert-390.png')
                await pg.click('#mkDone'); await pg.click('#vBack'); await pg.wait_for_timeout(300)
                await pg.click(".tabs button[data-tab=live]"); await pg.wait_for_timeout(300)
            # settings: pip toggle + about build
            await pg.click('#menuBtn'); await pg.wait_for_timeout(300)
            print(W, 'pip setting visible', await pg.is_visible('#pipTgl'), '| about', await pg.evaluate("$('#aboutVer') ? $('#aboutVer').textContent : ''") or 'n/a')
            await ctx.close()
        print('errors:', errs); await b.close()
asyncio.run(main())
