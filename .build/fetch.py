import json, os, sys, urllib.request
URL='https://nexncwczbjgymzkpjgvg.supabase.co/rest/v1/courses'
KEY=os.environ['SUPABASE_ANON_KEY']
SEL='id,name,city,hole_count,par,latitude,longitude,is_par3_course,holes,state'
def get(q,lo):
    req=urllib.request.Request(f'{URL}?{q}',headers={'apikey':KEY,'Authorization':'Bearer '+KEY,'Range-Unit':'items','Range':f'{lo}-{lo+999}'})
    return json.load(urllib.request.urlopen(req,timeout=120))
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
base=f'select={SEL}&par_verified=eq.true&gps_verified=eq.true&city=not.is.null&state=not.is.null&order=id'
rows=[];lo=0
while True:
    page=get(base,lo); rows+=page
    if len(page)<1000: break
    lo+=1000
by={}
for r in rows:
    hs=r['holes'] or []
    if any(x.get('number') is None for x in hs): hs=[]
    h=[{'n':int(x['number']),'par':x.get('par'),'hcp':x.get('hcp') if x.get('hcp') not in (None,'') else x.get('handicap')} for x in sorted(hs,key=lambda x:int(x['number']))]
    by.setdefault(r['state'],[]).append(dict(id=r['id'],name=r['name'],city=r['city'],hole_count=r['hole_count'],par=r['par'],lat=r['latitude'],lng=r['longitude'],p3=r['is_par3_course'],h=h or None))
for st,rs in by.items():
    rs.sort(key=lambda r:(r['city'],r['name']))
    json.dump(rs,open(f'{out}/{st}.json','w'))
print(len(rows),'rows,',len(by),'states')
