import asyncio, sys
from playwright.async_api import async_playwright
F='/home/claude/barur-site/assets/fonts'
CSS=f"""@font-face{{font-family:P;src:url(file://{F}/plex-he-700.woff2);font-weight:700}}
@font-face{{font-family:P;src:url(file://{F}/plex-he-600.woff2);font-weight:600}}
html,body{{margin:0;width:1080px;height:1920px;background:transparent;direction:rtl;font-family:P}}
.dot{{display:inline-block;width:22px;height:22px;border-radius:50%;background:#5FC4B2;box-shadow:0 0 0 7px rgba(95,196,178,.28)}}
"""
FULL="""<div style="position:absolute;top:296px;right:156px;left:300px;height:96px;display:flex;align-items:stretch;box-shadow:0 8px 24px rgba(0,0,0,.3)">
 <div style="background:#FFD23F;color:#0F2A47;font-weight:700;font-size:38px;display:flex;align-items:center;gap:14px;padding:0 22px"><svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="#0F2A47" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10v4h3l7 4V6L6 10H3z" fill="#0F2A47"/><path d="M16.5 8.5a5 5 0 0 1 0 7"/><path d="M19 6a8.5 8.5 0 0 1 0 12"/></svg>עדכון</div>
 <div style="flex:1;background:#0F2A47;color:#fff;font-weight:700;font-size:42px;display:flex;align-items:center;padding:0 26px">נדל״ן ומימון</div></div>"""
SMALL="""<div style="position:absolute;top:316px;left:290px;height:60px;display:flex;align-items:stretch;border-radius:6px;overflow:hidden;box-shadow:0 6px 16px rgba(0,0,0,.25)">
 <div style="background:#FFD23F;display:flex;align-items:center;padding:0 12px"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0F2A47" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10v4h3l7 4V6L6 10H3z" fill="#0F2A47"/><path d="M16.5 8.5a5 5 0 0 1 0 7"/><path d="M19 6a8.5 8.5 0 0 1 0 12"/></svg></div>
 <div style="background:rgba(15,42,71,.94);color:#fff;font-weight:600;font-size:30px;display:flex;align-items:center;padding:0 18px">עדכון נדל״ן ומימון</div></div>"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1920})
        for n,h in (('full',FULL),('small',SMALL)):
            await pg.set_content(f'<style>{CSS}</style>{h}'); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'{n}.png',omit_background=True)
        await b.close()
asyncio.run(main())
