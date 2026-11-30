import sys,json,subprocess
sys.path.insert(0,'tests')
from test_recommendations import Recommendations
x=Recommendations();x.setUp();hd,skd=x.sd['HD'],x.sd['SKD']
r=x.s['recommendation_candidates'](list(hd),list(skd),2,hd,skd)
candidates=[dict(name=(d or {}).get('name',''),form=(d or {}).get('form',''),heroes=[dict(n=h['n'],tac=[dict(n=t) for t,_ in ts]) for h,ts in u]) for d,u,_ in r]
decks=[]
for i,d in enumerate(x.decks):
    cards=[]
    rows=x.s['tier_cells'](d,'전법')
    for k,h in enumerate(d['heroes']):
        tac=[]
        for cell in (rows[k] if k<len(rows) else [])[:2]:
            names=x.s['cell_names'](cell)
            if names:
                name=next((s for s in skd if x.s['_nk'](s)==x.s['_nk'](names[0])),names[0])
                tac.append(dict(n=name))
        cards.append(dict(n=h.split('/')[0],tac=tac))
    decks.append(dict(name=d['name'],tier=d.get('tier',''),idx=i,form=d.get('form',''),cards=cards))
subprocess.run(['node','tests/check_recommendations.cjs'],input=json.dumps(dict(D=dict(season=2,rank=dict(decks=decks)),HD=hd,SKD=skd,candidates=candidates)),text=True,check=True)
