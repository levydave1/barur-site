#!/usr/bin/env python3
"""Comic-style overlay renderer for the "שאלתם" series.
Usage: python3 -I comicgen.py <spec-module-name> <out.mp4>
Spec (social/explainer/specs/<name>.py) defines RAW, WORDS, SCRIPT and:
  HOOK   = dict(q="question html", until="anchor", shift=650)  # paper panel + bubble; avatar pushed down
  VERDICT= dict(at="anchor", until="anchor", text="לא נכון!") or None
  CAPS   = [(html, start_anchor)]   # yellow comic caption boxes; <b>..</b> = turquoise highlight
  SLIDE  = dict(at, until, title, items=[(text, anchor)])  or None
  CTA    = dict(at="anchor", html="...")
  ZOOM   = [(anchor, factor)]  # zoom level from that word on (1.0 = none)
Anchors are words of SCRIPT ('w#2' = 2nd occurrence); timing comes from WORDS via alignment.
"""
import asyncio, importlib.util, json, os, subprocess, sys, difflib, base64

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
PUNCT = '.,!?:;"\'״׳()-–—…'
def norm(w): return w.strip().strip(PUNCT).strip()

def align(script, words):
    toks = script.split(); A = [norm(t) for t in toks]; B = [norm(w['w']) for w in words]
    out = [None]*len(toks)
    sm = difflib.SequenceMatcher(a=A, b=B, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2-i1): out[i1+k] = (words[j1+k]['s'], words[j1+k]['e'])
        elif j2 > j1:
            s0, e0 = words[j1]['s'], words[j2-1]['e']; n = i2-i1
            for k in range(n): out[i1+k] = (s0+(e0-s0)*k/n, s0+(e0-s0)*(k+1)/n)
    last = 0.0
    for i in range(len(out)):
        if out[i] is None: out[i] = (last, last)
        last = out[i][1]
    return [{'w': t, 's': a, 'e': b} for t, (a, b) in zip(toks, out)]

class T:
    def __init__(s, w): s.w = w
    def at(s, a):
        if isinstance(a, (int, float)): return float(a)
        name, _, n = a.partition('#'); n = int(n or 1); c = 0
        for x in s.w:
            if norm(x['w']) == norm(name):
                c += 1
                if c == n: return x['s']
        raise KeyError(a)

def b64(p, mime):
    return f"data:{mime};base64," + base64.b64encode(open(p, 'rb').read()).decode()

FONTS = f"{ROOT}/assets/fonts"
def css():
    k = b64(f"{HERE}/banner/karantina.woff2", 'font/woff2')
    p7 = b64(f"{FONTS}/plex-he-700.woff2", 'font/woff2')
    p5 = b64(f"{FONTS}/plex-he-500.woff2", 'font/woff2')
    l7 = b64(f"{FONTS}/plex-la-700.woff2", 'font/woff2')
    return f"""
@font-face{{font-family:K;src:url({k});font-weight:700}}
@font-face{{font-family:P;src:url({p7});font-weight:700;unicode-range:U+0590-05FF}}
@font-face{{font-family:P;src:url({l7});font-weight:700}}
@font-face{{font-family:K2;src:url({k});font-weight:700;unicode-range:U+0590-05FF}}
@font-face{{font-family:K2;src:url({l7});font-weight:700}}
@font-face{{font-family:P;src:url({p5});font-weight:500;unicode-range:U+0590-05FF}}
@font-face{{font-family:P;src:url({l7});font-weight:500}}
html,body{{margin:0;width:1080px;height:1920px;background:transparent;direction:rtl;font-family:P;overflow:hidden}}
*{{box-sizing:border-box}}
.paper{{background:#F5F3EE;background-image:radial-gradient(rgba(15,42,71,.16) 3.2px,transparent 3.6px);background-size:22px 22px}}
.cap{{position:absolute;right:90px;left:90px;display:flex;flex-direction:column;align-items:center;gap:12px}}
.cap span{{display:inline-block;background:#FFD23F;color:#111;font-weight:700;font-size:60px;line-height:1.18;padding:10px 26px 14px;border:6px solid #111;box-shadow:9px 9px 0 #111;text-align:center}}
.cap b{{background:#5FC4B2;padding:0 10px;border:4px solid #111;margin:0 2px}}
.cap span:nth-child(odd){{transform:rotate(-1.2deg)}} .cap span:nth-child(even){{transform:rotate(.8deg)}}
.tag{{position:absolute;font-family:K;color:#111;background:#5FC4B2;border:7px solid #111;box-shadow:8px 8px 0 #111}}
.bubble{{position:absolute;background:#fff;border:9px solid #111;border-radius:60px;padding:42px 52px 46px;color:#111;box-shadow:12px 12px 0 rgba(0,0,0,.85)}}
.who{{display:flex;align-items:center;gap:18px;font-size:34px;font-weight:500;color:#667;margin-bottom:16px}}
.av{{width:56px;height:56px;border-radius:50%;background:#c9ced6;border:4px solid #111}}
.q{{font-size:60px;font-weight:700;line-height:1.25}}
"""

async def shots(items, tmp):
    from playwright.async_api import async_playwright
    st = css()
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        for name, html in items:
            await pg.set_content(f"<html><head><style>{st}</style></head><body>{html}</body></html>")
            await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(120)
            await pg.screenshot(path=f"{tmp}/{name}.png", omit_background=True)
        await b.close()

def main():
    name, out = sys.argv[1], sys.argv[2]
    spec = importlib.util.spec_from_file_location(name, f"{HERE}/specs/{name}.py")
    S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
    words = json.load(open(S.WORDS))['words']
    t = T(align(S.SCRIPT, words))
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', S.RAW]).decode())
    tmp = f"/tmp/cg_{name}"; os.makedirs(tmp, exist_ok=True)
    logo = b64(f"{HERE}/banner/logo.png", 'image/png')
    items = []; ov = []  # ov: (png, start, end, fade_in)

    H = S.HOOK; h_end = t.at(H['until']); h_from = t.at(H['from']) if H.get('from') else 0.0
    items.append(('hook', f"""
<div class="paper" style="position:absolute;left:0;right:0;top:0;height:1060px;clip-path:polygon(0 0,100% 0,100% 88%,0 100%)"></div>
<svg width="1080" height="1060" style="position:absolute;top:0;left:0"><line x1="0" y1="1060" x2="1080" y2="933" stroke="#111" stroke-width="16"/></svg>
<img src="{logo}" style="position:absolute;left:20px;top:260px;width:269px;filter:brightness(0) saturate(100%) invert(13%) sepia(36%) saturate(1600%) hue-rotate(186deg)">
<div class="tag" style="top:300px;right:96px;font-size:76px;padding:0 30px 6px;transform:rotate(2deg)">שאלתם</div>
<div class="bubble" style="right:80px;left:120px;top:440px">
  <div class="who"><span class="av"></span>שאלה מקבוצת משכנתאות</div><div class="q">{H['q']}</div></div>
<svg width="1080" height="1920" style="position:absolute;top:0;left:0">
  <path d="M330 {H.get('tail_y',868)} L300 1010 L440 {H.get('tail_y',868)+4} Z" fill="#fff" stroke="#111" stroke-width="9" stroke-linejoin="round"/>
  <path d="M318 {H.get('tail_y',868)-8} L455 {H.get('tail_y',868)-8}" stroke="#fff" stroke-width="14"/></svg>"""))
    ov.append(('hook', h_from, h_end, 'slide'))
    # persistent small logo + tag after hook
    items.append(('brand', f"""<img src="{logo}" style="position:absolute;left:20px;top:260px;width:269px">
<div class="tag" style="top:318px;left:300px;font-size:46px;padding:0 18px 4px;border-width:5px;box-shadow:5px 5px 0 #111;transform:rotate(-2deg)">שאלתם</div>"""))
    if h_from > 0.05: ov.append(('brand', 0, h_from, 0))
    ov.append(('brand', h_end, dur, 0.2))

    V = getattr(S, 'VERDICT', None)
    if V:
        cy = V.get('y', 1080)
        items.append(('verdict', f"""
<svg width="1080" height="1920" style="position:absolute;inset:0"><g stroke="#fff" stroke-opacity=".8" stroke-linecap="round">
 <line x1="540" y1="{cy}" x2="-40" y2="{cy-320}" stroke-width="10"/><line x1="540" y1="{cy}" x2="1120" y2="{cy-340}" stroke-width="10"/>
 <line x1="540" y1="{cy}" x2="-60" y2="{cy+340}" stroke-width="8"/><line x1="540" y1="{cy}" x2="1140" y2="{cy+360}" stroke-width="8"/></g>
 <polygon transform="translate(540 {cy}) rotate(-6) scale(.92)" fill="#FFD23F" stroke="#111" stroke-width="12" stroke-linejoin="round"
 points="0,-300 70,-190 200,-260 175,-120 330,-110 220,-10 340,90 190,110 230,250 90,170 20,300 -50,175 -190,250 -165,110 -330,100 -215,0 -320,-120 -170,-125 -200,-265 -70,-185"/></svg>
<div style="position:absolute;top:{cy-105}px;left:0;right:0;text-align:center;transform:rotate(-6deg);font-family:K2;font-size:{V.get('size',190)}px;line-height:1;color:#E63B2E;-webkit-text-stroke:10px #111;paint-order:stroke fill;text-shadow:10px 10px 0 #111">{V['text']}</div>"""))
        ov.append(('verdict', t.at(V['at']), t.at(V['until']), 0.08))

    SLS = getattr(S, 'SLIDES', None) or ([S.SLIDE] if getattr(S, 'SLIDE', None) else [])
    for si, SL in enumerate(SLS):
        def slide(n):
            rows = ''.join(f"""<div style="display:flex;align-items:center;gap:24px;margin-top:22px;display:{'flex' if i < n else 'none'}">
 <div style="font-family:{'P' if SL.get('badge_size') else 'K2'};font-weight:700;white-space:nowrap;font-size:{SL.get('badge_size',110)}px;line-height:{'1.25' if SL.get('badge_size') else '.8'};color:#111;background:{'#FFD23F' if i % 2 == 0 else '#5FC4B2'};border:6px solid #111;min-width:110px;text-align:center;padding:0 12px 10px">{(SL.get('badges') or [str(k+1) for k in range(9)])[i]}</div>
 <div style="font-size:56px;font-weight:700;color:#111">{txt}</div></div>""" for i, (txt, _) in enumerate(SL['items']))
            return f"""<div class="paper" style="position:absolute;top:{SL.get('y',900)}px;right:80px;left:96px;padding:34px 48px 40px;border:9px solid #111;transform:rotate(-1.5deg);box-shadow:16px 16px 0 #111">
 <div style="font-family:K2;font-size:96px;line-height:1;color:#0F2A47">{SL['title']}</div>{('<div style="font-size:40px;font-weight:700;color:#0F2A47;margin-top:10px">'+SL['sub']+'</div>') if SL.get('sub') else ''}<div style="height:8px;background:#111;margin:18px 0 6px"></div>{rows}</div>"""
        s0, s1 = t.at(SL['at']), t.at(SL['until'])
        marks = [s0] + [t.at(a) for _, a in SL['items']] + [s1]
        for n in range(len(SL['items'])+1):
            items.append((f's{si}_{n}', slide(n)))
            ov.append((f's{si}_{n}', marks[n], marks[n+1], 0.15 if n == 0 else 0))

    caps = S.CAPS
    for i, (html, a) in enumerate(caps):
        st = t.at(a); en = t.at(caps[i+1][1]) if i+1 < len(caps) else t.at(S.CTA['at'])
        y = S.CAP_Y_SLIDE if any(t.at(x['at']) <= st < t.at(x['until']) for x in SLS) else S.CAP_Y
        if not html: continue
        spans = ''.join((f"<span style='font-size:92px;padding:6px 34px 12px'>{ln[1:]}</span>" if ln.startswith('!') else f"<span>{ln}</span>") for ln in html.split('\n'))
        items.append((f'c{i}', f'<div class="cap" style="top:{y}px">{spans}</div>'))
        ov.append((f'c{i}', st, en, 0))

    ST = getattr(S, 'STAMP', None)
    if ST:
        items.append(('stamp', f"""<div style="position:absolute;top:{ST.get('y',1080)}px;left:0;right:0;display:flex;justify-content:center">
 <div style="background:#fff;border:12px solid #111;border-radius:28px;padding:34px 60px;transform:rotate(-8deg);box-shadow:16px 16px 0 #111">
 <img src="{logo}" style="width:420px;display:block;filter:brightness(0) saturate(100%) invert(13%) sepia(36%) saturate(1600%) hue-rotate(186deg)"></div></div>"""))
        ov.append(('stamp', t.at(ST['at']), t.at(ST['until']), 'pop'))
    C = S.CTA
    items.append(('cta', f"""<div class="bubble" style="right:110px;left:180px;top:{C.get('y',1010)}px;border-radius:70px;text-align:center">
 <div class="q" style="font-size:70px">{C['html']}</div></div>
<svg width="1080" height="1920" style="position:absolute;top:0;left:0"><path d="M640 {C.get('y',1010)+12} L600 {C.get('y',1010)-110} L740 {C.get('y',1010)+12} Z" fill="#fff" stroke="#111" stroke-width="9" stroke-linejoin="round"/>
<path d="M630 {C.get('y',1010)+20} L752 {C.get('y',1010)+20}" stroke="#fff" stroke-width="14"/></svg>"""))
    ov.append(('cta', t.at(C['at']), dur, 0.12))

    asyncio.run(shots(items, tmp))

    # video plane: hook = avatar pushed down; zoom levels after
    shift = H.get('shift', 650)
    zs = [(t.at(a), f) for a, f in S.ZOOM]
    zexpr = '1'
    for st, f in zs: zexpr = f"if(gte(t,{st:.3f}),{f},{zexpr})"
    inputs = ['-i', S.RAW]
    fc = [f"[0:v]split=2[va][vb]",
          f"[va]scale=1080:1920,pad=1080:{1920+shift}:0:{shift}:color=0x222222,crop=1080:1920:0:'{shift}-{shift}*min(1\\,max(0\\,(t-{h_from:.3f})/0.3))'[vh]",
          f"[vb]scale=w='trunc(1080*{zexpr}/2)*2':h='trunc(1920*{zexpr}/2)*2':eval=frame:flags=lanczos,crop=1080:1920:(iw-1080)/2:(ih-1920)*0.30[vz]",
          f"[vz][vh]overlay=0:0:enable='between(t,{h_from:.3f},{h_end:.3f})'[v0]"]
    last = 'v0'
    for k, (png, a, b, fi) in enumerate(ov):
        inputs += ['-loop', '1', '-t', f'{dur:.3f}', '-i', f'{tmp}/{png}.png']
        idx = k + 1
        if fi == 'slide':
            fc.append(f"[{idx}:v]format=rgba[o{k}]")
            fc.append(f"[{last}][o{k}]overlay=0:'-1100*max(0\\,1-(t-{a:.3f})/0.3)':enable='between(t,{a:.3f},{b:.3f})'[w{k}]")
        elif fi == 'pop':
            fc.append(f"[{idx}:v]format=rgba,fade=in:st={a:.3f}:d=0.06:alpha=1,scale=w='1080*(1+0.35*min(1\\,max(0\\,1-(t-{a:.3f})/0.18)))':h='1920*(1+0.35*min(1\\,max(0\\,1-(t-{a:.3f})/0.18)))':eval=frame[o{k}]")
            fc.append(f"[{last}][o{k}]overlay='(W-w)/2':'(H-h)/2':enable='between(t,{a:.3f},{b:.3f})'[w{k}]")
        else:
            fc.append(f"[{idx}:v]format=rgba" + (f",fade=in:st={a:.3f}:d={fi}:alpha=1" if fi else '') + f"[o{k}]")
            fc.append(f"[{last}][o{k}]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[w{k}]")
        last = f'w{k}'
    cmd = ['ffmpeg', '-nostdin', '-y', '-loglevel', 'warning', *inputs, '-filter_complex', ';'.join(fc),
           '-map', f'[{last}]', '-map', '0:a', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    print('wrote', out)

if __name__ == '__main__':
    main()
