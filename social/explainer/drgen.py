"""דקה רלוונטית renderer (21.12.2026).
Usage: python3 -I drgen.py <spec_module> [out.mp4]   (PREVIEW=1 renders stills only)
Look: full-frame avatar; site logo top left; captions as navy marker lines with one
turquoise-highlighted phrase that lights up when it is spoken; paper "clipping" slides (torn edge, slight tilt)
that drop in. Everything stays inside x 60..924, y 300..1520 (TikTok/Reels UI + 4:5 feed crop).
Spec: RAW, WORDS, SCRIPT (exact TTS text), CAPS [(text with *hl*, start_anchor, hl_anchor|None, style)],
SLIDES [(html, start_anchor, end_anchor, top_px, checks=[(anchor, x, y)])]. Anchors: word as spoken, 'w#2' = 2nd.
"""
import sys, os, json, re, subprocess, importlib, difflib
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(f'{HERE}/../..')
sys.path.insert(0,f'{HERE}/specs')
PUNCT=',.?:!;"\'״׳…-–'
def norm(w): return w.strip().strip(PUNCT).strip()
NAVY='#0F2A47'; HL='#5FC4B2'; PAPER='#F5F3EE'
W,H=1080,1920; SAFE_R=156; SAFE_L=60

def align(ww,txt):
    toks=txt.split(); A=[norm(t) for t in toks]; B=[norm(w['w']) for w in ww]; out=[None]*len(toks)
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
        if tag=='equal':
            for k in range(i2-i1): out[i1+k]=(ww[j1+k]['s'],ww[j1+k]['e'])
        elif tag=='replace' and j2>j1:
            s0,e0=ww[j1]['s'],ww[j2-1]['e']; L=[len(t)+1 for t in toks[i1:i2]]; tot=sum(L); acc=0
            for k in range(i2-i1): a=s0+(e0-s0)*acc/tot; acc+=L[k]; out[i1+k]=(a,s0+(e0-s0)*acc/tot)
    for i in range(len(out)):
        if out[i] is None:
            j=i
            while j<len(out) and out[j] is None: j+=1
            s0=out[i-1][1] if i>0 else 0.0; e0=out[j][0] if j<len(out) else ww[-1]['e']; n=j-i
            for k in range(n): out[i+k]=(s0+(e0-s0)*k/n,s0+(e0-s0)*(k+1)/n)
    return [{'w':t,'s':a,'e':b} for t,(a,b) in zip(toks,out)]

class T:
    def __init__(s,words): s.w=words
    def at(s,a):
        if isinstance(a,(int,float)) and not isinstance(a,bool): return float(a)
        name,_,n=a.partition('#'); n=int(n or 1); c=0
        for x in s.w:
            if norm(x['w'])==norm(name):
                c+=1
                if c==n: return x['s']
        raise KeyError(a)

FONT=f'{ROOT}/assets/fonts'
CSS=f'''@font-face{{font-family:P;src:url(file://{FONT}/plex-he-700.woff2);font-weight:700;unicode-range:U+0590-05FF}}
@font-face{{font-family:P;src:url(file://{FONT}/plex-he-600.woff2);font-weight:600;unicode-range:U+0590-05FF}}
@font-face{{font-family:P;src:url(file://{FONT}/plex-he-500.woff2);font-weight:500;unicode-range:U+0590-05FF}}
@font-face{{font-family:P;src:url(file://{FONT}/plex-la-700.woff2);font-weight:700}}
@font-face{{font-family:P;src:url(file://{FONT}/plex-la-600.woff2);font-weight:600}}
@font-face{{font-family:P;src:url(file://{FONT}/plex-la-400.woff2);font-weight:500}}
html,body{{margin:0;background:transparent}} body{{width:{W}px;height:{H}px;position:relative;font-family:P,Arial,sans-serif;direction:rtl}}
.mk{{-webkit-box-decoration-break:clone;box-decoration-break:clone}}
.paper{{background:{PAPER};color:{NAVY};clip-path:polygon(0 0,100% 0,100% 93%,96% 97%,91% 94%,86% 98%,80% 95%,74% 99%,68% 95%,61% 98%,55% 94%,49% 98%,43% 95%,37% 99%,31% 95%,25% 98%,19% 94%,13% 98%,7% 95%,3% 98%,0 95%)}}
.hl{{background:linear-gradient(176deg,transparent 14%,{HL} 14%,{HL} 92%,transparent 92%);padding:0 8px}}'''

def cap_html(text,lit,style,top):
    def rep(m): return f'<span style="background:{HL if lit else NAVY};color:{NAVY if lit else "#fff"};padding:0 8px;margin:0 -4px;{"white-space:nowrap" if len(m.group(1))<=12 else ""}">{m.group(1)}</span>'
    body=re.sub(r'\*(.+?)\*',rep,text).replace('\n','<br>')
    fs=76 if style=='hook' else 58
    return f'<div id="el" style="position:absolute;right:{SAFE_R}px;left:{SAFE_L}px;top:{top}px;text-align:center;font-weight:700;font-size:{fs}px;line-height:1.62;text-wrap:balance"><span class="mk" style="background:{NAVY};color:#fff;padding:6px 20px">{body}</span></div>'

def shoot(page,inner,path):
    page.set_content(f'<html><head><style>{CSS}</style></head><body>{inner}</body></html>')
    page.evaluate('document.fonts.ready'); page.wait_for_timeout(60)
    el=page.locator('#el'); bb=el.bounding_box()
    pad=40; clip={'x':max(0,bb['x']-pad),'y':max(0,bb['y']-pad),'width':min(W,bb['width']+2*pad),'height':min(H-max(0,bb['y']-pad),bb['height']+2*pad)}
    page.screenshot(path=path,clip=clip,omit_background=True); return int(clip['x']),int(clip['y'])

def build(spec,out):
    words=json.load(open(spec.WORDS))['words']; t=T(align(words,spec.SCRIPT))
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',spec.RAW]))
    tmp=f'/tmp/dr_{spec.NAME}'; os.makedirs(tmp,exist_ok=True)
    from playwright.sync_api import sync_playwright
    layers=[]   # (png,x,y,start,end,anim)
    with sync_playwright() as p:
        b=p.chromium.launch(); page=b.new_page(viewport={'width':W,'height':H})
        logo=f'{ROOT}/assets/img/logo-horizontal-white.svg'
        xy=shoot(page,f'<div id="el" style="position:absolute;top:300px;left:{SAFE_L}px;display:flex;flex-direction:column;align-items:flex-end;gap:8px"><img src="data:image/svg+xml;base64,{__import__('base64').b64encode(open(logo,'rb').read()).decode()}" style="height:68px;filter:drop-shadow(0 2px 10px rgba(10,30,51,.6))"></div>',f'{tmp}/logo.png')
        layers.append((f'{tmp}/logo.png',*xy,0,dur,None))
        # slides
        active=[]
        for i,sl in enumerate(spec.SLIDES):
            html,a0,a1,top=sl[:4]; checks=sl[4] if len(sl)>4 else []
            s0=t.at(a0)-0.15; s1=t.at(a1)-0.1 if a1 else dur
            xy=shoot(page,f'<div id="el" style="position:absolute;right:{SAFE_R+12}px;left:{SAFE_L+12}px;top:{top}px;transform:rotate({sl[5] if len(sl)>5 else -1.4}deg);filter:drop-shadow(0 20px 36px rgba(0,0,0,.35))">{html}</div>',f'{tmp}/s{i}.png')
            from PIL import Image
            bottom=xy[1]+Image.open(f'{tmp}/s{i}.png').height-40
            layers.append((f'{tmp}/s{i}.png',*xy,s0,s1,'drop')); active.append((s0,s1,bottom,html))
            rot=sl[5] if len(sl)>5 else -1.4
            for j,(ca,vhtml) in enumerate(checks):
                xy=shoot(page,f'<div id="el" style="position:absolute;right:{SAFE_R+12}px;left:{SAFE_L+12}px;top:{top}px;transform:rotate({rot}deg);filter:drop-shadow(0 20px 36px rgba(0,0,0,.35))">{vhtml}</div>',f'{tmp}/s{i}v{j}.png')
                layers.append((f'{tmp}/s{i}v{j}.png',*xy,t.at(ca),s1,'out'))
        # captions
        caps=spec.CAPS
        for i,(txt,a0,ah,style) in enumerate(caps):
            s0=t.at(a0)-0.05; s1=(t.at(caps[i+1][1])-0.05) if i+1<len(caps) else dur
            mid=(s0+s1)/2; top=None
            for (q0,q1,stop,_) in active:
                if q0<=mid<q1: top=stop+24
            if top is None: top=1040 if style=='hook' else 1180
            th=t.at(ah) if ah else None
            if th is None or '*' not in txt:
                xy=shoot(page,cap_html(txt,True,style,top),f'{tmp}/c{i}.png'); layers.append((f'{tmp}/c{i}.png',*xy,s0,s1,None))
            else:
                th=max(s0,th-0.05)
                if th>s0+0.05:
                    xy=shoot(page,cap_html(txt,False,style,top),f'{tmp}/c{i}a.png'); layers.append((f'{tmp}/c{i}a.png',*xy,s0,th,None))
                xy=shoot(page,cap_html(txt,True,style,top),f'{tmp}/c{i}b.png'); layers.append((f'{tmp}/c{i}b.png',*xy,th,s1,None))
        b.close()
    args=['ffmpeg','-y','-loglevel','error','-i',spec.RAW]
    fc=[]; last='0:v'
    cam=getattr(spec,'CAM',[])
    rawb=getattr(spec,'RAW_B',None)
    if rawb: args+=['-i',rawb]
    nin=2 if rawb else 1
    if cam:
        # CAM: [(anchor, zoom, 'A'|'B')] hard cuts. B = second camera angle lip-synced to the same audio.
        pts=[(max(0,t.at(c[0])-0.04),c[1],(c[2] if len(c)>2 else 'A')) for c in cam]
        def zx(src):
            e='1'
            for s0,z,sr in reversed(pts):
                if sr==src: e=f'if(gte(t,{s0:.3f}),{z},{e})'
            return e
        fy=getattr(spec,'CAM_FOCUS_Y',0.22)
        def zoomed(i,src,lab): return f"[{i}:v]scale=w='trunc({W}*{zx(src)}/2)*2':h='trunc({H}*{zx(src)}/2)*2':eval=frame:flags=lanczos,crop={W}:{H}:(iw-{W})/2:(ih-{H})*{fy}[{lab}]"
        fc.append(zoomed(0,'A','ca')); last='ca'
        if rawb:
            fc.append(zoomed(1,'B','cb'))
            win=[]
            for k,(s0,z,sr) in enumerate(pts):
                if sr=='B':
                    e=pts[k+1][0] if k+1<len(pts) else dur
                    win.append(f'between(t,{s0:.3f},{e:.3f})')
            fc.append(f"[ca][cb]overlay=0:0:enable='{'+'.join(win)}'[cam]"); last='cam'
    for k,(png,x,y,s0,s1,anim) in enumerate(layers):
        args+=['-loop','1','-t',f'{dur:.3f}','-i',png]
        n=k+nin
        if anim=='drop':
            fc.append(f'[{n}:v]format=rgba,fade=in:st={s0:.3f}:d=0.3:alpha=1,fade=out:st={max(s0,s1-0.25):.3f}:d=0.25:alpha=1[l{n}]')
            ye=f"{y}-50*max(0\\,1-(t-{s0:.3f})/0.3)"
        elif anim=='out':
            fc.append(f'[{n}:v]format=rgba,fade=out:st={max(s0,s1-0.25):.3f}:d=0.25:alpha=1[l{n}]'); ye=str(y)
        else:
            fc.append(f'[{n}:v]format=rgba[l{n}]'); ye=str(y)
        fc.append(f"[{last}][l{n}]overlay=x={x}:y='{ye}':enable='between(t,{s0:.3f},{s1:.3f})':eval=frame[v{n}]"); last=f'v{n}'
    args+=['-filter_complex',';'.join(fc),'-map',f'[{last}]','-map','0:a','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',out]
    sp=float(getattr(spec,'SPEED',1.15))   # David, 22.12.2026: final videos at 1.15x (picture + sound together, pauses kept)
    if abs(sp-1)>1e-3:
        base=out[:-4]+'.x1.mp4'; args[-1]=base
        subprocess.run(args,check=True)
        subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-i',base,'-filter_complex',f'[0:v]setpts=PTS/{sp}[v];[0:a]atempo={sp}[a]',
                        '-map','[v]','-map','[a]','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','160k','-movflags','+faststart',out],check=True)
    else:
        subprocess.run(args,check=True)
    print('wrote',out)

if __name__=='__main__':
    spec=importlib.import_module(sys.argv[1]); spec.NAME=sys.argv[1]
    build(spec, sys.argv[2] if len(sys.argv)>2 else f'/tmp/{sys.argv[1]}.mp4')
