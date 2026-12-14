import json, re, html, math, os, shutil, collections
APP_URL='https://apps.apple.com/us/app/mulligan-pro/id6754301611'                       # TODO: App Store link
BASEURL='https://tekgeek1.github.io/golf-courses'     # TODO: real site address (sitemap only)
e=html.escape
def slug(s): return re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',s.lower().replace("'",'').replace('&','and'))).strip('-')
def clean(n): return re.sub(r'\bAt\b','at',re.sub(r'\bOn\b','on',n)).strip()
def fkey(n):
    n=clean(n)
    if ' - ' in n: return n.split(' - ')[0].strip()
    m=re.match(r'^.*\bCourse at (.+)$',n)
    return m.group(1) if m else n
def dist(a,b):
    dx=(a['lng']-b['lng'])*math.cos(math.radians(a['lat'])); dy=a['lat']-b['lat']; return dx*dx+dy*dy
CSS='''<style>
:root{--bg:#fff;--fg:#1a1f1c;--mu:#5d665f;--ac:#1f6b3a;--ln:#dde3de;--card:#f5f8f5}
@media(prefers-color-scheme:dark){:root{--bg:#111513;--fg:#e8ede9;--mu:#9aa59c;--ac:#5fc07f;--ln:#2a312c;--card:#181d1a}}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 -apple-system,system-ui,sans-serif}
main{max-width:760px;margin:0 auto;padding:24px 16px 56px}a{color:var(--ac)}
.crumb{color:var(--mu);font-size:14px}.crumb a{color:var(--mu)}h1{font-size:28px;line-height:1.2;margin:8px 0 4px}
.cta{background:var(--card);border:1px solid var(--ln);padding:16px;margin:20px 0}
.cta a.b{display:inline-block;background:var(--ac);color:#fff;padding:10px 18px;text-decoration:none;font-weight:600;margin-top:8px}
.tables{display:flex;gap:16px;flex-wrap:wrap}table{border-collapse:collapse;flex:1;min-width:200px}
caption{text-align:left;font-weight:600;padding:4px 0}th,td{border-bottom:1px solid var(--ln);padding:4px 8px;text-align:center}
th{color:var(--mu);font-size:13px;font-weight:500}ul{padding-left:20px}li span{color:var(--mu)}
footer{color:var(--mu);font-size:13px;margin-top:32px}</style>'''
SITE_NAME='Mulligan Pro'
def page(title,desc,body,up,ld=''):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{ld}{CSS}</head><body><main>{body}</main><script data-goatcounter="https://mulligangolfpros.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script></body></html>'''
CTA=lambda:f'<div class="cta"><strong>Distances to the front, center and back of every green, free.</strong><br>Mulligan Pro is a golf GPS app with no subscription and no paywall on the basics.<br><a class="b" href="{APP_URL}">Get Mulligan Pro on the App Store</a></div>'
def tbl(sl,label):
    t=sum(h['par'] for h in sl)
    b=''.join(f"<tr><td>{h['n']}</td><td>{h['par']}</td><td>{h['hcp'] or '–'}</td></tr>" for h in sl)
    return f'<table><caption>{label} · par {t}</caption><thead><tr><th>Hole</th><th>Par</th><th>Hdcp</th></tr></thead><tbody>{b}</tbody></table>'
def facts(r):
    hs=r['h']; pars=[h['par'] for h in hs]
    s=f"{r['name']} is {'an' if r['hole_count']==18 else 'a'} {r['hole_count']}-hole course in {r['city']}, {r['sname']}. It plays to par {r['par']} with "
    parts=[f"{pars.count(k)} par {k}{'s' if pars.count(k)!=1 else ''}" for k in (3,4,5) if pars.count(k)]
    s+=', '.join(parts[:-1])+(' and ' if len(parts)>1 else '')+parts[-1]+'.'
    hc={h['n']:int(h['hcp']) for h in hs if h['hcp'] not in (None,'')}
    if len(hc)==len(hs):
        hard=min(hc,key=hc.get); easy=max(hc,key=hc.get)
        s+=f" Hole {hard} is rated the hardest (handicap {hc[hard]}) and hole {easy} the easiest (handicap {hc[easy]})."
    if r['p3']: s+=' This is a par-3 course.'
    return s
