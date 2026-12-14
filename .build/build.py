import json,re,os,shutil,collections,glob
exec(open(os.path.join(os.path.dirname(__file__),'lib_head.py')).read())
NAMES=dict(AL='Alabama',AR='Arkansas',AZ='Arizona',CA='California',CO='Colorado',CT='Connecticut',DC='District of Columbia',DE='Delaware',FL='Florida',GA='Georgia',HI='Hawaii',IA='Iowa',ID='Idaho',IL='Illinois',IN='Indiana',KS='Kansas',KY='Kentucky',LA='Louisiana',MA='Massachusetts',MD='Maryland',ME='Maine',MI='Michigan',MN='Minnesota',MO='Missouri',MS='Mississippi',MT='Montana',NC='North Carolina',NE='Nebraska',NH='New Hampshire',NJ='New Jersey',NM='New Mexico',NV='Nevada',NY='New York',OH='Ohio',OK='Oklahoma',OR='Oregon',PA='Pennsylvania',RI='Rhode Island',SC='South Carolina',SD='South Dakota',TN='Tennessee',TX='Texas',UT='Utah',VA='Virginia',VT='Vermont',WA='Washington',WI='Wisconsin',WV='West Virginia')
OUTROOT=os.environ.get('OUT','site_out')
if os.path.exists(OUTROOT): shutil.rmtree(OUTROOT)
os.makedirs(OUTROOT)
summary=[]; skipped_all=[]
for fn in sorted(glob.glob('rows/*.json')):
    ST=os.path.basename(fn)[:-5]; SN=NAMES[ST]; d0=ST.lower(); OUT=f'{OUTROOT}/{d0}'
    rows=json.load(open(fn))
    bad=[r for r in rows if not r['h'] or len(r['h'])!=r['hole_count'] or any(h['par'] is None for h in r['h'])]
    skipped_all+=[(ST,r['name'],r['city']) for r in bad]
    rows=[r for r in rows if r not in bad and r['lat'] is not None and r['lng'] is not None]
    seen=collections.Counter()
    for r in rows:
        r['name']=clean(r['name']); r['cs']=slug(r['city']); r['fk']=fkey(r['name']); r['sname']=SN
        s=slug(r['name']); seen[(r['cs'],s)]+=1
        r['slug']=s if seen[(r['cs'],s)]==1 else f"{s}-{seen[(r['cs'],s)]}"
    os.makedirs(OUT)
    bycity=collections.defaultdict(list)
    for r in rows: bycity[r['cs']].append(r)
    urls=[]
    for r in rows:
        d=f"{OUT}/{r['cs']}"; os.makedirs(d,exist_ok=True)
        sib=[x for x in rows if x['fk']==r['fk'] and x['cs']==r['cs'] and x is not r]
        sibids={x['id'] for x in sib}|{r['id']}
        near=sorted((x for x in rows if x['id'] not in sibids),key=lambda x:dist(r,x))[:6]
        hs=r['h']
        tables=tbl(hs[:9],'Front nine' if len(hs)==18 else 'Holes')+(tbl(hs[9:],'Back nine') if len(hs)==18 else '')
        li=lambda xs:''.join(f"<li><a href=\"../{x['cs']}/{x['slug']}.html\">{e(x['name'])}</a> <span>{e(x['city'])} · par {x['par']}</span></li>" for x in xs)
        body=(f'<div class="crumb"><a href="../../index.html">All states</a> / <a href="../index.html">{SN}</a> / <a href="index.html">{e(r["city"])}</a></div><h1>{e(r["name"])}</h1>'
          f'<p>{e(facts(r))}</p>{CTA()}<h2>Scorecard</h2><div class="tables">{tables}</div>'
          +(f'<h2>More at this facility</h2><ul>{li(sib)}</ul>' if sib else '')
          +(f'<h2>Other courses nearby</h2><ul>{li(near)}</ul>' if near else '')
          +'<footer>Par and handicap as published on the course scorecard. Check with the pro shop for current tees and ratings. <a href="https://tekgeek1.github.io/Mulligan-Messages/">Mulligan Pro news and updates</a></footer>')
        ld=f'<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"GolfCourse","name":r["name"],"address":{"@type":"PostalAddress","addressLocality":r["city"],"addressRegion":ST,"addressCountry":"US"}})}</script>'
        open(f"{d}/{r['slug']}.html",'w').write(page(f"{r['name']}, {r['city']} {ST}: Scorecard and Free Golf GPS",f"Hole-by-hole par and handicap for {r['name']} in {r['city']}, {SN}, plus free golf GPS yardages to every green in Mulligan Pro.",body,'',ld))
        urls.append(f"{r['cs']}/{r['slug']}.html")
    for cs,rs in bycity.items():
        city=rs[0]['city']
        li=''.join(f"<li><a href=\"{x['slug']}.html\">{e(x['name'])}</a> <span>{x['hole_count']} holes · par {x['par']}</span></li>" for x in rs)
        body=(f'<div class="crumb"><a href="../../index.html">All states</a> / <a href="../index.html">{SN}</a></div><h1>Golf courses in {e(city)}, {ST}</h1>'
          f'<p>{len(rs)} course{"s" if len(rs)!=1 else ""} in {e(city)}, {SN} with hole-by-hole par and handicap.</p>{CTA()}<ul>{li}</ul>')
        open(f"{OUT}/{cs}/index.html",'w').write(page(f"Golf Courses in {city}, {ST}: Scorecards and Free GPS",f"{len(rs)} golf courses in {city}, {SN} with scorecards, plus free golf GPS in Mulligan Pro.",body,''))
        urls.append(f"{cs}/index.html")
    cities=sorted(bycity.items(),key=lambda kv:kv[1][0]['city'])
    li=''.join(f"<li><a href=\"{cs}/index.html\">{e(rs[0]['city'])}</a> <span>{len(rs)}</span></li>" for cs,rs in cities)
    body=f'<div class="crumb"><a href="../index.html">All states</a></div><h1>{SN} golf courses</h1><p>{len(rows)} {SN} courses in {len(cities)} cit{"y" if len(cities)==1 else "ies"}, each with par and handicap for every hole.</p>{CTA()}<h2>Browse by city</h2><ul>{li}</ul>'
    open(f"{OUT}/index.html",'w').write(page(f'{SN} Golf Courses: Scorecards and Free Golf GPS',f'{len(rows)} {SN} golf courses with hole-by-hole scorecards and free golf GPS in Mulligan Pro.',body,''))
    urls.append('index.html')
    open(f"{OUT}/sitemap.xml",'w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASEURL}/{d0}/{u}</loc></url>' for u in urls)+'</urlset>')
    summary.append((ST,SN,len(rows),len(cities),len(urls)))
tot=sum(s[2] for s in summary)
li=''.join(f'<li><a href="{s[0].lower()}/index.html">{s[1]}</a> <span>{s[2]}</span></li>' for s in sorted(summary,key=lambda s:s[1]))
body=f'<h1>Golf course scorecards</h1><p>{tot:,} courses across {len(summary)} states and DC, each with par and handicap for every hole.</p>{CTA()}<h2>Browse by state</h2><ul>{li}</ul>'
open(f'{OUTROOT}/index.html','w').write(page('Golf Course Scorecards by State: Free Golf GPS','Hole-by-hole par and handicap for golf courses across the US, plus free golf GPS in Mulligan Pro.',body,''))
open(f'{OUTROOT}/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+f'<sitemap><loc>{BASEURL}/sitemap-index-home.xml</loc></sitemap>'.replace('sitemap-index-home.xml','sitemap-home.xml')+''.join(f'<sitemap><loc>{BASEURL}/{s[0].lower()}/sitemap.xml</loc></sitemap>' for s in summary)+'</sitemapindex>')
open(f'{OUTROOT}/sitemap-home.xml','w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{BASEURL}/index.html</loc></url></urlset>')
open(f'{OUTROOT}/robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {BASEURL}/sitemap.xml\n')
print(tot,'course pages;',sum(s[4] for s in summary),'urls;',len(skipped_all),'skipped')
for s in skipped_all: print(s)
